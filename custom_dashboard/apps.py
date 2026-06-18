from django.apps import AppConfig


class CustomDashboardConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'custom_dashboard'
    verbose_name='自定義儀俵盤'