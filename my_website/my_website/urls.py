"""
URL configuration for my_website project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from students.views import home
from parents.views import CustomLoginView,parent_home

from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/login/', CustomLoginView.as_view(template_name='registration/login.html'), name='login'),
    path('parents/home/', parent_home, name='parent_home'),  # example
    path('students/home/', home, name='home'),
    path('students/', include('students.urls')),
    path('orders/', include('orders.urls')),  # هادا يبقى للروابط زي /orders/...
    path('finance/', include('finance.urls')),
    path('menu/', include('menu.urls')),
    path('parents/', include('parents.urls')),
    path('accounts/', include('django.contrib.auth.urls')),    
    
]