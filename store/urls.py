from django.urls import path
from . import views

urlpatterns = [
    path('', views.ProductListView.as_view(), name='product_list'),
    path('bill/', views.BillCreateView.as_view(), name='bill_create'),
]

