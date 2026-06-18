# config/report/admin.py
from django.contrib import admin
from django.urls import path
from django.shortcuts import render, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from .models import Report, Category, ProductionType, ProductionMonth

# ---------- 自定义视图函数（放在admin.py里，也可以用单独的views模块，但这里方便演示）----------

def report_categories_view(request, r_id):
    """报告的分类列表页面"""
    report = get_object_or_404(Report, pk=r_id)
    categories = Category.objects.filter(report=report)
    
    # 使用 admin.site.each_context 获取 admin 公共上下文
    context = admin.site.each_context(request)
    context.update({
        'title': f'报告: {report.name} - 分类目录',
        'report': report,
        'categories': categories,
        'opts': Report._meta,   # 用于面包屑和模板
    })
    return render(request, 'admin/report_categories_view.html', context)


def report_types_view(request, r_id, c_id):
    """分类下的产业类型列表"""
    report = get_object_or_404(Report, pk=r_id)
    category = get_object_or_404(Category, pk=c_id, report=report)
    types = ProductionType.objects.filter(category=category)
    
    context = admin.site.each_context(request)
    context.update({
        'title': f'分类: {category.name} - 产业类型',
        'report': report,
        'category': category,
        'types': types,
        'opts': Report._meta,
    })
    return render(request, 'admin/report_types_view.html', context)


def report_months_view(request, r_id, c_id, t_id):
    """产业类型下的月份数据"""
    report = get_object_or_404(Report, pk=r_id)
    category = get_object_or_404(Category, pk=c_id, report=report)
    p_type = get_object_or_404(ProductionType, pk=t_id, category=category)
    months = ProductionMonth.objects.filter(p_type=p_type)
    
    context = admin.site.each_context(request)
    context.update({
        'title': f'类型: {p_type.name} - 月份数据',
        'report': report,
        'category': category,
        'p_type': p_type,
        'months': months,
        'opts': Report._meta,
    })
    return render(request, 'admin/report_months_view.html', context)


def report_detail_view(request, r_id, c_id, t_id, m_id):
    """最终仪表盘页面（单个月份数据的详情）"""
    report = get_object_or_404(Report, pk=r_id)
    category = get_object_or_404(Category, pk=c_id, report=report)
    p_type = get_object_or_404(ProductionType, pk=t_id, category=category)
    month = get_object_or_404(ProductionMonth, pk=m_id, p_type=p_type)
    
    context = admin.site.each_context(request)
    context.update({
        'title': '动态数据仪表板',
        'report_name': report.name,
        'category_name': category.name,
        'type_name': p_type.name,
        'month_name': month.month_name,
        'data_value': month.value,
        'opts': Report._meta,
    })
    return render(request, 'admin/chain_result.html', context)


# ---------- ModelAdmin 注册 ----------

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    verbose_name = "報告卷宗"
    verbose_name_plural = "報告卷宗"
    list_display = ('name',)

    # 在列表页添加链接，方便跳转到自定义视图
    def view_categories_link(self, obj):
        from django.utils.html import format_html
        url = f'/admin/report/report/{obj.pk}/categories/'
        return format_html('<a href="{}">查看分类</a>', url)
    view_categories_link.short_description = '操作'
    list_display = ('name', 'view_categories_link')

    # ***** 关键：添加自定义 URL *****
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            # 路径: /admin/report/report/<r_id>/categories/
            path('<int:r_id>/categories/',
                 self.admin_site.admin_view(report_categories_view),   # 使用 admin_view 进行权限控制
                 name='report-categories'),
            # /admin/report/report/<r_id>/categories/<c_id>/types/
            path('<int:r_id>/categories/<int:c_id>/types/',
                 self.admin_site.admin_view(report_types_view),
                 name='report-types'),
            # /admin/report/report/<r_id>/categories/<c_id>/types/<t_id>/months/
            path('<int:r_id>/categories/<int:c_id>/types/<int:t_id>/months/',
                 self.admin_site.admin_view(report_months_view),
                 name='report-months'),
            # /admin/report/report/<r_id>/categories/<c_id>/types/<t_id>/months/<m_id>/detail/
            path('<int:r_id>/categories/<int:c_id>/types/<int:t_id>/months/<int:m_id>/detail/',
                 self.admin_site.admin_view(report_detail_view),
                 name='report-detail'),
        ]
        return custom_urls + urls  # 自定义 URL 在 Django 内置 URL 之前，避免被覆盖


# ---------- 其他 ModelAdmin 保持不变 ----------
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    verbose_name = "分類"
    verbose_name_plural = "分類目錄"
    list_display = ('name', 'report')

@admin.register(ProductionType)
class TypeAdmin(admin.ModelAdmin):
    verbose_name = "類型"
    verbose_name_plural = "產業類型"
    list_display = ('name', 'category')

@admin.register(ProductionMonth)
class MonthAdmin(admin.ModelAdmin):
    verbose_name = "月份"
    verbose_name_plural = "月份數據"
    list_display = ('p_type', 'month_name', 'value')

admin.site.site_header = "管理系統"
admin.site.site_title = "管理系統"
