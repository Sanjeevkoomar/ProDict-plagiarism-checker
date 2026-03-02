from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    # Analysis endpoints
    path('analyze/', views.analyze_texts, name='analyze'),
    path('models/', views.get_models, name='models'),
    path('analyze-file/', views.analyze_file, name='analyze_file'),
    path('generate-report/', views.generate_report, name='generate_report'),
    
    # Detailed page-by-page analysis endpoints
    path('analyze-file-detailed/', views.analyze_file_detailed, name='analyze_file_detailed'),
    path('generate-detailed-report/', views.generate_detailed_report, name='generate_detailed_report'),
    
    # Authentication endpoints
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/profile/', views.ProfileView.as_view(), name='profile'),
    path('auth/change-password/', views.ChangePasswordView.as_view(), name='change_password'),
    path('auth/logout/', views.LogoutView.as_view(), name='logout'),
    
    # Web crawler endpoints
    path('web/crawl/', views.crawl_and_check, name='crawl_and_check'),
    path('web/compare-urls/', views.compare_urls, name='compare_urls'),
    
    # AI detection service endpoints
    path('ai/detect/', views.detect_ai_advanced, name='detect_ai_advanced'),
    path('ai/services/', views.get_ai_services, name='get_ai_services'),
]