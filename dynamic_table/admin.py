from django.contrib import admin
from .models import TableDefinition,FieldDefinition,Record
# Register your models here.

@admin.register(TableDefinition)
class TableDefinitlonAdmin(admin.ModelAdmin):
    list_display=('name','created_at')
    search_fields=('name',)

@admin.register(FieldDefinition)
class FieldDefinitionAdmin(admin.ModelAdmin):
    list_display = ('table', 'name', 'label', 'field_type', 'required', 'order')
    list_filter = ('table', 'field_type')
    search_fields = ('label',)

@admin.register(Record)
class RecordAdmin(admin.ModelAdmin):
    list_display=('table', 'created_by', 'created_at')
    list_filter = ('table',)
    search_fields = ('data',)