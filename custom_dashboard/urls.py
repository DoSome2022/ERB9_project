from django.urls import path
from . import views

app_name = 'custom_dashboard'

urlpatterns = [
    path('dashboard/', views.dashboard_main, name='dashboard_main'),
    path('department/<int:dept_id>/', views.department_detail, name='department_detail'),
    path('form/<int:form_id>/', views.table_data_detail, name='table_data_detail'),
]
