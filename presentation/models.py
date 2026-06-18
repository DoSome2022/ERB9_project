from django.db import models

# Create your models here.
class Presentation(models.Model):
    title = models.CharField(max_length=200, verbose_name="簡報標題")

    def __str__(self):
        return self.title
    
class Slide(models.Model):
    presentation = models.ForeignKey(Presentation, on_delete=models.CASCADE , related_name='slides')
    order = models.PositiveIntegerField(default=0 , verbose_name="順序")
    content = models.TextField(verbose_name="內容 (支援 HTML)")
    bg_color = models.CharField(max_length=7 , default="#ffffff" , verbose_name="背景顏色 (例如 #ff0000)")
    image = models.ImageField(upload_to='slides/', null=True, blank=True, verbose_name="投影片圖片")

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.presentation.title} - 第 {self.order} 頁"