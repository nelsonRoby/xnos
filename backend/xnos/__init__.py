# 引入celery实例对象
from __future__ import absolute_import, unicode_literals
from ynos.celeryconfig import app as celery_app

__all__ = ('celery_app',)

import pymysql
pymysql.install_as_MySQLdb()