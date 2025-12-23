#!/usr/bin/env python
# -*- encoding: utf-8 -*-
'''
@File    :  serializers.py   
@Author  :  Nelson
@Time    :  2023/8/7 11:16
@Version :  1.0
'''
from .models import Profile, Role, Permission, Group
from rest_framework import serializers

class PermissionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Permission
        fields = '__all__'


class RoleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Role
        fields = '__all__'


class GroupSerializer(serializers.ModelSerializer):
    #user_set = UserSerializer(many=True, read_only=True)

    class Meta:
        model = Group
        fields = '__all__'

# Serializers define the API representation.
class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = Profile
        fields = '__all__'
        extra_kwargs = {'password': {'write_only': True, 'required': False}}

    def create(self, validated_data):
        role_data = validated_data.pop('roles')
        obj = Profile.objects.create(**validated_data)
        try:
            obj.set_password(validated_data['password'])
        except Exception as e:
            print(str(e))
        obj.roles.set(role_data)
        obj.save()

        return obj