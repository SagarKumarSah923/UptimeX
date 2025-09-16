from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import User
from .serializers import SignupSerializer, EmailVerificationSerializer, LoginSerializer
from django.core.mail import send_mail
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings
import jwt
from .utils import send_verification_email, send_password_reset_email
from django.shortcuts import render
from django.contrib.auth.hashers import make_password
import os

class SignupView(APIView):
    def post(self, request):
        email = request.data.get('email')
        if User.objects.filter(email=email).exists():
            user = User.objects.get(email=email)
            if not user.is_verified:
                send_verification_email(user)
                return Response({'msg': 'Email already registered but not verified. A new verification email has been sent.'}, status=400)
            return Response({'msg': 'Email already in use and verified.'}, status=400)

        serializer = SignupSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            send_verification_email(user)
            return Response({'msg': 'Account created. Check your email to verify your account.'}, status=201)
        return Response(serializer.errors, status=400)

class VerifyEmailView(APIView):
    def get(self, request):
        token = request.GET.get('token')
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            user = User.objects.get(id=payload['user_id'])
            user.is_verified = True
            user.save()
            return render(request, 'verification_success.html')
        except jwt.ExpiredSignatureError:
            return Response({'error': 'Verification link expired'}, status=400)
        except jwt.exceptions.DecodeError:
            return Response({'error': 'Invalid token'}, status=400)

class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        try:
            user = User.objects.get(email=email)
            if not user.is_verified:
                send_verification_email(user)
                return Response({'msg': 'Account not verified. Verification email sent again.'}, status=403)
        except User.DoesNotExist:
            return Response({'msg': 'Invalid credentials'}, status=400)

        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=200)
        return Response(serializer.errors, status=400)

class ForgotPasswordView(APIView):
    def post(self, request):
        email = request.data.get('email')
        try:
            user = User.objects.get(email=email)
            send_password_reset_email(user)
            return Response({'msg': 'Password reset link sent to your email'}, status=200)
        except User.DoesNotExist:
            return Response({'error': 'No user found with this email'}, status=400)

class ResetPasswordView(APIView):
    def get(self, request):
        token = request.GET.get('token')
        try:
            jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            return render(request, 'password_reset_form.html', {'token': token, 'action_url': f"{os.getenv('BACKEND_URLS')}/api/reset-password/"})
        except jwt.ExpiredSignatureError:
            return Response({'error': 'Password reset link expired'}, status=400)
        except jwt.exceptions.DecodeError:
            return Response({'error': 'Invalid token'}, status=400)

    def post(self, request):
        token = request.data.get('token')
        password = request.data.get('password')
        confirm_password = request.data.get('confirm_password')
        
        if password != confirm_password:
            return Response({'error': 'Passwords do not match'}, status=400)
            
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            user = User.objects.get(id=payload['user_id'])
            user.password = make_password(password)
            user.save()
            return render(request, 'password_reset_success.html')
        except jwt.ExpiredSignatureError:
            return Response({'error': 'Password reset link expired'}, status=400)
        except jwt.exceptions.DecodeError:
            return Response({'error': 'Invalid token'}, status=400)
