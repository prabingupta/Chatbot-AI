from django.urls import path
from . import views

urlpatterns = [
    path('sessions/', views.ChatSessionListCreateView.as_view(), name='session_list_create'),
    path('sessions/<int:pk>/', views.ChatSessionDetailView.as_view(), name='session_detail'),
    path('sessions/<int:session_id>/messages/', views.session_messages, name='session_messages'),
    path('send/', views.send_message, name='send_message'),
]
