#/Users/user/Desktop/code/django/config/dynamic_table/models.py
from django.db import models
from django.contrib.auth.models import User
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

# Create your models here.

class TableDefinition(models.Model):
    name = models.CharField(max_length=225, unique=True , verbose_name='表格名稱')
    description = models.TextField(blank=True, verbose_name="描述")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "自定義表格"
        verbose_name_plural = "自定義表格"

class FieldDefinition(models.Model):

    FIELD_TYPES=[
        ('char', '单行文本'),
        ('text', '多行文本'),
        ('integer', '整数'),
        ('float', '浮点数'),
        ('image', '图片'),
        ('file', '文件'),
        ('boolean', '布尔值'),
        ('date', '日期'),
        ('datetime', '日期时间'),
    ]

    table = models.ForeignKey(TableDefinition , on_delete=models.CASCADE, db_constraint=False, related_name='fields')
    name = models.CharField(max_length=100, verbose_name="字段名稱")
    label = models.CharField(max_length=100, verbose_name="顯示標籤")
    field_type = models.CharField(max_length=20, choices=FIELD_TYPES , verbose_name="字段類型")
    required = models.BooleanField(default=False, verbose_name="是否必填")
    order = models.IntegerField(default=0 , verbose_name="排序") 
    options = models.JSONField(blank=True, null=True , verbose_name="额外選項")

    def __str__(self):
        return f"[{self.table.name}] {self.label}"
    
    class Meta:
        ordering = ['order']
        verbose_name = "字段定義"
        verbose_name_plural = "字段定義"
    
class Record(models.Model):
    table = models.ForeignKey(TableDefinition,on_delete=models.CASCADE, db_constraint=False,related_name='records')
    created_by = models.ForeignKey(User , on_delete=models.SET_NULL, null=True , blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE , null=True , blank=True)
    object_id = models.PositiveIntegerField(null=True , blank=True)
    content_object = GenericForeignKey('content_type','object_id')
    data = models.JSONField(verbose_name="數據")

    def __str__(self):
        return f"記錄 #{self.pk}-{self.table.name}"
    
    class Meta:
        verbose_name = "數據記據"
        verbose_name_plural = "數據記錄"