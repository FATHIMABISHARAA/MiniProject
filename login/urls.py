from django.shortcuts import redirect
from django.urls import path,include
from login import views
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LogoutView

  # Redirect to homepage (or any other page)
# class CustomLogoutView(LogoutView):
#     def get(self, request, *args, **kwargs):
#         return self.post(request, *args, **kwargs)
app_name = 'login'

urlpatterns = [
    path('', views.user_login, name='user_login'),
    path('logout',views.logout,name='logout'),
    #path('logout/', auth_views.LogoutView.as_view(), name='logout'),

]