from django.contrib.auth.views import LogoutView
from django.urls import path

from users.apps import UsersConfig
from users.views import login_view

app_name = UsersConfig.name


urlpatterns = [
    path('', login_view, name='login'),
    path("logout/", LogoutView.as_view(next_page='users:login'), name="logout"),
]
