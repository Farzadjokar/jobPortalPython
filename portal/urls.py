from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('jobs/', include('jobs.urls')),
    path('', include('jobs.urls')),
    path('notifications/',include('notifications.urls')),
]
#http://127.0.0.1:8000/ 