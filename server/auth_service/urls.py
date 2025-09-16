from django.urls import path
from .views import SignupView, VerifyEmailView, LoginView

urlpatterns = [
    path('signup/', SignupView.as_view()),
    path('verify-email/', VerifyEmailView.as_view()),
    path('login/', LoginView.as_view()),
]
