from django import forms
from .models import Presentation, Slide

class PresentationForm(forms.ModelForm):
    class Meta:
        model = Presentation
        fields = ['title']

# 使用 inlineformset_factory 建立一個「工廠」
# 這會自動幫你處理 Presentation 與 Slide 之間的關係
from django.forms import inlineformset_factory

SlideFormset = inlineformset_factory(
    Presentation,
    Slide,
    fields=['order','content','bg_color','image'],
    extra=1,
    can_delete=True
)