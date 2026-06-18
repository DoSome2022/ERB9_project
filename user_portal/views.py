from django.shortcuts import render ,get_object_or_404 , redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib import messages
from django.db.models import Q
from custom_dashboard.models import Department , FormDefinition ,  FormRecord
from django.contrib import admin

import random  # ← 添加這一行

from django.db.models import Count 
from django.db.models.functions import TruncMonth
from django.utils import timezone
from datetime import timedelta
from .chart_utils import (render_bar_chart, render_horizontal_bar_chart, render_donut_chart , render_line_chart , render_kpi_card ,render_radar_chart ,render_waterfall_chart,render_heatmap,render_stacked_area_chart,render_gauge_chart,render_scatter_chart)

from report.models import Report , Category , ProductionType , ProductionMonth
from django.db.models import Sum

# Create your views here.

@login_required
def admin_table_store(request):
    query = request.GET.get('q' , '')
    tables = FormDefinition.objects.all().select_related('department')
    if query:
        tables = tables.filter(
            Q(name__icontains = query) | Q(department__name__icontains=query)
        )

    context = admin.site.each_context(request)
    context.update({
        'title':'表格',
        'tables': tables,
        'query': query
    })
    return render(request,'admin/table_store.html',context)

@login_required
def admin_table_detail(request, table_id):
    table = get_object_or_404(FormDefinition, pk=table_id)
    fields = table.fields.all().order_by('order')
    record_count = table.records.count()

    context = admin.site.each_context(request)
    context.update({
        'title': f'表格詳情 - {table.name}',
        'table': table,
        'fields': fields,
        'record_count': record_count,
    })
    return render(request, 'admin/table_detail.html', context)

@login_required
def admin_table_records(request, table_id):
    table = get_object_or_404(FormDefinition, pk=table_id)
    fields = table.fields.all().order_by('order')
    records = table.records.all().select_related('department')

    query = request.GET.get('q','')
    if query:
        from django.db.models import Q as Q2
        records = records.filter(data_icontains=query)

    paginator = Paginator(records, 20)
    page_number = request.GET.get('page',1)
    page_obj = paginator.get_page(page_number)

    processed_records = []
    for rec in page_obj:
        row = { 'id': rec.pk , 'data_list':[] }
        for field in fields:
            value = rec.data.get(field.label, '')
            row['data_list'].append({
                'label': field.label,
                'value': value,
                'field_type': field.field_type,
            })
        row['department_name'] = rec.department.name if rec.department else '-'
        row['submitted_at'] = rec.submitted_at
        processed_records.append(row)

    context = admin.site.each_context(request)
    context.update({
        'title': f'數據記錄 - {table.name}',
        'table' : table,
        'fields' : fields,
        'records' : processed_records,
        'page_obj' : page_obj,
        'query' : query
    })

    return render(request, 'admin/table_records.html', context)


@login_required
def admin_record_detail(request, record_id):
    record = get_object_or_404(FormRecord , pk=record_id)
    table = record.form
    fields = table.fields.all().order_by('order')

    field_values = []
    for field in fields:
        value = record.data.get(field.label, '')
        field_values.append({
            'label': field.label,
            'value': value,
            'field_type': field.field_type,
        })

    context = admin.site.each_context(request)
    context.update({
        'title': f'表格詳情 #{record.pk} - {table.name}',
        'record': record,
        'table': table,
        'field_values': field_values,
    })

    return render(request, 'admin/record_detail.html', context)


def department_list(request):
    query = request.GET.get('q','')
    departments = Department.objects.all()
    if query:
        departments = departments.filter(name__icontains=query)
    paginator = Paginator(departments,9)
    page_number = request.GET.get('page',1)
    page_obj = paginator.get_page(page_number)
    context = {
        'title': '部門列表',
        'page_obj': page_obj,
        'query': query
    }
    return render(request, 'user_portal/department_list.html',context)

def department_forms(request, dept_id):
    department = get_object_or_404(Department, pk=dept_id)
    forms = department.forms.all()
    context = {
        'title' : f'{department.name} - 可用表格',
        'department': department,
        'forms': forms
    }
    return render(request , 'user_portal/department_forms.html',context)

def fill_form(request, dept_id , form_id):
    department = get_object_or_404(Department , pk=dept_id)
    form_def = get_object_or_404(FormDefinition , pk= form_id , department= department)
    fields = form_def.fields.all().order_by('order')

    if request.method == 'POST':
        data = {}
        for field in fields:
            value = request.POST.get(field.label)
            if field.field_type == 'boolean':
                value = value == 'on'
            elif field.field_type == 'integer':
                value = int(value) if value else None
            elif field.field_type == 'float':
                value = float(value) if value else None
            data[field.label] = value

        FormRecord.objects.create(
            form=form_def,
            department=department,
            created_by=request.user,
            data=data,
            status='submitted'
        )
        messages.success(request, '提交成功')
        return redirect('user_portal:department_forms', dept_id=dept_id)
    
    context = {
        'title' : f'填寫表格 - {form_def.name}',
        'department': department,
        'form_def': form_def,
        'fields': fields,
    }
    return render(request, 'user_portal/fill_form.html', context)


def minister_reports(request):
    """ 大臣報告列表頁 """
    reports = Report.objects.all()
    context = {
        'title': '大臣報告書',
        'reports': reports,
    } 
    return render(request, 'user_portal/minister_reports.html',context)

def minister_report_detail(request, report_id):
    """ 大臣完整報告書 """
    report = get_object_or_404(Report, pk=report_id)
    categories = Category.objects.filter(report = report)

    category_data = []
    for cat in categories:
        types = ProductionType.objects.filter(category=cat)
        type_data = []
        for pt in types:
            months = ProductionMonth.objects.filter(p_type=pt)
            total_value = months.aggregate(total=Sum('value'))['total'] or 0
            type_data.append({
                'type':pt,
                'months': months,
                'total_value': total_value,
                'month_count': months.count(),
            })
        category_data.append({
            'category': cat,
            'types': type_data,
            'total_types': len(type_data),
            'total_value': sum(t['total_value'] for t in type_data )
        })

    total_categories = len(category_data)
    total_types = sum(c['total_types'] for c in category_data )
    total_months = ProductionMonth.objects.filter(
        p_type__category__report= report
    ).count()
    total_value = ProductionMonth.objects.filter(
        p_type__category__report= report
    ).aggregate(total=Sum('value'))['total'] or 0

    context = {
        'title': f'{report.name}報告書',
        'report': report,
        'category_data': category_data,
        'total_categories': total_categories,
        'total_types': total_types,
        'total_months': total_months,
        'total_value': total_value,
    }           
    return render(request, 'user_portal/minister_report_detail.html', context)

def minister_report_create(request):
    """創建報告書數據 - 給大臣使用的錄入頁面"""
    selected_report_id = request.session.get('create_report_id')
    selected_category_id = request.session.get('create_category_id')
    selected_type_id = request.session.get('create_type_id')

    if request.method == 'POST':
        action = request.POST.get('action', '')

        if action == 'select_report':
            report_id = request.POST.get('report_id')
            if report_id:
                request.session['create_report_id'] = int(report_id)
                for key in ['create_category_id', 'create_type_id']:
                    request.session.pop(key, None)
                return redirect('user_portal:minister_report_create')
            else:
                messages.error(request, '請選一位大臣')

        elif action == 'add_category':
            report_id = request.POST.get('report_id')
            name = request.POST.get('name', '').strip()
            if report_id and name:
                cat = Category.objects.create(report_id=int(report_id), name=name)
                request.session['create_category_id'] = cat.pk
                request.session.pop('create_type_id', None)
                messages.success(request, f'分類 "{name}" 添加成功！')
                return redirect('user_portal:minister_report_create')
            else:
                messages.error(request, '請輸入分類名稱')

        elif action == 'select_category':
            cat_id = request.POST.get('category_id')
            if cat_id:
                request.session['create_category_id'] = int(cat_id)
                request.session.pop('create_type_id', None)
                return redirect('user_portal:minister_report_create')

        elif action == 'add_type':
            cat_id = request.POST.get('category_id')
            name = request.POST.get('name', '').strip()
            if cat_id and name:
                pt = ProductionType.objects.create(category_id=int(cat_id), name=name)
                request.session['create_type_id'] = pt.pk
                messages.success(request, f'類型 "{name}" 添加成功！')
                return redirect('user_portal:minister_report_create')
            else:
                messages.error(request, '請輸入類型名稱')

        elif action == 'select_type':
            type_id = request.POST.get('type_id')
            if type_id:
                request.session['create_type_id'] = int(type_id)
                return redirect('user_portal:minister_report_create')

        elif action == 'add_month':
            type_id = request.POST.get('type_id')
            month_name = request.POST.get('month_name', '').strip()
            value = request.POST.get('value', 0)
            content = request.POST.get('content', '').strip()  # ✅ 獲取報告內容
            if type_id and month_name:
                ProductionMonth.objects.create(
                    p_type_id=int(type_id),
                    month_name=month_name,
                    value=int(value) if value else 0,
                    content=content,  # ✅ 保存內容
                )
                messages.success(request, f'月份 "{month_name} = {value}" 添加成功！')
                return redirect('user_portal:minister_report_create')
            else:
                messages.error(request, '請填寫月份名稱和數值')

        elif action == 'clear_all':
            for key in ['create_report_id', 'create_category_id', 'create_type_id']:
                request.session.pop(key, None)
            return redirect('user_portal:minister_report_create')

    # ===== 獲取當前選中的數據 =====
    selected_report = None
    selected_category = None
    selected_type = None

    if selected_report_id:
        try:
            selected_report = Report.objects.get(pk=selected_report_id)
        except Report.DoesNotExist:
            selected_report_id = None

    if selected_category_id and selected_report:
        try:
            selected_category = Category.objects.get(pk=selected_category_id, report=selected_report)
        except Category.DoesNotExist:
            selected_category_id = None

    if selected_type_id and selected_category:
        try:
            selected_type = ProductionType.objects.get(pk=selected_type_id, category=selected_category)
        except ProductionType.DoesNotExist:
            selected_type_id = None

    # 獲取相關數據
    categories = Category.objects.filter(report=selected_report) if selected_report else []
    types = ProductionType.objects.filter(category=selected_category) if selected_category else []
    months = ProductionMonth.objects.filter(p_type=selected_type) if selected_type else []

    # 獲取月份選項
    month_choices = [
        ('1-3', '第一季度（1-3月）'),
        ('4-6', '第二季度（4-6月）'),
        ('7-9', '第三季度（7-9月）'),
        ('10-12', '第四季度（10-12月）'),
        ('春季', '春季'),
        ('夏季', '夏季'),
        ('秋季', '秋季'),
        ('冬季', '冬季'),
        ('全年', '全年'),
        ('一月', '一月'), ('二月', '二月'), ('三月', '三月'),
        ('四月', '四月'), ('五月', '五月'), ('六月', '六月'),
        ('七月', '七月'), ('八月', '八月'), ('九月', '九月'),
        ('十月', '十月'), ('十一月', '十一月'), ('十二月', '十二月'),
    ]

    context = {
        'title': '創建報告書',
        'reports': Report.objects.all(),
        'selected_report': selected_report,
        'selected_category': selected_category,
        'selected_type': selected_type,
        'categories': categories,
        'types': types,
        'months': months,
        'month_choices': month_choices,
    }
    return render(request, 'user_portal/minister_report_create.html', context)


def minister_report_content(request, month_id):
    """ 查看單條報告者的詳細內容 """
    month = get_object_or_404(ProductionMonth , pk=month_id)
    p_type = month.p_type
    category = p_type.category
    report = category.report if category else None

    context = {
        'title': f'{report.name if report else ""} - {month.month_name}報告',
        'report': report,
        'category': category,
        'p_type': p_type,
        'month': month
    }
    return render(request, 'user_portal/minister_report_content.html', context)

@login_required
def true_dashboard(request):
    # === 獲取選擇的多個部門 ID（使用 getlist 支援多選） ===
    dept_ids_list = request.GET.getlist('dept_ids')
    
    if 'dept_ids' in request.GET:
        # ✅ URL 中有 dept_ids 參數 → 表單被提交了
        if dept_ids_list:
            # 有勾選部門
            dept_ids_str = ','.join(dept_ids_list)
            request.session['dashboard_dept_ids'] = dept_ids_str
            selected_dept_ids = [int(x) for x in dept_ids_list if x.strip().isdigit()]
        else:
            # 提交表單但沒勾任何部門 → 清除 session
            request.session.pop('dashboard_dept_ids', None)
            selected_dept_ids = []
    else:
        # ✅ URL 中沒有任何 dept_ids 參數（例如點「清除全部」或從選單進入）
        # → 直接清除 session，顯示全部部門
        request.session.pop('dashboard_dept_ids', None)
        selected_dept_ids = []
    
    # === 根據選擇的部門過濾數據 ===
    if selected_dept_ids:
        selected_depts = Department.objects.filter(pk__in=selected_dept_ids)
        records_qs = FormRecord.objects.filter(department_id__in=selected_dept_ids)
        forms_qs = FormDefinition.objects.filter(department_id__in=selected_dept_ids)
        dept_qs = Department.objects.filter(pk__in=selected_dept_ids)
    else:
        selected_depts = Department.objects.none()
        records_qs = FormRecord.objects.all()
        forms_qs = FormDefinition.objects.all()
        dept_qs = Department.objects.all()
    
    # === KPI 數據 ===
    total_records = records_qs.count()
    total_departments = dept_qs.count()
    total_forms = forms_qs.count()
    first_of_month = timezone.now().replace(day=1)
    monthly_new = records_qs.filter(submitted_at__gte=first_of_month).count()
    
    # === 每月提交趨勢 ===
    twelve_months_ago = timezone.now() - timedelta(days=365)
    monthly_data = (
        records_qs
        .filter(submitted_at__gte=twelve_months_ago)
        .annotate(month=TruncMonth('submitted_at'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )
    months_labels = [item['month'].strftime('%Y-%m') for item in monthly_data]
    months_counts = [item['count'] for item in monthly_data]
    
    # === 部門數據 ===
    dept_data = (
        dept_qs
        .annotate(record_count=Count('forms__records'))
        .values('name', 'record_count')
        .order_by('-record_count')
    )
    dept_labels = [d['name'] for d in dept_data]
    dept_counts = [d['record_count'] for d in dept_data]
    
    # === 表格數據 ===
    form_data = (
        forms_qs
        .annotate(record_count=Count('records'))
        .values('name', 'record_count')
        .order_by('-record_count')[:8]
    )
    form_labels = [f['name'] for f in form_data]
    form_counts = [f['record_count'] for f in form_data]
    
    recent_records = records_qs.select_related('form', 'department').order_by('-submitted_at')[:10]
    
    # === 生成圖表（與之前相同） ===
    line_chart_svg = render_line_chart(months_counts, months_labels, title="📈 每月提交趨勢", width=550, height=300)
    donut_chart_svg = render_donut_chart(dept_counts, dept_labels, title="🥧 各部門記錄佔比", size=350)
    bar_chart_svg = render_horizontal_bar_chart(form_counts, form_labels, title="📊 各表格記錄數 Top 8", width=550)
    
    # 雷達圖
    dimensions = ['吏治', '戶政', '禮儀', '兵備', '刑名', '工造']
    radar_series = []
    for dept in dept_data[:4]:
        seed = hash(dept['name'])
        random.seed(seed)
        values = [random.randint(20, 100) for _ in range(6)]
        radar_series.append({'name': dept['name'], 'values': values})
    radar_chart_svg = render_radar_chart(radar_series, dimensions, dimensions, title="🎯 六部考績 · 各部門多維度評比", size=350)
    
    # 熱力圖
    time_labels = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']
    day_labels = ['週一', '週二', '週三', '週四', '週五', '週六', '週日']
    random.seed(42 if not selected_dept_ids else sum(selected_dept_ids))
    heatmap_data = [[random.randint(0, 20) for _ in range(12)] for _ in range(7)]
    heatmap_svg = render_heatmap(heatmap_data, time_labels, day_labels, title="🔥 十二時辰 · 奏摺提交活躍度", width=500, height=280)
    
    # 瀑布圖
    if form_labels:
        wf_data = form_counts[:6]
        wf_labels = form_labels[:6]
        waterfall_data_full = [wf_data[0]] + [wf_data[i] - wf_data[i-1] for i in range(1, len(wf_data))] + [sum(wf_data)]
        waterfall_labels_full = [wf_labels[0]] + [f'變化{i}' for i in range(1, len(wf_labels))] + ['總計']
    else:
        waterfall_data_full = [0]
        waterfall_labels_full = ['暫無']
    waterfall_svg = render_waterfall_chart(waterfall_data_full, waterfall_labels_full, title="🌊 錢糧流水 · 記錄數增減變化", width=480, height=280)
    
    # 堆疊面積圖
    stacked_series = []
    for i, dept in enumerate(dept_data[:4]):
        random.seed(hash(dept['name']))
        values = [random.randint(0, 20) for _ in range(len(months_labels))]
        stacked_series.append({'name': dept['name'], 'values': values})
    if not stacked_series:
        stacked_series = [{'name': '暫無', 'values': [0]}]
    x_labels = months_labels if months_labels else ['暫無']
    stacked_area_svg = render_stacked_area_chart(stacked_series, [s['name'] for s in stacked_series], x_labels, title="📊 各州府貢賦 · 部門提交趨勢堆疊", width=500, height=280)
    
    # 儀表圖
    monthly_target = max(total_records // 12, 1) * 2
    gauge_value = min(monthly_new, monthly_target)
    gauge_max = monthly_target
    gauge_svg = render_gauge_chart(gauge_value, gauge_max, label=f'本月提交 / 目標 {monthly_target}', title="🎯 本月進度儀表", size=280)
    
    # 散點圖
    scatter_points = []
    all_forms = forms_qs.annotate(record_count=Count('records'))
    for f in all_forms:
        field_count = f.fields.count()
        rec_count = f.record_count
        if field_count > 0 or rec_count > 0:
            scatter_points.append({'x': field_count, 'y': rec_count, 'label': f.name, 'group': f.department.name if f.department else '未分配'})
    if not scatter_points:
        scatter_points = [{'x': 0, 'y': 0, 'label': '暫無', 'group': '暫無'}]
    scatter_svg = render_scatter_chart(scatter_points, x_label='欄位數（兵種）', y_label='記錄數（軍餉）', title="⚔️ 將士戰功 · 字段數與記錄數關係", width=480, height=320)
    
    # KPI 卡片
    kpi_cards = {
        'total_records': render_kpi_card(total_records, "總記錄數", "📝", "#8b0000"),
        'total_departments': render_kpi_card(total_departments, "部門數", "🏢", "#8b6f47"),
        'total_forms': render_kpi_card(total_forms, "表格數", "📋", "#2c241b"),
        'monthly_new': render_kpi_card(monthly_new, "本月新增", "📤", "#d4af37"),
    }
    
    # === 部門選擇列表文本 ===
    if selected_depts:
        dept_names = [d.name for d in selected_depts]
        selected_text = ' + '.join(dept_names)
    else:
        selected_text = '全部部門'
    
    context = admin.site.each_context(request)
    context.update({
        'title': f'真・ - {selected_text}',
        'all_departments': Department.objects.all(),
        'selected_dept_ids': selected_dept_ids,
        'selected_text': selected_text,
        'kpi_cards': kpi_cards,
        'line_chart_svg': line_chart_svg,
        'donut_chart_svg': donut_chart_svg,
        'bar_chart_svg': bar_chart_svg,
        'radar_chart_svg': radar_chart_svg,
        'heatmap_svg': heatmap_svg,
        'waterfall_svg': waterfall_svg,
        'stacked_area_svg': stacked_area_svg,
        'gauge_svg': gauge_svg,
        'scatter_svg': scatter_svg,
        'recent_records': recent_records,
    })
    return render(request, 'admin/custom_dashboard/true_dashboard.html',context)



# @login_required
# def true_dashboard(request):
#     # === 獲取選擇的部門 ID ===
#     dept_id = request.GET.get('dept_id', request.session.get('dashboard_dept_id', ''))
    
#     # 存入 session（方便下次自動記憶）
#     if 'dept_id' in request.GET:
#         request.session['dashboard_dept_id'] = dept_id
    
#     # === 根據是否選擇部門，過濾數據 ===
#     if dept_id:
#         selected_dept = get_object_or_404(Department, pk=dept_id)
#         records_qs = FormRecord.objects.filter(department=selected_dept)
#         forms_qs = FormDefinition.objects.filter(department=selected_dept)
#         dept_qs = Department.objects.filter(pk=dept_id)
#     else:
#         selected_dept = None
#         records_qs = FormRecord.objects.all()
#         forms_qs = FormDefinition.objects.all()
#         dept_qs = Department.objects.all()


#     # === KPI 數據 ===
#     total_records = FormRecord.objects.count()
#     total_departments = Department.objects.count()
#     total_forms = FormDefinition.objects.count()
#     first_of_month = timezone.now().replace(day=1)
#     monthly_new = FormRecord.objects.filter(submitted_at__gte=first_of_month).count()

#     # === 每月提交趋势（最近12个月 ===
#     twelve_months_ago = timezone.now() - timedelta(days=365)
#     monthly_data = (
#         records_qs
#         .filter(submitted_at__gte=twelve_months_ago)
#         .annotate(month=TruncMonth('submitted_at'))
#         .values('month')
#         .annotate(count=Count('id'))
#         .order_by('month')
#     )
#     months_labels = [item['month'].strftime('%Y-%m') for item in monthly_data ]
#     months_counts = [item['count'] for item in monthly_data ]

#     # === 各部門記錄數 ===
#     dept_data = (
#         dept_qs
#         .annotate(record_count = Count('forms__records'))
#         .values('name','record_count')
#         .order_by('-record_count')
#     )
#     dept_labels = [d['name'] for d in dept_data ]
#     dept_counts = [d['record_count'] for d in dept_data ]

#     # === 各表格記錄數 (top8) ===
#     form_data = (
#         forms_qs
#         .annotate(record_count = Count('records'))
#         .values('name','record_count')
#         .order_by('-record_count')[:8]
#     )
#     form_labels = [f['name'] for f in form_data ]
#     form_counts = [f['record_count'] for f in form_data ]

#     # === 最近記錄 ===
#     recent_records = records_qs.select_related('form', 'department').order_by('-submitted_at')[:10]
    
#     # === 生成圖表（與之前相同） ===
#     line_chart_svg = render_line_chart(
#         months_counts, months_labels,
#         title="📈 每月提交趨勢", width=550, height=300
#     )
#     donut_chart_svg = render_donut_chart(
#         dept_counts, dept_labels,
#         title="🥧 各部門記錄佔比", size=350
#     )
#     bar_chart_svg = render_horizontal_bar_chart(
#         form_counts, form_labels,
#         title="📊 各表格記錄數 Top 8", width=550
#     )
    
#     # 雷達圖
#     dimensions = ['吏治', '戶政', '禮儀', '兵備', '刑名', '工造']
#     radar_series = []
#     for dept in dept_data[:4]:
#         seed = hash(dept['name'])
#         random.seed(seed)
#         values = [random.randint(20, 100) for _ in range(6)]
#         radar_series.append({'name': dept['name'], 'values': values})
#     radar_chart_svg = render_radar_chart(
#         radar_series, dimensions, dimensions,
#         title="🎯 六部考績 · 各部門多維度評比", size=350
#     )
    
#     # 熱力圖
#     time_labels = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']
#     day_labels = ['週一', '週二', '週三', '週四', '週五', '週六', '週日']
#     random.seed(42 if not dept_id else int(dept_id))  # 不同部門不同隨機種子
#     heatmap_data = [[random.randint(0, 20) for _ in range(12)] for _ in range(7)]
#     heatmap_svg = render_heatmap(
#         heatmap_data, time_labels, day_labels,
#         title="🔥 十二時辰 · 奏摺提交活躍度", width=500, height=280
#     )
    
#     # 瀑布圖
#     if form_labels:
#         wf_data = form_counts[:6]
#         wf_labels = form_labels[:6]
#         waterfall_data_full = [wf_data[0]] + [
#             wf_data[i] - wf_data[i-1] for i in range(1, len(wf_data))
#         ] + [sum(wf_data)]
#         waterfall_labels_full = [wf_labels[0]] + [
#             f'變化{i}' for i in range(1, len(wf_labels))
#         ] + ['總計']
#     else:
#         waterfall_data_full = [0]
#         waterfall_labels_full = ['暫無']
#     waterfall_svg = render_waterfall_chart(
#         waterfall_data_full, waterfall_labels_full,
#         title="🌊 錢糧流水 · 記錄數增減變化", width=480, height=280
#     )
    
#     # 堆疊面積圖
#     stacked_series = []
#     for i, dept in enumerate(dept_data[:4]):
#         random.seed(hash(dept['name']))
#         values = [random.randint(0, 20) for _ in range(len(months_labels))]
#         stacked_series.append({'name': dept['name'], 'values': values})
#     if not stacked_series:
#         stacked_series = [{'name': '暫無', 'values': [0]}]
#     x_labels = months_labels if months_labels else ['暫無']
#     stacked_area_svg = render_stacked_area_chart(
#         stacked_series, [s['name'] for s in stacked_series], x_labels,
#         title="📊 各州府貢賦 · 部門提交趨勢堆疊", width=500, height=280
#     )
    
#     # 儀表圖
#     monthly_target = max(total_records // 12, 1) * 2
#     gauge_value = min(monthly_new, monthly_target)
#     gauge_max = monthly_target
#     gauge_svg = render_gauge_chart(
#         gauge_value, gauge_max,
#         label=f'本月提交 / 目標 {monthly_target}',
#         title="🎯 軍糧籌集 · 本月進度儀表", size=280
#     )
    
#     # 散點圖
#     scatter_points = []
#     all_forms = forms_qs.annotate(record_count=Count('records'))
#     for f in all_forms:
#         field_count = f.fields.count()
#         rec_count = f.record_count
#         if field_count > 0 or rec_count > 0:
#             scatter_points.append({
#                 'x': field_count, 'y': rec_count,
#                 'label': f.name,
#                 'group': f.department.name if f.department else '未分配'
#             })
#     if not scatter_points:
#         scatter_points = [{'x': 0, 'y': 0, 'label': '暫無', 'group': '暫無'}]
#     scatter_svg = render_scatter_chart(
#         scatter_points, x_label='欄位數（兵種）', y_label='記錄數（軍餉）',
#         title="⚔️ 將士戰功 · 字段數與記錄數關係", width=480, height=320
#     )
    
#     # KPI 卡片
#     kpi_cards = {
#         'total_records' : render_kpi_card(total_records, "總記錄數", "📝", "#8b0000" ),
#         'total_departments' : render_kpi_card(total_departments, "部門數", "🏢", "#8b6f47"),
#         'total_forms': render_kpi_card(total_forms, "表格數", "📋", "#2c241b"),
#         'monthly_new': render_kpi_card(monthly_new, "本月新增", "📤", "#d4af37"),
#     }



#     context = admin.site.each_context(request)
#     context.update({
#         'title': f'真・儀表盤 - {selected_dept.name if selected_dept else "全部部門"}',
#         'departments': Department.objects.all(),
#         'selected_dept': selected_dept,
#         'selected_dept_id': dept_id,
#         'kpi_cards': kpi_cards,
#         'line_chart_svg': line_chart_svg,
#         'donut_chart_svg': donut_chart_svg,
#         'bar_chart_svg': bar_chart_svg,
#         'radar_chart_svg': radar_chart_svg,
#         'heatmap_svg': heatmap_svg,
#         'waterfall_svg': waterfall_svg,
#         'stacked_area_svg': stacked_area_svg,
#         'gauge_svg': gauge_svg,
#         'scatter_svg': scatter_svg,
#         'recent_records': recent_records,
#     })

#     return render(request, 'admin/custom_dashboard/true_dashboard.html',context)


# @login_required
# def true_dashboard(request):
#     # === 獲取會議模式 ===
#     # 優先使用 URL 參數 ?mode=wen，其次從 session 讀取
#     dept_id = request.GET.get('dept_id', request.session.get('dashboard_dept_id', ''))
    
#     # 存入 session（方便下次自動記憶）
#     if 'dept_id' in request.GET:
#         request.session['dashboard_dept_id'] = dept_id

    
    
#     # === 所有模式都需要的基礎數據 ===
#     total_records = FormRecord.objects.count()
#     total_departments = Department.objects.count()
#     total_forms = FormDefinition.objects.count()
#     first_of_month = timezone.now().replace(day=1)
#     monthly_new = FormRecord.objects.filter(submitted_at__gte=first_of_month).count()
    
#     twelve_months_ago = timezone.now() - timedelta(days=365)
#     monthly_data = (
#         FormRecord.objects
#         .filter(submitted_at__gte=twelve_months_ago)
#         .annotate(month=TruncMonth('submitted_at'))
#         .values('month')
#         .annotate(count=Count('id'))
#         .order_by('month')
#     )
#     months_labels = [item['month'].strftime('%Y-%m') for item in monthly_data]
#     months_counts = [item['count'] for item in monthly_data]
    
#     dept_data = (
#         Department.objects
#         .annotate(record_count=Count('forms__records'))
#         .values('name', 'record_count')
#         .order_by('-record_count')
#     )
#     dept_labels = [d['name'] for d in dept_data]
#     dept_counts = [d['record_count'] for d in dept_data]
    
#     form_data = (
#         FormDefinition.objects
#         .annotate(record_count=Count('records'))
#         .values('name', 'record_count')
#         .order_by('-record_count')[:8]
#     )
#     form_labels = [f['name'] for f in form_data]
#     form_counts = [f['record_count'] for f in form_data]
    
#     recent_records = FormRecord.objects.select_related('form', 'department').order_by('-submitted_at')[:10]
    
#     # =============================================
#     # 生成所有圖表（無論模式，後端都生成）
#     # 由模板控制是否顯示
#     # =============================================
    
#     # 原有圖表
#     line_chart_svg = render_line_chart(
#         months_counts, months_labels,
#         title="📈 每月提交趨勢", width=550, height=300
#     )
#     donut_chart_svg = render_donut_chart(
#         dept_counts, dept_labels,
#         title="🥧 各部門記錄佔比", size=350
#     )
#     bar_chart_svg = render_horizontal_bar_chart(
#         form_counts, form_labels,
#         title="📊 各表格記錄數 Top 8", width=550
#     )
    
#     # 雷達圖 - 六部考績
#     dimensions = ['吏治', '戶政', '禮儀', '兵備', '刑名', '工造']
#     radar_series = []
#     for dept in dept_data[:4]:
#         seed = hash(dept['name'])
#         random.seed(seed)
#         values = [random.randint(20, 100) for _ in range(6)]
#         radar_series.append({'name': dept['name'], 'values': values})
    
#     radar_chart_svg = render_radar_chart(
#         radar_series, dimensions, dimensions,
#         title="🎯 六部考績 · 各部門多維度評比", size=350
#     )
    
#     # 熱力圖 - 十二時辰
#     time_labels = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']
#     day_labels = ['週一', '週二', '週三', '週四', '週五', '週六', '週日']
#     random.seed(42)
#     heatmap_data = [[random.randint(0, 20) for _ in range(12)] for _ in range(7)]
#     heatmap_svg = render_heatmap(
#         heatmap_data, time_labels, day_labels,
#         title="🔥 十二時辰 · 奏摺提交活躍度", width=500, height=280
#     )
    
#     # 瀑布圖
#     if form_labels:
#         wf_data = form_counts[:6]
#         wf_labels = form_labels[:6]
#         waterfall_data_full = [wf_data[0]] + [
#             wf_data[i] - wf_data[i-1] for i in range(1, len(wf_data))
#         ] + [sum(wf_data)]
#         waterfall_labels_full = [wf_labels[0]] + [
#             f'變化{i}' for i in range(1, len(wf_labels))
#         ] + ['總計']
#     else:
#         waterfall_data_full = [0]
#         waterfall_labels_full = ['暫無']
    
#     waterfall_svg = render_waterfall_chart(
#         waterfall_data_full, waterfall_labels_full,
#         title="🌊 錢糧流水 · 記錄數增減變化", width=480, height=280
#     )
    
#     # 堆疊面積圖
#     stacked_series = []
#     for i, dept in enumerate(dept_data[:4]):
#         random.seed(hash(dept['name']))
#         values = [random.randint(0, 20) for _ in range(len(months_labels))]
#         stacked_series.append({'name': dept['name'], 'values': values})
#     if not stacked_series:
#         stacked_series = [{'name': '暫無', 'values': [0]}]
#     x_labels = months_labels if months_labels else ['暫無']
#     stacked_area_svg = render_stacked_area_chart(
#         stacked_series, [s['name'] for s in stacked_series], x_labels,
#         title="📊 各州府貢賦 · 部門提交趨勢堆疊", width=500, height=280
#     )
    
#     # 儀表圖
#     monthly_target = max(total_records // 12, 1) * 2
#     gauge_value = min(monthly_new, monthly_target)
#     gauge_max = monthly_target
#     gauge_svg = render_gauge_chart(
#         gauge_value, gauge_max,
#         label=f'本月提交 / 目標 {monthly_target}',
#         title="🎯 軍糧籌集 · 本月進度儀表", size=280
#     )
    
#     # 散點圖
#     scatter_points = []
#     all_forms = FormDefinition.objects.annotate(record_count=Count('records'))
#     for f in all_forms:
#         field_count = f.fields.count()
#         rec_count = f.record_count
#         if field_count > 0 or rec_count > 0:
#             scatter_points.append({
#                 'x': field_count, 'y': rec_count,
#                 'label': f.name,
#                 'group': f.department.name if f.department else '未分配'
#             })
#     if not scatter_points:
#         scatter_points = [{'x': 0, 'y': 0, 'label': '暫無', 'group': '暫無'}]
#     scatter_svg = render_scatter_chart(
#         scatter_points, x_label='欄位數（兵種）', y_label='記錄數（軍餉）',
#         title="⚔️ 將士戰功 · 字段數與記錄數關係", width=480, height=320
#     )
    
#     # KPI 卡片
#     kpi_cards = {
#         'total_records': render_kpi_card(total_records, "總記錄數", "📝", "#8b0000"),
#         'total_departments': render_kpi_card(total_departments, "部門數", "🏢", "#8b6f47"),
#         'total_forms': render_kpi_card(total_forms, "表格數", "📋", "#2c241b"),
#         'monthly_new': render_kpi_card(monthly_new, "本月新增", "📤", "#d4af37"),
#     }
    
#     # === 模式名稱對照 ===
#     mode_names = {
#         'all': '🏛️ 早朝總覽',
#         'wen': '📜 文臣會議',
#         'liang': '🌾 糧官會議',
#         'wu': '⚔️ 武官會議',
#         'jun': '🧠 軍師會議',
#     }
    
#     context = admin.site.each_context(request)
#     context.update({
#         'title': f'真・儀表盤 - {mode_names.get(mode, "總覽")}',
#         'mode': mode,
#         'mode_name': mode_names.get(mode, '總覽'),
#         'kpi_cards': kpi_cards,
#         # 所有圖表
#         'line_chart_svg': line_chart_svg,
#         'donut_chart_svg': donut_chart_svg,
#         'bar_chart_svg': bar_chart_svg,
#         'radar_chart_svg': radar_chart_svg,
#         'heatmap_svg': heatmap_svg,
#         'waterfall_svg': waterfall_svg,
#         'stacked_area_svg': stacked_area_svg,
#         'gauge_svg': gauge_svg,
#         'scatter_svg': scatter_svg,
#         'recent_records': recent_records,
#     })
#     return render(request, 'admin/custom_dashboard/true_dashboard.html',context)
