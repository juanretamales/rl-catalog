from django.urls import path
from . import views

app_name = 'servicedesk'

urlpatterns = [
    path('requests/', views.request_list_view, name='request_list'),
    path('request/create/', views.request_create_view, name='request_create'),
    path('request/<int:pk>/', views.request_detail_view, name='request_detail'),
]
