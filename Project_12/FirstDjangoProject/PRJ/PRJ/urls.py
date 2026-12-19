"""
URL configuration for PRJ project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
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
from django.urls import path

import WAPI.views
urlpatterns = [
    path('admin/', admin.site.urls),
    path('GetPointByID/<int:id>/',WAPI.views.GetPointByID,name='GetPointByID'),
    path('GetDistance/<int:x>/<int:y>/<int:id>',WAPI.views.GetDistance,name='GetDistance'),
    path('GetPerimeter/<str:x1>/<str:y1>/<str:x2>/<str:y2>/<str:x3>/<str:y3>/',WAPI.views.GetPerimeter,name='GetPerimeter')
]


