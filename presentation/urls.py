from django.urls import path
from . import views

app_name = 'presentation'

urlpatterns = [
    # 播放器


    #CRUD
    path('',views.presentation_list , name='presentation_list'),
    path('create/', views.presentation_create_view, name='presentation_create'),
    
    path('<int:pk>/edit/', views.presentation_edit_view, name='presentation_edit'),
    path('<int:pk>/delete/', views.PresentationDeleteView.as_view(), name='presentation_delete'),
    path('<int:pk>/', views.presentation_player, name='presentation_player'),
]