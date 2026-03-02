from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

def home(request):
    return JsonResponse({
        'message': 'Plagiarism Detector API',
        'endpoints': {
            'analyze': '/api/analyze/',
            'models': '/api/models/',
            'admin': '/admin/'
        }
    })

urlpatterns = [
    path('', home, name='home'),
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
]