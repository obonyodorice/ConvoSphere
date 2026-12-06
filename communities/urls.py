from django.urls import path
from . import views

urlpatterns = [
    path('', views.community_list, name='community_list'),
    path('new/', views.community_create, name='community_create'),
    path('<int:pk>/', views.community_detail, name='community_detail'),
    path('<int:pk>/join/', views.community_join, name='community_join'),
    path('<int:pk>/leave/', views.community_leave, name='community_leave'),
    path('post/<int:pk>/delete/', views.community_post_delete, name='community_post_delete'),
]