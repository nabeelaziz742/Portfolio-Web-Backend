from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect
from projects.views import root_redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', root_redirect),
    path('user/', include('users.urls')),
    path('', include('projects.urls')),
    
    path('accounts/', include('django.contrib.auth.urls')),
    path('', include('users.urls')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)