from django.urls import path
from . import views

app_name = "myadmin"

urlpatterns = [

     path("", views.admin_login, name="login"),
     path("logout/", views.admin_logout, name="logout"),

     path("dashboard", views.dashboard, name="dashboard"),
    
   

    path("dashboard/", views.dashboard, name="dashboard_page"),
    path("events/", views.events_list, name="events"),
    path("events/<int:pk>/", views.event_detail, name="event_detail"),
    path("events/<int:pk>/edit/", views.event_edit, name="event_edit"),
    path("events/<int:pk>/delete/", views.event_delete, name="event_delete"),
    path("events/<int:pk>/rounds/<int:round_pk>/update/", views.round_update, name="round_update"),
    path("events/<int:pk>/rounds/<int:round_pk>/delete/", views.round_delete, name="round_delete"),
    path("participants/", views.participants_list, name="participants"),
    path("participants/<int:pk>/delete/", views.participant_delete, name="participant_delete"),
    path(
        "participants/<int:pk>/attendance/",
        views.participant_toggle_attendance,
        name="participant_toggle_attendance",
    ),

    
    path("attendance/", views.attendance_view, name="attendance"),
    path("demo/load/", views.load_demo_data, name="load_demo_data"),
]