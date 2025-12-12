from django.urls import path
from . import views

urlpatterns = [
    path('', views.order_list, name='order_list'),
    path('create/', views.order_create, name='order_create'),
    path('<int:pk>/', views.order_detail, name='order_detail'),
    path('<int:pk>/cancel/', views.order_cancel, name='order_cancel'),
    path('pending-approval/', views.order_pending_approval, name='order_pending_approval'),
    path('<int:pk>/approve/', views.order_approve, name='order_approve'),
]
