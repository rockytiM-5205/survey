

from django.urls import path
from . import views

# app_name = research

urlpatterns = [
    path("", views.home, name="home"),
    path("customer/", views.customer_survey, name="customer_survey"),
    
]
