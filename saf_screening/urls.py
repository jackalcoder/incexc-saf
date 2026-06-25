from django.urls import path
from . import views

urlpatterns = [
    path('', views.triagem_list, name='triagem_list'),
    path('triagem/<int:pk>/', views.triagem_detail, name='triagem_detail'),
    path('vies/', views.vies_list, name='vies_list'),
    path('vies/<int:pk>/', views.vies_detail, name='vies_detail'),
]
