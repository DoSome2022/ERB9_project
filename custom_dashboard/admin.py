from django.contrib import admin
from django.urls import path
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import admin as admin_site
from .models import Department , FormDefinition, FormField , FormRecord
from .views import dashboard_main , department_detail, table_data_detail

# Register your models here.

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'form_count', 'created_at')
    search_fields = ('name', 'code')

    def form_count(self, obj):
        return obj.forms.count()
    form_count.short_description = '表格數'

@admin.register(FormDefinition)
class FormDefinitionAdmin(admin.ModelAdmin):
    list_display = ('name', 'department', 'slug', 'created_at')
    list_filter = ('department',)
    search_fields=('name',)

@admin.register(FormField)
class FormFieldAdmin(admin.ModelAdmin):
    list_display = ('form', 'label', 'field_type', 'required', 'order')
    list_filter = ('form__department','field_type')
    search_fields=('label',)

@admin.register(FormRecord)
class FormRecordAdmin(admin.ModelAdmin):
    list_display = ('form', 'department', 'created_by', 'submitted_at', 'status')
    list_filter = ('department', 'status', 'submitted_at')
    search_fields = ('data',)