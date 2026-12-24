from django.urls import path
from . import views

app_name = "members"
urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path("contact/", views.contact_view, name="contact_us"),
    
]