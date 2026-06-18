#/Users/user/Desktop/code/django/config/custom_dashboard/models.py
from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True , verbose_name="部門名稱")
    code = models.CharField(max_length=50, unique=True, verbose_name="部門代碼")
    description = models.TextField(blank=True , verbose_name="描述")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "部門"
        verbose_name_plural = "部門"

class FormDefinition(models.Model):
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='forms',
        verbose_name="所屬部門"
    )
    name = models.CharField(max_length=200 , verbose_name="表格名稱" )
    slug = models.SlugField(unique=True , verbose_name="唯一標認")
    description = models.TextField(blank=True , verbose_name="描述")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.department.name} - {self.name}"
    
    class Meta:
        verbose_name = "自定義表格"
        verbose_name_plural = "自定義表格"

class FormField(models.Model):
    FIELD_TYPES = [
        ('char', '单行文本'),
        ('text', '多行文本'),
        ('integer', '整数'),
        ('float', '浮点数'),
        ('boolean', '布尔值'),
        ('date', '日期'),
        ('image', '图片'),
        ('file', '文件'),
        ('select', '下拉选择'),
        ('multi_select', '多选'),
    ]
        
    form = models.ForeignKey(FormDefinition, on_delete=models.CASCADE, related_name='fields' , verbose_name='所屬表格')
    label = models.CharField(max_length=100, verbose_name='字段标签')
    field_type = models.CharField(max_length=20, choices=FIELD_TYPES , verbose_name="字段類型")
    required = models.BooleanField(default=False , verbose_name="是否必填")
    options = models.JSONField(blank=True , null=True , verbose_name="額外選項")
    order = models.IntegerField(default=0, verbose_name="排序")

    def __str__(self):
        return f"[{self.form.name}] {self.label}"
    
    class Meta:
        ordering = ['order']
        verbose_name = "字段定義"
        verbose_name_plural = "字段定義"
    

class FormRecord(models.Model):
    form = models.ForeignKey(
        FormDefinition, on_delete=models.CASCADE, related_name='records',verbose_name="所屬表格"
    )
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True , verbose_name="提交部門"
    )
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL , null=True , blank=True)
    data = models.JSONField(verbose_name="字段數據")
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20, 
        choices=[('draft', '草稿'), ('submitted', '已提交'), ('approved', '已通过')],
        default='submitted',
        verbose_name="狀態"
    )
    
    def __str__(self):
        return f"記錄 #{self.pk} - {self.form.name}"
    
    class Meta:
        verbose_name = "數據記錄"
        verbose_name_plural = "數據記錄"