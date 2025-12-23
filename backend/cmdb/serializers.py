#!/usr/bin/env python
# -*- encoding: utf-8 -*-
'''
@File    :  serializers.py   
@Author  :  Nelson
@Time    :  2023/8/25 10:27
@Version :  1.0
'''
from .models import Idc, Cabinet, Asset, History, Tag, Files, Contract, Ipfarm
from rest_framework import serializers

class TagSerializer(serializers.ModelSerializer):

    class Meta:
        model = Tag
        fields = '__all__'

class FilesSerializer(serializers.ModelSerializer):

    class Meta:
        model = Files
        fields = '__all__'

class ContractSerializer(serializers.ModelSerializer):

    class Meta:
        model = Contract
        fields = '__all__'

class HistorySerializer(serializers.ModelSerializer):

    class Meta:
        model = History
        fields = '__all__'

# Serializers define the API representation.
class IDCSerializer(serializers.ModelSerializer):

    class Meta:
        model = Idc
        fields = '__all__'

class IdcRelateField(serializers.RelatedField):
    def to_representation(self, value):
        return value.name

class CabRelateField(serializers.RelatedField):
    def to_representation(self, value):
        return [value.rackname, value.id]

class CabinetSerializer(serializers.ModelSerializer):
    # idc = serializers.PrimaryKeyRelatedField(many=False, queryset=Idc.objects.all())
    #
    # def to_representation(self, instance):
    #     idc_obj = instance.idc
    #     ret = super(CabinetSerializer, self).to_representation(instance)
    #     ret["idc"] = {
    #         "id": idc_obj.id,
    #         "name": idc_obj.name
    #     }
    #     return ret
    #
    # def create(self, validated_data):
    #     return Cabinet.objects.create(**validated_data)

    class Meta:
        model = Cabinet
        fields = '__all__'

class AssetSerializer(serializers.ModelSerializer):
    idc = IdcRelateField(read_only=True)
    rack = CabRelateField(read_only=True)
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Asset
        fields = '__all__'

class HostSerializer(serializers.ModelSerializer):

    class Meta:
        model = Asset
        fields = '__all__'

class HostPartSerializer(serializers.ModelSerializer):

    class Meta:
        model = Asset
        fields = ['hostname', 'address', 'idc', 'rack', 'status', 'tags']

class IpfarmSerializer(serializers.ModelSerializer):

    class Meta:
        model = Ipfarm
        fields = '__all__'

