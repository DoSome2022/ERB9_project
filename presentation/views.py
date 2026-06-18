# from django.shortcuts import render , get_object_or_404 ,redirect
# from .models import Presentation , Slide
# from django.views.generic import CreateView, UpdateView , DeleteView
# from django.urls import reverse_lazy
# from .forms import PresentationForm, SlideFormset
# from django.forms import modelformset_factory
# from django.forms import inlineformset_factory

# # Create your views here.

# def presentation_player(request,pk):
#     presentation = get_object_or_404(Presentation, pk=pk)
#     slides = presentation.slides.all()

#     return render(request, 'presentation/player.html',{
#         'presentation': presentation,
#         'slides':slides
#     })

# class PresentationCreateView(CreateView):
#     model = Presentation
#     fields = ['title']
#     template_name = 'presentation/presentation_form.html'
#     success_url = reverse_lazy('presentation:presentation_list')

# class PresentationUpdateView(UpdateView):
#     model = Presentation
#     fields = ['title']
#     template_name = 'presentation/presentation_form.html'
#     success_url = reverse_lazy('presentation:presentation_list')

# class PresentationDeleteView(DeleteView):
#     model = Presentation
#     template_name = 'presentation/presentation_confirm_delete.html'
#     success_url = reverse_lazy('presentation:presentation_list')

# def presentation_list(request):
#     presentations = Presentation.objects.all()
#     return render(request , 'presentation/presentation_list.html',{'presentations': presentations})



# def presentation_edit_view(request, pk):
#     presentation = get_object_or_404(Presentation, pk=pk)
#     return render_presentation_form(request, presentation)

# # --- 這是我們新寫的 Create View (用來建立全新的) ---
# def presentation_create_view(request):
#     # 建立一個全新的、還沒存入資料庫的 Presentation 物件
#     new_presentation = Presentation() 
#     return render_presentation_form(request, new_presentation)



# def render_presentation_form(request, presentation_instance):
#     """
#     這個函式負責處理「建立」與「編輯」兩套邏輯。
#     核心修正：解決新物件沒有 PK 時無法執行 .slides.all() 的問題。
#     """
#     # 1. 定義 Prefix (必須與你的 JavaScript 邏輯一致)
#     my_prefix = 'slides'

#     # 2. 判斷目前這個物件是「全新的」還是「從資料庫抓出來的」
#     # 如果 pk 是 None，代表它是新的，還沒存進資料 
#     is_new = presentation_instance.pk is None

#     if request.method == 'POST':
#         # --- [處理儲存邏輯] ---
#         # 處理主表單 (Presentation)
#         form = PresentationForm(request.POST, request.FILES, instance=presentation_instance)
        
#         # 處理子表單 (Slide)
#         # 這裡我們直接用 instance，不需要傳入 queryset，因為 POST 時我們要的是「存入」
#         formset = SlideFormset(request.POST, 
#                                request.FILES, 
#                                instance=presentation_instance, 
#                                prefix=my_prefix)

#         if form.is_valid() and formset.is_valid():
#             # 先存主表 (這樣 presentation 就有了 ID)
#             form.save()
#             # 再存子表
#             formset.save()
#             return redirect('presentation:presentation_list')
#         else:
#             # 如果驗證失敗，則往下走進入 GET 邏輯重新渲染頁面 (展示錯誤訊息)
#             pass 
#     else:
#         # --- [處理顯示邏輯 (GET)] ---
#         # 處理主表單
#         form = PresentationForm(instance=presentation_instance)
        
#         # 處理子表單
#         if is_new:
#             # 如果是全新的物件，不要去觸發 .slides.all()
#             # 這樣就不會出現 "needs to have a primary key" 的錯誤
#             formset = SlideFormset(instance=presentation_instance, 
#                                    prefix=my_prefix)
#         else:
#             # 如果是既有的物件，我們才去抓取它原本擁有的 slides
#             qs = presentation_instance.slides.all()
#             formset = SlideFormset(presentation_instance, 
#                                    queryset=qs, 
#                                    prefix=my_prefix)

#     # 3. 最後統一回傳渲染
#     return render(request, 'presentation/presentation_edit.html', {
#         'presentation': presentation_instance,
#         'form': form,
#         'formset': formset
#     })



from django.shortcuts import render, get_object_or_404, redirect
from .models import Presentation, Slide
from django.views.generic import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .forms import PresentationForm, SlideFormset
import logging

logger = logging.getLogger(__name__)

# -------------------------------------------------------------------------
# 1. 輔助函式 - 修正版
# -------------------------------------------------------------------------

def render_presentation_form(request, presentation_instance):
    """
    此函式同時處理「建立」與「編輯」的渲染與儲存
    """
    my_prefix = 'slides'
    is_new = presentation_instance.pk is None

    # --- 處理 POST 請求 ---
    if request.method == 'POST':
        form = PresentationForm(request.POST, request.FILES, instance=presentation_instance)
        formset = SlideFormset(request.POST, request.FILES, instance=presentation_instance, prefix=my_prefix)

        if form.is_valid() and formset.is_valid():
            presentation_saved = form.save()
            formset.save()
            return redirect('presentation:presentation_list')
        # 驗證失敗會繼續往下到 GET 邏輯顯示錯誤

    # --- 處理 GET 請求 ---
    else:
        form = PresentationForm(instance=presentation_instance)
        
        # ✅ 修正：正確初始化 formset
        if is_new:
            # 新物件：不傳 queryset
            formset = SlideFormset(instance=presentation_instance, prefix=my_prefix)
        else:
            # 已存在物件：傳入現有的 slides
            formset = SlideFormset(instance=presentation_instance, prefix=my_prefix)

    # 統一回傳
    return render(request, 'presentation/presentation_edit.html', {
        'presentation': presentation_instance,
        'form': form,
        'formset': formset,
        'is_new': is_new
    })


# -------------------------------------------------------------------------
# 2. 視圖函數
# -------------------------------------------------------------------------

def presentation_list(request):
    """列出所有簡報"""
    presentations = Presentation.objects.all()
    # ✅ 確認模板名稱是否正確
    return render(request, 'presentation/presentation_list.html', {'presentations': presentations})

def presentation_create_view(request):
    """建立新簡報"""
    new_presentation = Presentation()
    return render_presentation_form(request, new_presentation)

def presentation_edit_view(request, pk):
    """編輯既有簡報"""
    presentation = get_object_or_404(Presentation, pk=pk)
    return render_presentation_form(request, presentation)

def presentation_player(request, pk):
    """播放模式"""
    presentation = get_object_or_404(Presentation, pk=pk)
    slides = presentation.slides.all()
    return render(request, 'presentation/player.html', {
        'presentation': presentation,
        'slides': slides
    })


# -------------------------------------------------------------------------
# 3. 類別視圖
# -------------------------------------------------------------------------

class PresentationDeleteView(DeleteView):
    model = Presentation
    template_name = 'presentation/presentation_confirm_delete.html'
    success_url = reverse_lazy('presentation:presentation_list')