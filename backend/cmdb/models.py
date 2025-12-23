from django.db import models

# Create your models here.
ASSET_STATUS = (
    (1, u"运行"),
    (2, u"故障"),
    (3, u"维护"),
    (4, u"维修"),
    (7, u"空闲"),
    (8, u"报废"),
    (9, u"下架"),
    )

ASSET_TYPE = (
    (1, u"物理机"),
    (2, u"路由器"),
    (3, u"交换机"),
    (4, u"防火墙"),
    (5, u"无线"),
    (6, u"存储"),
    (11, u"虚拟机"),
    (12, u"云主机")
    )

NET_TYPE = (
    (1, u"电信"),
    (2, u"联通"),
    (3, u"移动"),
    (4, u"BGP"),
    (5, u"南网"),
    (6, u"其他")
    )

class Tag(models.Model):
    tagname = models.CharField(u'标签名', max_length=50, unique=True)

    def __unicode__(self):
        return self.tagname

    class Meta:
        verbose_name = u'标签'
        verbose_name_plural = verbose_name

class Userauth(models.Model):
    authname = models.CharField(verbose_name=u'名称', max_length=30, unique=True, default='test')
    username = models.CharField(verbose_name=u'用户名', max_length=50)
    password = models.CharField(verbose_name=u'密码', max_length=256, blank=True, null=True, )
    protocol = models.CharField(verbose_name=u'协议', max_length=16, default='ssh')
    tcpport = models.IntegerField(verbose_name=u"端口", default=22)
    private_key = models.TextField(verbose_name=u'私钥', blank=True, null=True,)
    public_key = models.TextField(verbose_name=u'公钥', blank=True, null=True,)

    def __unicode__(self):
        return self.username

    class Meta:
        verbose_name = u'授权用户'
        verbose_name_plural = verbose_name

class Idc(models.Model):
    idcmark = models.CharField(u"机房标识", max_length=255, unique=True)
    name = models.CharField(u"机房名称", max_length=255)
    address = models.CharField(u"机房地址", max_length=100, blank=True)
    telphone = models.CharField(u"机房电话", max_length=30, blank=True)
    contact = models.CharField(u"客户经理", max_length=30, blank=True)
    contact_phone = models.CharField(u"移动电话", max_length=30, blank=True)
    rack = models.CharField(u"机柜信息", max_length=30, blank=True)
    ip_range = models.CharField(u"IP范围", max_length=30, null=True, blank=True)
    net_type = models.PositiveSmallIntegerField(verbose_name='网络类型', choices=NET_TYPE, default=0)
    bandwidth = models.CharField(u"接入带宽", max_length=30, blank=True)
    status = models.PositiveSmallIntegerField(verbose_name=u'状态', default=1)
    remark = models.TextField(u"备注信息", max_length=200, null=True, blank=True)

    def __unicode__(self):
        return [self.name, self.idcmark]

    class Meta:
        verbose_name = u'机房'
        verbose_name_plural = verbose_name

class Cabinet(models.Model):
    idc = models.ForeignKey(Idc, verbose_name=u"所在机房", on_delete=models.SET_NULL, null=True,)
    rackname = models.CharField(verbose_name=u"机柜名称", max_length=100)
    dftpower = models.IntegerField(verbose_name=u"额定功率", default='16')
    specs = models.IntegerField(verbose_name=u"规格高度", default='42', blank=True)
    minpower = models.IntegerField(verbose_name=u"最低功率", default='1', blank=True)
    maxpower = models.IntegerField(verbose_name=u"最高功率", default='10', blank=True)
    desc = models.CharField(verbose_name=u"描述", max_length=100, blank=True)

    def __unicode__(self):
        return [self.rackname, self.id]

    class Meta:
        verbose_name = u'机柜'
        verbose_name_plural = verbose_name

class Files(models.Model):
    filename = models.CharField(u"文件名称", max_length=100, unique=True)
    filesize = models.IntegerField(u"文件大小")
    filetype = models.CharField(u"文件类型", max_length=100)
    filepath = models.CharField(u"文件位置", max_length=255)
    createtime = models.DateTimeField(u"上传时间", blank=True, null=True, auto_now_add=True,)
    filehash = models.CharField(u"文件MD5", max_length=255, blank=True, unique=True)
    rack = models.ForeignKey(Cabinet, verbose_name=u"机柜", on_delete=models.SET_NULL, null=True, blank=True)

    def __unicode__(self):
        return self.filename

    class Meta:
        verbose_name = u'机柜图片'
        verbose_name_plural = verbose_name


class Contract(models.Model):
    deal_code = models.CharField(verbose_name=u"合同编号", max_length=50, unique=True)
    supplier = models.CharField(verbose_name=u"供应商", max_length=50, )
    telephone = models.CharField(verbose_name=u"联系方式", max_length=30, )
    deal_user = models.CharField(verbose_name=u"签订员工", max_length=20, )
    deal_time = models.DateField(verbose_name=u'签订时间', max_length=32, blank=True, null=True)
    period = models.IntegerField(verbose_name=u"合同期限", default=0)
    remark = models.TextField(verbose_name=u"备注信息", max_length=200, null=True, blank=True)

    def __unicode__(self):
        return self.deal_code

    class Meta:
        verbose_name = u'资产合同'
        verbose_name_plural = verbose_name

class Asset(models.Model):
    hostname = models.CharField(max_length=50, verbose_name=u"主机名", unique=True, help_text="Input Hostname")
    address = models.GenericIPAddressField(u"管理IP", max_length=15)
    other_ip = models.CharField(u"其它IP", max_length=100, null=True, blank=True)
    asset_code = models.CharField(u"资产编号", max_length=50, blank=True, unique=True)
    asset_type = models.PositiveSmallIntegerField(verbose_name=u'资产类型', choices=ASSET_TYPE, default=1)
    status = models.PositiveSmallIntegerField(verbose_name=u'状态', choices=ASSET_STATUS, default=1)
    zbx_id = models.PositiveIntegerField(verbose_name=u'ZBX编号', null=True, blank=True)
    zbx_status = models.PositiveSmallIntegerField(verbose_name=u'ZBX状态', null=True, blank=True)
    jms_id = models.CharField(verbose_name=u'JMS编号', max_length=100, null=True, blank=True)
    jms_status = models.PositiveSmallIntegerField(verbose_name=u'JMS状态', null=True, blank=True)
    idc = models.ForeignKey(Idc, verbose_name=u"机房", on_delete=models.SET_NULL, null=True, blank=True)
    rack = models.ForeignKey(Cabinet, verbose_name=u"机柜", on_delete=models.SET_NULL, null=True, blank=True)
    cont = models.ForeignKey(Contract, verbose_name=u"合同", on_delete=models.SET_NULL, null=True, blank=True)
    login = models.ForeignKey(Userauth, verbose_name=u"登录", on_delete=models.SET_NULL, null=True, blank=True)
    position = models.CharField(u"所在位置", max_length=10, null=True, blank=True)
    height = models.CharField(u"设备高度", max_length=4, default=1, blank=True)
    osver = models.CharField(u"操作系统", max_length=100, null=True, blank=True)
    vendor = models.CharField(u"设备厂商", max_length=50, null=True, blank=True)
    cpu_model = models.CharField(u"CPU型号", max_length=100, null=True, blank=True)
    cpu_num = models.CharField(u"CPU数量", max_length=4, null=True, blank=True)
    memory = models.CharField(u"内存大小", max_length=30, null=True, blank=True)
    disk = models.CharField(u"硬盘信息", max_length=255, null=True, blank=True)
    macinfo = models.CharField(u"网卡信息", max_length=50, null=True, blank=True)
    gpuinfo = models.CharField(u"显卡信息", max_length=200, null=True, blank=True)
    uptime = models.PositiveIntegerField(verbose_name=u'在线时间', default=1, null=True, blank=True)
    utilper = models.CharField(verbose_name=u"可用率", max_length=10, default='100%', null=True, blank=True)
    sncode = models.CharField(verbose_name=u"SN号码", max_length=30, blank=True)
    tags = models.ManyToManyField(Tag, verbose_name="标签", blank=True)
    puton_date = models.DateField(verbose_name=u"上架日期", blank=True, null=True)
    putoff_date = models.DateField(verbose_name=u"下架日期", blank=True, null=True)
    create_date = models.DateTimeField(verbose_name=u"创建时间", blank=True, null=True, auto_now_add=True)
    update_date = models.DateTimeField(verbose_name=u"更新时间", blank=True, null=True, auto_now=True)
    admtag = models.CharField(verbose_name=u"行政标签", max_length=80, null=True, blank=True)
    business = models.CharField(verbose_name=u"使用业务", max_length=250, null=True, blank=True)
    leader = models.CharField(verbose_name=u"负责人", max_length=100, null=True, blank=True)
    remark = models.TextField(verbose_name=u"备注信息", max_length=200, null=True, blank=True)

    def __unicode__(self):
        return self.hostname

    class Meta:
        verbose_name = u'资产设备'
        verbose_name_plural = verbose_name

class Access(models.Model):
    devname = models.ForeignKey(Asset, verbose_name=u"交换机", related_name='devname', on_delete=models.SET_NULL, null=True)
    portname = models.CharField(verbose_name=u'端口名', max_length=100)
    portmac = models.CharField(verbose_name=u'端口MAC', max_length=60)
    accdev = models.ForeignKey(Asset, verbose_name=u"接入节点", related_name='accdev', on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = u'网络设备'
        verbose_name_plural = verbose_name

class History(models.Model):
    asset = models.ForeignKey(Asset, verbose_name=u"设备", on_delete=models.SET_NULL, null=True)
    action = models.CharField(verbose_name=u"动作", max_length=100, null=True, blank=True)
    olditem = models.TextField(verbose_name=u"原记录", max_length=300, null=True, blank=True)
    newitem = models.TextField(verbose_name=u"新记录", max_length=300, null=True, blank=True)
    clientip = models.GenericIPAddressField(verbose_name=u"用户IP", max_length=15, default='127.0.0.1')
    updatetime = models.DateTimeField(verbose_name=u"更新时间", auto_now=True)
    userinfo = models.CharField(verbose_name=u"操作员", max_length=20, null=True, blank=True)

    class Meta:
        verbose_name = u'历史操作'
        verbose_name_plural = verbose_name

class Ipfarm(models.Model):
    address = models.GenericIPAddressField(u"IP地址", max_length=15)
    mask = models.CharField(verbose_name=u'子网掩码', max_length=18, default='255.255.255.0')
    macinfo = models.CharField(verbose_name=u'MAC地址', max_length=60, blank=True, null=True)
    hostname = models.CharField(verbose_name=u'主机名', max_length=50)
    update_time = models.DateTimeField(verbose_name=u"更新时间", auto_now=True)
    status = models.PositiveSmallIntegerField(verbose_name=u'状态', default=1)
    idcname = models.CharField(verbose_name=u"机房", max_length=50, blank=True, null=True)
    memo = models.CharField(verbose_name=u'备注', max_length=200, blank=True, null=True)

    class Meta:
        verbose_name = u'IP分配'
        verbose_name_plural = verbose_name