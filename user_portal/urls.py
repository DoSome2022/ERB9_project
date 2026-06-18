from django.urls import path
from . import views

app_name = 'user_portal'

urlpatterns = [
    # Admin
    path('admin/tables/' , views.admin_table_store , name='admin_table_store'),
    path('admin/tables/<int:table_id>/',views.admin_table_detail, name='admin_table_detail'),
    path('admin/tables/<int:table_id>/records/',views.admin_table_records, name='admin_table_records'),
    path('admin/records/<int:record_id>/', views.admin_record_detail, name='admin_record_detail'),
    path('admin/true-dashboard/', views.true_dashboard, name='true_dashboard'),

    #User
    path('', views.department_list, name='department_list'),
    path('portal/departments/<int:dept_id>/', views.department_forms , name='department_forms' ),
    path('portal/departments/<int:dept_id>/forms/<int:form_id>/', views.fill_form, name='fill_form'),

    path('reports/', views.minister_reports, name='minister_reports'),
    path('reports/<int:report_id>/', views.minister_report_detail,name='minister_report_detail'),
    path('reports/create/', views.minister_report_create, name='minister_report_create'),
    path('reports/content/<int:month_id>/', views.minister_report_content, name='minister_report_content'),


]