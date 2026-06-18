# report/urls.py
from django.urls import path
from . import views

app_name = 'report'

urlpatterns = [
    path('report/',views.report_page_List, name='list'),
    path('report/<int:r_id>/', views.report_page_R_List, name='r_list'),
    path('report/<int:r_id>/<int:c_id>/', views.report_page_R_C_List, name='rc_list'),
    path('report/<int:r_id>/<int:c_id>/<int:t_id>' , views.report_page_R_C_T_List, name='rct_list'),
    path('report/<int:r_id>/<int:c_id>/<int:t_id>/<int:m_id>' , views.report_page_r_c_t_m_list, name='rctm_list'),
]
