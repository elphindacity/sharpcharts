"""
URL configuration for SharpCharts project.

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
# SharpCharts\urls.py

from django.contrib import admin
from django.urls import path
from django.urls import include
from django.views.generic.base import RedirectView # Add this import
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('viewapp/', include('viewapp.urls')),

    # 1. User enters email to request reset
    path('password_reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    # 2. Confirmation that the reset email was sent
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    # 3. The actual link from the email (contains a unique ID and token)
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    # 4. Final confirmation that password was changed
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),

    path('', RedirectView.as_view(url='viewapp/', permanent=True)),
]
