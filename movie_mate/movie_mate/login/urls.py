from django.urls import path,include
from login import views
from django.contrib.auth import views as auth_views



app_name = 'login'

urlpatterns = [
    path('', views.user_login, name='user_login'),
    path('logout/',views.user_logout,name='logout'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

]