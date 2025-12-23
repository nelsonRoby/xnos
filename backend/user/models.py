from django.db import models

# Create your models here.
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.contrib.auth.models import Permission, Group, GroupManager


class Role(models.Model):
    rname = models.CharField(max_length=32, verbose_name='角色名')
    rmark = models.CharField(max_length=20, verbose_name='标识')

    def __str__(self):
        return self.rmark

    class Meta:
        verbose_name = '用户角色'
        verbose_name_plural = verbose_name

class Profile(AbstractUser):
    realname = models.CharField(max_length=30, null=True, blank=True, default="未知", verbose_name='真实名字')
    mobile = models.CharField(max_length=11, verbose_name="手机号码", null=True, blank=True)
    email = models.EmailField(max_length=100, blank=True, default="ynos@yfyun.gtland", verbose_name='邮箱')
    avatar = models.CharField(max_length=200, default='https://wpimg.wallstcn.com/f778738c-e4f8-4870-b634-56703b4acafe.gif')
    status = models.BooleanField(default=True)
    roles = models.ManyToManyField(to=Role)

    def __str__(self):
        return self.username

    class Meta:
        verbose_name = "用户信息"
        verbose_name_plural = "用户信息"
