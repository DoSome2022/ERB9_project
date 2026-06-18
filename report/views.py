# config/report/views.py
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import admin
from django.shortcuts import render, get_object_or_404
from .models import Report, Category, ProductionType, ProductionMonth

@staff_member_required
def report_page_List(request):
    """報告卷宗列表"""
    context = {
        'title': '所有報告列表',
        'reports': Report.objects.all()  # 這裡會抓取所有數據
    }
    return render(request, 'admin/report_list.html', context)

@staff_member_required
def report_page_R_List(request, r_id):
    """分類列表"""
    report = get_object_or_404(Report, pk=r_id)
    context = {
        'title': f'報告 [{report.name}] 的分類列表',
        'report': report,
        'categories': Category.objects.filter(report=report),
    }
    return render(request, 'admin/report_categories_view.html', context)

@staff_member_required
def report_page_R_C_List(request, r_id, c_id):
    """產業類型列表"""
    report = get_object_or_404(Report, pk=r_id)
    category = get_object_or_404(Category, pk=c_id, report=report)
    context = {
        'title': f'分類 [{category.name}] 的產業類型',
        'report': report,
        'category': category,
        'types': ProductionType.objects.filter(category=category)  # ← 这里是 types（复数）
    }
    # 👇 重點修復：用 render 函數返回頁面
    return render(request, 'admin/report_ct_list.html', context)

@staff_member_required
def report_page_R_C_T_List(request, r_id, c_id, t_id):
    """月份數據列表"""
    report = get_object_or_404(Report, pk=r_id)
    category = get_object_or_404(Category, pk=c_id, report=report)
    p_type = get_object_or_404(ProductionType, pk=t_id, category=category)

    context = {
        'title': f'類型 [{p_type.name}] 的月份數據',
        'report': report,
        'category': category,
        'p_type': p_type,
        'type': p_type,          # ← 添加这一行，解决 NoReverseMatch 问题
        'p_month': ProductionMonth.objects.filter(p_type=p_type)       
    }
    return render(request, 'admin/report_ctm_list.html', context)


@staff_member_required
def report_page_r_c_t_m_list(request, r_id, c_id, t_id, m_id):
    """最終儀表板"""
    report = get_object_or_404(Report, pk=r_id)
    category = get_object_or_404(Category, pk=c_id, report=report)
    p_type = get_object_or_404(ProductionType, pk=t_id, category=category)
    p_month = get_object_or_404(ProductionMonth, pk=m_id, p_type=p_type)

    # 👇 重點修復：admin.site (不是 ste)
    context = admin.site.each_context(request)
    
    # 👇 重點修復：context.update 是函數呼叫，不要加等號 =
    context.update({
        'report_name': report.name,
        'category_name': category.name,
        'type_name': p_type.name,
        'month_name': p_month.month_name,
        'data_value': p_month.value,
        'title': '動態資料儀表板',
    })

    return render(request, 'admin/chain_result.html', context)
