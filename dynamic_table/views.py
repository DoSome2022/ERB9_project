from django.shortcuts import render ,get_object_or_404
from .models import TableDefinition , FieldDefinition , Record
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import admin

# Create your views here.


@staff_member_required
def table_view(request, table_id):
    table = get_object_or_404(TableDefinition , pk=table_id)
    fields = table.fields.all()
    raw_records = table.records.all()

    # 预处理记录，方便模板直接使用
    records=[]
    for rec in raw_records:
        row = {'id': rec.pk , 'data': {}}
        for field in fields:
            row['data'][field.name] = rec.data.get(field.name,'')
        records.append(row)

    # 获取 admin 通用上下文（面包屑、主题等）
    context = admin.site.each_context(request)    
    context.update ({
        'title': f'表格數據 - {table.name}',
        'table': table,
        'fields': fields,
        'records': records,
    })

    return render(request, "dynamic_table/table_view.html" ,context)