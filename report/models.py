# /Users/user/Desktop/code/django/config/report/models.py
# report/models.py (这才是放 Model 的正确地方)
from django.db import models

class Report(models.Model):
    name = models.CharField(max_length=50)
    def __str__(self): return self.name

class Category(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, null=True) # 关联 Report
    name = models.CharField(max_length=50)
    def __str__(self): return self.name

class ProductionType(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True)
    name = models.CharField(max_length=50) # 比如：粮食
    def __str__(self): return self.name

class ProductionMonth(models.Model):
    p_type = models.ForeignKey(ProductionType, on_delete=models.CASCADE, null=True)
    month_name = models.CharField(max_length=20) # 比如：四月
    value = models.IntegerField(default=0) # 动态数据
    content = models.TextField(blank=True, default='', verbose_name='')
    def __str__(self): return self.month_name

