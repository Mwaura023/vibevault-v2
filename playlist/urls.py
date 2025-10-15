# playlist/urls.py
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Core
    path('', views.home, name='home'),
    path('category/<slug:slug>/', views.category_detail, name='category_detail'),
    path('admin/reset-password//', views.reset_admin_password, name='reset_password'),
    path('health/', views.health_check, name='health_check'),

    # Events
    path('events/', views.event_finder, name='event_finder'),
    path('events/add/', views.add_event, name='add_event'),

    # Playlists
    path("playlists/", views.playlist_hub, name="playlist_hub"),          # 🔹 all public playlists
    path("my-playlists/", views.my_playlists, name="my_playlists"),       # 🔹 logged-in user's playlists
    path("add-playlist/", views.add_playlist, name="add_playlist"),
    path("playlist-success/", views.playlist_success, name="playlist_success"),
    path("playlist/<int:pk>/edit/", views.edit_playlist, name="edit_playlist"),
    path("playlist/<int:pk>/delete/", views.delete_playlist, name="delete_playlist"),

    # Auth
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='playlist/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
]
