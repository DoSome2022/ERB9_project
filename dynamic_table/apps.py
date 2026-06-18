from django.apps import AppConfig


class DynamicTableConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dynamic_table'
    verbose_name = '自定義表格系統'