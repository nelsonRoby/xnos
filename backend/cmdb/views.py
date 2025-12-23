from django.shortcuts import render

# Create your views here.
import os, re, time, json
from ynos.settings import BASE_DIR

from .serializers import *
from django.http import JsonResponse
from django.db.models import F
from rest_framework.permissions import IsAuthenticated
from rest_framework_jwt.authentication import JSONWebTokenAuthentication
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from .filters import AssetFilter, HistoryFilter, FilesFilter, CabinetFilter
from rest_framework.response import Response

class TagList(ModelViewSet):
    queryset = Tag.objects.all().order_by('id')
    serializer_class = TagSerializer

class FilesList(ModelViewSet):
    queryset = Files.objects.all().order_by('-id')
    serializer_class = FilesSerializer
    filter_backends = (DjangoFilterBackend,)
    filterset_class = FilesFilter

class ContractList(ModelViewSet):
    queryset = Contract.objects.all().order_by('-id')
    serializer_class = ContractSerializer

class HistoryList(ModelViewSet):
    queryset = History.objects.all().order_by('-id')
    serializer_class = HistorySerializer
    filter_backends = (DjangoFilterBackend,)
    filterset_class = HistoryFilter

class IdcList(ModelViewSet):
    authentication_classes = [JSONWebTokenAuthentication]
    permission_classes = [IsAuthenticated, ]
    queryset = Idc.objects.all().order_by('-id')
    serializer_class = IDCSerializer

class CabinetList(ModelViewSet):
    queryset = Cabinet.objects.all().order_by('rackname')
    serializer_class = CabinetSerializer
    filter_backends = (DjangoFilterBackend,)
    filterset_class = CabinetFilter

class AssetList(ModelViewSet):
    queryset = Asset.objects.all().order_by('-id')
    serializer_class = AssetSerializer
    filter_backends = (DjangoFilterBackend,)
    filterset_class = AssetFilter

############
## only for table cmdb_asset add,update
class HostList(ModelViewSet):
    queryset = Asset.objects.all().order_by('-id')
    serializer_class = HostSerializer

    # def update(self, request, *args, **kwargs):
    #     instance = self.get_object()
    #     serializer = self.get_serializer(instance, data=request.data, partial=True)
    #     serializer.is_valid()
    #     # for key, value in request.data.items():
    #     #     setattr(instance, key, value)
    #     self.perform_update(instance)
    #
    #     return Response(serializer.data)

class IpfarmList(ModelViewSet):
    queryset = Ipfarm.objects.all().order_by('-id')
    serializer_class = IpfarmSerializer

## this is from dashboard
class ReportView(APIView):
    """
    汇总资产信息
    """
    def get(self, request):
        action = request.GET['action']
        if action == 'sum':
            assrep = {}
            from user.models import Profile
            assrep['host'] = Asset.objects.all().count()
            assrep['rack'] = Cabinet.objects.all().count()
            assrep['idc'] = Idc.objects.all().count()
            assrep['user'] = Profile.objects.all().count()

            resdata = {
                "code": 20000,
                "data": assrep,
                "message": "SUCCESS"
            }

        elif action == 'count':
            count2 = []
            idclist = Idc.objects.filter(status=1).all()
            from django.db.models import Count
            for idc in idclist:
                jstmp = {}
                jstmp['idcname'] = idc.name
                objs = Asset.objects.filter(idc=idc.id).values("status").annotate(nums=Count('status'))
                for stat in [1, 2, 3, 9]:
                    key = 'state{}'.format(stat)
                    jstmp[key] = 0
                    for obj in objs:
                        if obj['status'] == stat:
                            jstmp[key] = obj['nums']
                count2.append(jstmp)

            resdata = {
                "code": 20000,
                "data": count2,
                "message": "SUCCESS"
            }
        else:
            resdata = {
                "code": 20000,
                "data": None,
                "message": "SUCCESS"
            }

        return JsonResponse(resdata)

class zbxProblem(APIView):
    """
    定时拉取zabbix报警信息
    """
    def get(self, request):
        from django.core.cache import cache
        from report.models import HostHealth
        expire_time = 60 * 60 * 2
        action = request.GET['action']

        if action == 'fetch':
            zbxres = []
            from utils.zbx.zbx_function import getProblem, getTriggerbyID
            issues = getProblem()
            Asset.objects.filter(status=2).update(status=1)
            for line in issues:
                zbxtmp = {}
                zbxtmp['severity'] = line['severity']
                dura_event = int(time.time()) - int(line['clock'])

                if int(line['r_eventid']) > 0:
                    ### Recovery of host
                    re_dura = int(line['r_clock']) - int(line['clock'])
                    if re_dura < 0:
                        re_dura = 0
                    if re.search('^Zabbix agent', line['name']):
                        zbxhost = line['name'].split(' ')[3]
                        zobj = Asset.objects.filter(hostname=zbxhost[0:6])
                        if zobj.exists():
                            zobj.update(status=1)
                            #print(zobj.first(), re_dura)
                            oneh = zobj.first()
                            rehh = HostHealth.objects.filter(host=oneh.id)
                            if rehh.exists():
                                rehh.update(duration=re_dura)
                    continue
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
                                #hhobj.hostname = item.hostname
                                #hhobj.idcname = item.idc.name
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
        elif action == 'view':
            rd_keys = cache.iter_keys('zbx|*')
            rdzbx = []
            for rk in rd_keys:
                rdtmp = {}
                rdstr = cache.get(rk)
                # print(rk, type(rdstr), rdstr['clock'])

                rdtmp['hostname'] = rk.split('|')[1]
                rdtmp['idcname'] = rk.split('|')[2]
                rdtmp['starttime'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(int(rdstr['clock'])))
                rdtmp['description'] = rdstr['name']
                rdtmp['severity'] = rdstr['severity']
                rdzbx.append(rdtmp)
            newlist = sorted(rdzbx, key=lambda k: k.get('starttime'), reverse=True)
            resdata = {
                "code": 20000,
                "data": newlist,
                "message": "SUCCESS"
            }
        else:

            resdata = {
                "code": 20000,
                "data": None,
                "message": "SUCCESS"
            }

        return JsonResponse(resdata)


class WithPlatform(APIView):
    """
    平台联动操作
    """
    def get(self, request):
        action = request.GET['action']
        ### get jms nodes info
        if action == 'node':
            taglist = []
            tags = Tag.objects.all()
            for t in tags:
                taglist.append({'id': t.id, 'tagname': t.tagname})
            from utils.jms.jms_function import get_asset
            assets = Asset.objects.filter(asset_type=1, status__lt=5).all()

            for ass in assets:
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
                #print(jmstag)
                if Asset.objects.filter(jms_id=jmsid, address=jmsass['address'], hostname=jmsass['name'][0:6]).exists():
                    Asset.objects.get(jms_id=jmsid, address=jmsass['address'], hostname=jmsass['name'][0:6]).tags.set(jmstag)
                else:
                    print('No jms: ' + ass.hostname)
                    continue
            assoff = Asset.objects.filter(asset_type=1, status__gt=5).all()
            for aoff in assoff:
                Asset.objects.get(id=aoff.id).tags.clear()

            resdata = {
                "code": 20000,
                "data": 'Get JMS Nodes',
                "message": "SUCCESS"
            }
        ### set jms and zabbix state
        elif action == 'state':
            assid = request.GET['id']
            gstate = request.GET['state']
            if gstate == 'off':
                zbx_status = 1
                jms_status = False
                yf_status = 3
            elif gstate == 'down':
                zbx_status = 1
                jms_status = False
                yf_status = 9
            else:
                zbx_status = 0
                jms_status = True
                yf_status = 1
            asset = Asset.objects.get(id=assid)

            if asset.zbx_id:
                from utils.zbx.zbx_function import updateHost
                updateHost(asset.zbx_id, zbx_status)
            if asset.jms_id:
                from utils.jms.jms_function import update_asset, get_asset
                # jsdata = {"is_active": jms_status, "id": asset.jms_id} v2-api
                jsdata = {"is_active": jms_status, "name": asset.hostname, "address": asset.address}
                if asset.osver and re.search('Windows', asset.osver):
                    jsdata['protocols'] = [{"name": "rdp", "port": "3389"}]
                    jsdata['platform'] = 5
                else:
                    jsdata['protocols'] = [{"name": "ssh", "port": "2256"}]
                    jsdata['platform'] = 1
                if gstate == 'down':
                    jsdata['nodes'] = ['3cfa3753-b6e9-4241-87b8-7e54c4610254']
                update_asset(asset.jms_id, jsdata)
            Asset.objects.filter(id=assid).update(status=yf_status)
            if gstate == 'on':
                marktag = '{} online'.format(time.strftime('%Y%m%d', time.localtime()))
                Asset.objects.filter(id=assid).update(remark=marktag)

            resdata = {
                "code": 20000,
                "data": 'State ok',
                "message": "SUCCESS"
            }

        elif action == 'add':
            assid = request.GET['id']
            asset = Asset.objects.get(id=assid)
            idc = Idc.objects.get(pk=asset.idc_id)

            zbxdata = {'hostname': asset.hostname, 'ip': asset.address}
            jmsdata = {'name': asset.hostname, 'address': asset.address, 'is_active': True, 'protocols': []}
            if asset.osver and re.search('Windows', asset.osver):
                jmsdata['platform'] = 5
                jmsdata['protocols'] = [{"name": "rdp", "port": "3389"}]
                #jmsdata['admin_user'] = '84d8c8a4-0153-45be-a491-cfca889acb95'
                zbxdata['tplid'] = '10276'
                jmsdata['accounts'] = [{'template': 'e7667ead-ef85-430f-a018-304e27a9e8d8'}]
            else:
                jmsdata['platform'] = 1
                jmsdata['protocols'] = [{"name": "ssh", "port": "2256"}]
                jmsdata['accounts'] = 'c7fb7c4a-a679-459d-9242-efd539c31748'
                zbxdata['tplid'] = '10275'
                #jmsdata['accounts'] = [{"name": "vray", "username": "vray", "secret": "123"}]
                jmsdata['accounts'] = [{'template': '18b55840-d1e0-4680-8a3e-02d2e05c92ac'}]

            if idc.idcmark == 'DT':
                zbxdata['proxyid'] = '11218'
                zbxdata['groupid'] = '126'
                jmsdata['nodes'] = ['a0412c58-16ec-45ed-a0c2-913cea9951c8']
                jmsdata['domain'] = '0aa51cd5-ecde-4fa7-94d4-04dff1ce9557'
            elif idc.idcmark == 'NX':
                zbxdata['proxyid'] = '11257'
                zbxdata['groupid'] = '129'
                jmsdata['nodes'] = ['fbb5a12f-d8cf-4072-a11f-37a148200f24']
                jmsdata['domain'] = '748fb63f-045c-41b7-abab-b3df5cbbd875'
            elif idc.idcmark == 'QR':
                zbxdata['proxyid'] = '10280'
                zbxdata['groupid'] = '125'
                jmsdata['nodes'] = ['6aa8176f-6f64-4f04-9309-88d4f340e3ef']
                jmsdata['domain'] = 'e55e9c60-c1c9-4464-9e70-d4f9bcbfb9dd'
            elif idc.idcmark == 'KP':
                zbxdata['proxyid'] = '10858'
                zbxdata['groupid'] = '130'
                jmsdata['nodes'] = ['d93dbac4-f92d-4926-bbd1-83dc40971ebb']
                jmsdata['domain'] = 'f6e8c2ab-15bd-471b-a51f-3324565e2968'

            hostid = {'zbx': 0, 'jms': ''}
            if asset.jms_id is None or not asset.jms_id:
                from utils.jms.jms_function import add_asset, get_asset_host
                jmsnid = get_asset_host(asset.hostname)
                if len(jmsnid):
                    Asset.objects.filter(id=asset.id).update(jms_id=jmsnid[0]['id'], jms_status=1)
                    hostid['jms'] = jmsnid[0]['id']
                else:
                    #print('Not found jms')
                    jmsres = add_asset(jmsdata)
                    if jmsres and 'id' in jmsres:
                        Asset.objects.filter(id=asset.id).update(jms_id=jmsres['id'])
                        hostid['jms'] = jmsres['id']

            if not asset.zbx_id:
                from utils.zbx.zbx_function import addZbxHost, getHostByName
                zbxids = getHostByName(asset.hostname)
                if len(zbxids):
                    Asset.objects.filter(id=asset.id).update(zbx_id=int(zbxids[0]['hostid']), zbx_status=0)
                    hostid['zbx'] = int(zbxids[0]['hostid'])
                else:
                    #print('Not found zabbix')
                    zbxres = addZbxHost(zbxdata)
                    if zbxres['hostids']:
                        Asset.objects.filter(id=asset.id).update(zbx_id=int(zbxres['hostids'][0]))
                        hostid['zbx'] = int(zbxres['hostids'][0])

            resdata = {
                "code": 20000,
                "data": 'zabbix: {}, jms: {}'.format(hostid['zbx'], hostid['jms']),
                "message": "SUCCESS"
            }

        elif action == 'fetch':
            assets = Asset.objects.filter(asset_type=1, status__in=[0, 1, 2], jms_id__isnull=True).all()

            for ass in assets:
                jmsid = ass.hostname


            resdata = {
                "code": 20000,
                "data": 'fetch ok',
                "message": "SUCCESS"
            }

        else:
            resdata = {
                "code": 20000,
                "data": None,
                "message": "SUCCESS"
            }

        return JsonResponse(resdata)

class BatchUpload(APIView):
    """
    批量更新,POST
    """
    # authentication_classes = []
    # permission_classes = []
    def post(self, request):
        import random
        import string

        extlist = ['xls', 'xlsx']
        filedata = request.FILES.get('file', None)
        filetype = filedata.name.split('.')[-1].lower()
        filename = time.strftime("%Y%m%d%H%M%S", time.localtime(time.time())) + "." + filetype

        if not filedata:
            resdata = {
                "code": 20000,
                "data": 'Empty file',
                "message": "SUCCESS"
            }
            return JsonResponse(resdata)

        if filetype in extlist:
            filepath = os.path.join(BASE_DIR, 'uploads', filename)
            dst = open(filepath, "wb+")
            for chunk in filedata.chunks():
                dst.write(chunk)
            dst.close()
            import xlrd
            data = xlrd.open_workbook(filepath)
            table = data.sheet_by_name('server')
            # table = data.sheet_by_index(0)
            nrows = table.nrows
            ncols = table.ncols
            for i in range(1, nrows):
                row = table.row_values(i)
                for j in range(0, ncols):
                    if type(row[j]) == float:
                        row[j] = int(row[j])
                if row:
                    if len(row[5]) == 0 or len(row[6]) == 0:
                        print('No idc!!!')
                        continue
                    idcset = Idc.objects.filter(name=row[5])
                    rackset = Cabinet.objects.filter(rackname=row[6])
                    idcid = idcset[0].id

                    if not idcset:
                        print('Not found idc!!!')
                        continue
                    if not rackset:
                        print('Not found rack!!!')
                        idcnew = Cabinet.objects.create(rackname=row[6].upper(), idc_id=idcset[0].id)
                        rackid = idcnew.id
                    else:
                        rackid = rackset[0].id

                    oldhost = Asset.objects.filter(asset_code=row[2])
                    if oldhost.exists():
                        print("Exist host: {} {} ".format(row[2], oldhost[0].hostname))
                        #Host.objects.filter(hostname=row[0], ip=row[1]).update(status=row[4], rack_id=rackid, position=int(row[7]), admtag=row[18])
                        # as asset_code to use other hostname
                        oldrack = "{}-{}".format(oldhost[0].idc.name, oldhost[0].rack.rackname)
                        newrack = "{}-{}".format(row[5], row[6])
                        oldhost2 = Asset.objects.filter(hostname=row[0], address=row[1])
                        if oldhost2.exists() and oldhost2[0].asset_code == row[2]:
                            print("Same host: {} {} ".format(row[2], oldhost2[0].hostname))
                            # only update rack position
                            if oldrack != newrack:
                                History.objects.create(action='迁移', olditem=oldrack, newitem=newrack, asset_id=oldhost[0].id, clientip='127.0.3.99', userinfo='xls')
                            #oldhost.update(idc_id=idcid, rack_id=rackid, position=int(row[7]), height=int(row[8]), admtag=row[18])
                            if idcid == 1:
                                oldhost.update(idc_id=idcid, rack_id=rackid, position=int(row[7]), height=int(row[8]), status=row[4], admtag=row[18])
                            else:
                                oldhost.update(idc_id=idcid, rack_id=rackid, position=int(row[7]), height=int(row[8]), admtag=row[18])
                            continue
                        if oldhost2.exists():
                            #same hostname other asset code
                            import random
                            offname = '{}-{}'.format(row[0], random.randint(1000, 9999))
                            Asset.objects.get(hostname=row[0], address=row[1]).tags.clear()
                            History.objects.create(action='下架', olditem=oldhost2[0].hostname, newitem=offname, asset_id=oldhost2[0].id, clientip='127.0.9.1', userinfo='xls')
                            oldhost2.update(hostname=offname, status=9, jms_id='', zbx_id=0)

                            History.objects.create(action='替换', olditem=oldhost[0].hostname, newitem=row[0], asset_id=oldhost[0].id, clientip='127.0.1.1', userinfo='xls')
                            History.objects.create(action='机柜', olditem=oldrack, newitem=newrack, asset_id=oldhost[0].id, clientip='127.0.1.1', userinfo='xls')
                            oldhost.update(hostname=row[0], address=row[1], status=1, idc_id=idcid, rack_id=rackid, position=int(row[7]), admtag=row[18], leader=row[19], jms_id='', zbx_id=0)
                        else:
                            # update the postion on the same idc
                            #print(idcid, row[18])
                            Asset.objects.get(asset_code=row[2]).tags.clear()
                            History.objects.create(action='机柜', olditem=oldrack, newitem=newrack, asset_id=oldhost[0].id, clientip='127.0.2.1', userinfo='xls')
                            History.objects.create(action='改名', olditem=oldhost[0].hostname, newitem=row[0], asset_id=oldhost[0].id, clientip='127.0.2.1', userinfo='xls')
                            oldhost.update(hostname=row[0], address=row[1], status=1, idc_id=idcid, rack_id=rackid, position=int(row[7]), admtag=row[18], leader=row[19], jms_id='', zbx_id=0)
                        continue

                    else:
                        if len(row[0]) == 0 or len(row[1]) == 0 or len(row[2]) == 0:
                            print('hostname is empty')
                            continue
                        buydate = row[13].split('-')
                        ditype = int(row[3])
                        if len(buydate) != 3:
                            print("ERROR BOUGHT DATE!!!")
                            continue
                        if ditype == 1:
                            dcot = 'SR'
                            dsnt = 1
                        elif ditype == 2:
                            dcot = 'RU'
                            dsnt = 2
                        elif ditype == 3:
                            dcot = 'SW'
                            dsnt = 3
                        elif ditype == 4:
                            dcot = 'FW'
                            dsnt = 4
                        elif ditype == 5:
                            dcot = 'WF'
                            dsnt = 5
                        elif ditype == 6:
                            dcot = 'ST'
                            dsnt = 6
                        else:
                            dcot = 'XX'
                            dsnt = 9

                        if row[2] == 'SP':
                            dhcode = "SP{}{}{}{}".format(buydate[0], dcot, buydate[1]+buydate[2], random.randint(1000, 8999)+int(row[7]))
                        elif row[2] == 'YF':
                            dhcode = "YF{}{}{}{}".format(buydate[0], dcot, buydate[1]+buydate[2], random.randint(1000, 9999))
                        elif row[2] == 'WS':
                            dhcode = "WS{}{}{}{}".format(buydate[0], dcot, buydate[1]+buydate[2], random.randint(1000, 9999))
                        else:
                            dhcode = row[2]
                        #print(dhcode)
                        dsnr = ''.join(random.sample(string.digits, 4))
                        dsn = '{}{}{}{}'.format(dsnt, int(row[8]), buydate[0]+buydate[1]+buydate[2], dsnr.upper())
                        if row[9]:
                            dsn = row[9]

                        if len(row[11]) != 0 and len(row[15]) != 0:
                            cont = Contract.objects.filter(deal_code=row[11])
                            if cont:
                                contid = cont[0].id
                            else:
                                connew = Contract.objects.create(deal_code=row[11],
                                                                 supplier=row[15],
                                                                 deal_time='-'.join(buydate),
                                                                 period=row[12],
                                                                 deal_user='admin')
                                contid = connew.id
                            print(contid)
                        # if len(row[16]) != 0:
                        #     xltag = row[16].split('|')
                        #     xlid = []
                        #     for xl in xltag:
                        #         xlid.append(Tag.objects.filter(tagname=xl)[0].id)

                        # Asset.objects.create(
                        #     hostname=row[0],
                        #     address=row[1],
                        #     asset_code=dhcode,
                        #     asset_type=row[3],
                        #     status=row[4],
                        #     idc_id=idcset[0].id,
                        #     rack_id=rackid,
                        #     cont_id=contid,
                        #     position=int(row[7]),
                        #     height=int(row[8]),
                        #     vendor=row[10],
                        #     sncode=dsn,
                        #     business=row[16],
                        #     admtag=row[18],
                        #     leader=row[19],
                        # )
            resdata = {
                "code": 20000,
                "data": 'Upload ok',
                "message": "SUCCESS"
            }
        else:
            resdata = {
                "code": 20000,
                "data": 'Not allow extension',
                "message": "SUCCESS"
            }

        return JsonResponse(resdata)