#!/usr/bin/env python
# -*- encoding: utf-8 -*-
'''
@File    :  urls.py   
@Author  :  Nelson
@Time    :  2023/8/25 10:28
@Version :  1.0
'''
from django.urls import path, re_path, include
from .views import *
from rest_framework.routers import DefaultRouter
router = DefaultRouter()
router.register('idc', IdcList, basename='idc')
router.register('cabinet', CabinetList, basename='cabinet')
router.register('asset', AssetList, basename='asset')
router.register('tag', TagList)
router.register('files', FilesList)
router.register('contract', ContractList)
router.register('history', HistoryList, basename='history')
router.register('ipfarm', IpfarmList)
#add new
router.register('host', HostList, basename='host')

urlpatterns = [
    path('report/', ReportView.as_view(), name='report'),
    path('monitor/', zbxProblem.as_view(), name='zbxproblem'),
    path('sync/', WithPlatform.as_view(), name='platform'),
    path('upload/', BatchUpload.as_view(), name='upload'),

    re_path(r"^", include(router.urls))
]