#!/usr/bin/env python
# -*- encoding: utf-8 -*-
'''
@File    :  celeryconfig.py
@Author  :  Nelson
@Time    :  2024/11/27 16:52
@Version :  1.0
'''
from __future__ import absolute_import, unicode_literals
import os

from celery import Celery, platforms
from django.utils.datetime_safe import datetime

# 获取当前文件夹名，即为该 Django 的项目名
project_name = os.path.split(os.path.abspath('.'))[-1]
project_settings = '%s.settings' % project_name

# 1. 导入django配置; 后续便于使用django组件功能
os.environ.setdefault('DJANGO_SETTINGS_MODULE', project_settings)

# 2. 实例化celery对象
app = Celery('ynos')

# 解决时区问题
# app.now = datetime.now

# 3. 从django配置文件中导入celery相关的配置; 如果添加 namespace='CELERY' 参数,则celery的配置参数需要添加 "CELERY_" 的前缀
app.config_from_object('django.conf:settings',namespace='CELERY')

# 4. 在django所有应用中自动搜索 tasks.py 文件, 作为任务文件
app.autodiscover_tasks()

# 解决celery不能root用户启动的问题
platforms.C_FORCE_ROOT = True