from . import views
from django.urls import path

app_name = "dynamic_table"

urlpatterns = [
    path('table/<int:table_id>/',views.table_view, name='table_view'),
]