from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add/', views.add_project, name='add_project'),
    path('user/<str:username>/', views.profile, name='profile'),
    path('edit/<int:id>/', views.edit_project, name='edit_project'),
    path('delete/<int:id>/', views.delete_project, name='delete_project'),
    path('project/<int:id>/', views.project_detail, name='project_detail'),
    path('like/<int:id>/', views.like_project, name='like_project'),
    path('comment/<int:id>/', views.add_comment, name='add_comment'),
    path('like-ajax/<int:id>/', views.like_project_ajax, name='like_project_ajax'),
    path('delete-comment/<int:id>/', views.delete_comment, name='delete_comment'),
    path('reply/<int:id>/', views.add_reply, name='add_reply'),
    
]