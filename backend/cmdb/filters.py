#!/usr/bin/env python
# -*- encoding: utf-8 -*-
'''
@File    :  filters.py   
@Author  :  Nelson
@Time    :  2023/9/8 13:58
@Version :  1.0
'''
import django_filters
from .models import Asset, History, Files, Cabinet

class AssetFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(field_name='hostname', lookup_expr='icontains')
    tag = django_filters.BaseInFilter(field_name='tags', lookup_expr='in')
    shelf = django_filters.NumberFilter(field_name='status', lookup_expr="lt")

    class Meta:
        model = Asset
        fields = ['status', 'asset_type', 'asset_code', 'sncode', 'idc', 'rack', 'admtag']


class HistoryFilter(django_filters.FilterSet):

    class Meta:
        model = History
        fields = ['action', 'asset', 'olditem']

class CabinetFilter(django_filters.FilterSet):

    class Meta:
        model = Cabinet
        fields = ['idc']

class FilesFilter(django_filters.FilterSet):

    class Meta:
        model = Files
        fields = ['rack']