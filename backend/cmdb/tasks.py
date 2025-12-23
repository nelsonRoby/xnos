#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
@Time    : 2024/12/6 10:05
@Author  : Nelson
@File    : tasks.py
@Description : 
'''
from __future__ import absolute_import, unicode_literals
# Create your tasks here
from ynos.celeryconfig import app
from celery import shared_task
from .models import Asset, Tag
import time
import re

@shared_task
def checkHostInfo(platform):
    '''Check info from other platform'''
    if platform == 'zabbix':
        from utils.zbx.zbx_function import getHostByName, getHostItem

        hostList = []
        ass_obj = Asset.objects.filter(status__lt=6,idc__status=1).all()
        for ak in ass_obj:
            print(ak)
            hostids = getHostByName(ak.hostname)
            if not hostids:
                Asset.objects.filter(id=ak.id).update(zbx_id=0, zbx_status=9)
                continue

            if ak.zbx_id:
                hostList.append(ak.zbx_id)
            else:
                Asset.objects.filter(hostname=ak.hostname).update(zbx_id=int(hostids[0]['hostid']))

        dayRes = getHostItem(hostList)
        for rk in dayRes:
            Asset.objects.filter(zbx_id=int(rk['hostid'])).update(uptime=int(rk['lastvalue']))

        return 'Zabbix Checked.'

    elif platform == 'jms':
        from utils.jms.jms_function import get_asset_list, get_asset

        ass_list = []
        assets = get_asset_list()
        ass_list.extend(assets['results'])
        for offset in range(100, assets['count'], 100):
            assets = get_asset_list(offset)
            ass_list.extend(assets['results'])

        for jak in ass_list:
            #print(jak)
            Asset.objects.filter(hostname__in=[jak['name'][0:6], jak['name']], status__lt=6).update(jms_id=jak['id'])

        ass_obj = Asset.objects.filter(status__lt=6, idc__status=1).all()
        for jk in ass_obj:
            jk_info = get_asset(jk.jms_id)
            if 'code' in jk_info and jk_info['code'] == 'object_does_not_exist':
                Asset.objects.filter(hostname=jk.hostname,address=jk.address).update(jms_id='NULL', jms_status=9)

            if 'is_active' in jk_info and jk_info['is_active']:
                jk_status = 1
            else:
                jk_status = 0

            Asset.objects.filter(hostname=jk.hostname, address=jk.address).update(jms_status=jk_status)

        return 'Jms Update.'

    ## Get nodes from jms as Tag
    elif platform == 'jmsnode':
        taglist = []
        tags = Tag.objects.all()
        for t in tags:
            taglist.append({'id': t.id, 'tagname': t.tagname})
        from utils.jms.jms_function import get_asset
        ass_obj = Asset.objects.filter(asset_type=1, status__lt=5).all()

        for ass in ass_obj:
            jmstag = []
            jmsid = ass.jms_id
            if not jmsid:
                Asset.objects.get(id=ass.id).tags.clear()
            jmsass = get_asset(jmsid)
            if jmsid and jmsass and 'nodes_display' in jmsass.keys():
                jmsnode = jmsass['nodes_display'][0].split('/')
            else:
                continue

            for jn in jmsnode:
                for tag in taglist:
                    if jn == tag['tagname']:
                        jmstag.append(tag['id'])
            # print(jmstag)
            if Asset.objects.filter(jms_id=jmsid, address=jmsass['address'], hostname=jmsass['name'][0:6]).exists():
                Asset.objects.get(jms_id=jmsid, address=jmsass['address'], hostname=jmsass['name'][0:6]).tags.set(jmstag)
            else:
                print('No jms: {}'.format(ass.hostname))
                continue
        assoff = Asset.objects.filter(asset_type=1, status__gt=5).all()
        for aoff in assoff:
            Asset.objects.get(id=aoff.id).tags.clear()
        return 'Update All Nodes'
    else:
        print(platform)
        return 'error'

@shared_task()
def getMonitorData():
    from django.core.cache import cache
    from django.db.models import F
    from report.models import HostHealth
    from utils.zbx.zbx_function import getProblem, getTriggerbyID

    expire_time = 60 * 60 * 2
    zbxres = []

    issues = getProblem()
    Asset.objects.filter(status=2).update(status=1)
    for line in issues:
        zbxtmp = {}
        zbxtmp['severity'] = line['severity']
        dura_event = int(time.time()) - int(line['clock'])

        ### Recovery of host
        if int(line['r_eventid']) > 0:
            re_dura = int(line['r_clock']) - int(line['clock'])
            if re_dura < 0:
                re_dura = 0
            if re.search('^Zabbix agent', line['name']):
                zbxhost = line['name'].split(' ')[3]
                zobj = Asset.objects.filter(hostname=zbxhost[0:6])
                if zobj.exists():
                    zobj.update(status=1)
                    oneh = zobj.first()
                    rehh = HostHealth.objects.filter(host=oneh.id)
                    if rehh.exists():
                        rehh.update(duration=re_dura)
            continue

        ### host is unavailabe
        if re.search('^Zabbix agent', line['name']):
            zbxhost = line['name'].split(' ')[3]
            zobj = Asset.objects.filter(hostname=zbxhost[0:6])
            if zobj.count():
                item = zobj.first()
                zbxtmp['hostname'] = item.hostname
                zbxtmp['idcname'] = item.idc.name
                rd_key = 'zbx|{}|{}'.format(item.hostname, item.idc.name)
                ## count host state
                if not cache.get(rd_key) and dura_event < 120:
                    try:
                        hhobj = HostHealth.objects.get(host=item.id)
                        hhobj.hostname = item.hostname
                        hhobj.idcname = item.idc.name
                        hhobj.halt_num = F('halt_num') + 1
                        hhobj.save()
                    except HostHealth.DoesNotExist:
                        HostHealth.objects.create(
                            hostname=item.hostname,
                            idcname=item.idc.name,
                            halt_num=1,
                            host_id=item.id,
                        )
                cache.set(rd_key, line, expire_time)
                zobj.filter(status=1).update(status=2)

            else:
                continue
        else:
            tghost = getTriggerbyID(line['objectid'])
            if not tghost:
                continue
            item = Asset.objects.filter(zbx_id=int(tghost[0]['hosts'][0]['hostid'])).first()
            if item:
                zbxtmp['hostname'] = item.hostname
                zbxtmp['idcname'] = item.idc.name
                rd_key = 'zbx|{}|{}|{}'.format(item.hostname, item.idc.name, line['eventid'])

                if not cache.get(rd_key) and re.search('restarted', line['name']):
                    try:
                        hhobj = HostHealth.objects.get(host=item.id)
                        hhobj.rb_num = F('rb_num') + 1
                        hhobj.save()
                    except HostHealth.DoesNotExist:
                        HostHealth.objects.create(
                            hostname=item.hostname,
                            idcname=item.idc.name,
                            rb_num=1,
                            host_id=item.id,
                        )
                cache.set(rd_key, line, expire_time)
            else:
                continue

        zbxtmp['starttime'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(int(line['clock'])))
        zbxtmp['description'] = line['name']
        zbxres.append(zbxtmp)

    resdata = {
        "code": 20000,
        "data": zbxres,
        "message": "SUCCESS"
    }

    return resdata

