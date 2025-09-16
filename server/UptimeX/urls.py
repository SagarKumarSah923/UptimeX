from django.contrib import admin
from django.urls import path, include
from auth_service.views import SignupView, VerifyEmailView, LoginView, ForgotPasswordView, ResetPasswordView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/signup/', SignupView.as_view(), name='signup'),
    path('api/verify-email/', VerifyEmailView.as_view(), name='verify-email'),
    path('api/login/', LoginView.as_view(), name='login'),
    path('api/forgot-password/', ForgotPasswordView.as_view(), name='forgot-password'),
    path('api/reset-password/', ResetPasswordView.as_view(), name='reset-password'),
    path('api/', include('auth_service.urls')),
    path('api/monitoring/', include('monetering_service.urls')),
]
