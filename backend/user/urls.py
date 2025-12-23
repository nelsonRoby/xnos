#!/usr/bin/env python
# -*- encoding: utf-8 -*-
'''
@File    :  urls.py   
@Author  :  Nelson
@Time    :  2023/8/7 11:11
@Version :  1.0
'''
from django.urls import path, re_path, include
from .views import *
from rest_framework_jwt.views import ObtainJSONWebToken, RefreshJSONWebToken
from rest_framework.routers import DefaultRouter
router = DefaultRouter()
router.register('profile', ProfileList, basename='user')
router.register('role', RoleList)
router.register('perm', PermList)
router.register('group', GroupList)

urlpatterns = [
    path('login/', ObtainJSONWebToken.as_view()),
    path('info/', UserInfo.as_view()),
    path('logout/', UserLogout.as_view()),
    path('caslogin/', CASLoginView.as_view()),
    re_path(r"^", include(router.urls)),
]