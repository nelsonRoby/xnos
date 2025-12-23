#!/usr/bin/env python
# -*- encoding: utf-8 -*-
'''
@File    :  prompt.py   
@Author  :  Nelson
@Time    :  2023/8/7 15:49
@Version :  1.0
'''
from rest_framework_jwt.utils import jwt_response_payload_handler

def jwt_response_payload_handler(token, user=None, request=None):

    ip = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if not ip:
        ip = request.META.get('REMOTE_ADDR', "")

    return {
        'code': 20000,
        'message': '登录成功',
        'username': user.username,
        'userid': user.id,
        'userip': ip,
        'token': token
    }