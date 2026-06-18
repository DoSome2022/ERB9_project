# custom_dashboard/views.py

from django.shortcuts import render , get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import admin
from .models import Department , FormDefinition , FormField , FormRecord
from report.models import Report
from django.db.models import Count

# Create your views here.
@staff_member_required
def dashboard_main(request):
    departments = Department.objects.annotate(
        form_count = Count('forms'),
        record_count = Count('forms__records')
    )
    total_forms = FormDefinition.objects.count()
    total_records = FormRecord.objects.count()
    recent_records = FormRecord.objects.order_by('-submitted_at')[:10]

    context = admin.site.each_context(request)
    context.update({
        'title': '漢風大數據儀錶板',
        'departments': departments,
        'total_forms': total_forms,
        'total_records': total_records,
        'recent_records': recent_records,
        'reports': Report.objects.all()[:5],  # 可选：显示最近的报告
    })
    return render(request, 'admin/custom_dashboard/dashboard_main.html', context)

@staff_member_required
def department_detail(request,dept_id):
    department = get_object_or_404(Department, pk=dept_id)
    forms = department.forms.all()

    form_stats = []
    for form in forms:
        form_stats.append({
            'form': form,
            'record_count' : form.records.count(),
        })
    
    context = admin.site.each_context(request)
    context.update({
        'title': f'部門详情 - {department.name}',
        'department': department,
        'form_stats': form_stats,
    })
    return render(request, 'admin/custom_dashboard/department_detail.html', context)


@staff_member_required
def table_data_detail(request, form_id):
    form = get_object_or_404(FormDefinition, pk=form_id)
    fields = form.fields.all().order_by('order')
    records = form.records.all()
    # 预处理数据
    processed_records = []
    for rec in records:
        row = {'id': rec.pk, 'data': {}}
        for field in fields:
            row['data'][field.label] = rec.data.get(field.label, '')
        processed_records.append(row)
    context = admin.site.each_context(request)
    context.update({
        'title': f'表格数据 - {form.name}',
        'form': form,
        'fields': fields,
        'records': processed_records,
    })
    return render(request, 'admin/custom_dashboard/table_data_detail.html', context)