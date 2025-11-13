from django.shortcuts import render
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from rest_framework import generics, permissions, status
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from .serializers import UserRegistrationSerializer, CustomTokenObtainPairSerializer, UserSerializer
from .models import CustomUser
from django.contrib.auth import get_user_model
import logging

# Configure logging
logger = logging.getLogger(__name__)

# Rate limiting decorator for authentication endpoints
# 5 registration attempts per hour per IP
@method_decorator(ratelimit(key='ip', rate='5/h', method='POST', block=True), name='dispatch')
class UserRegistrationView(generics.CreateAPIView):
    """
    User registration endpoint with rate limiting.
    Rate limit: 5 attempts per hour per IP address.
    """
    queryset = CustomUser.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        try:
            logger.info(f"Registration attempt from IP: {request.META.get('REMOTE_ADDR')}")
            return super().create(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"Registration error: {str(e)}")
            return Response(
                {"detail": "Registration failed. Please try again."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

# Rate limiting decorator for login endpoint
# 10 login attempts per hour per IP
@method_decorator(ratelimit(key='ip', rate='10/h', method='POST', block=True), name='dispatch')
class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Custom login endpoint with rate limiting.
    Rate limit: 10 attempts per hour per IP address.
    """
    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        try:
            logger.info(f"Login attempt from IP: {request.META.get('REMOTE_ADDR')}")
            response = super().post(request, *args, **kwargs)
            logger.info(f"Successful login for user: {request.data.get('username', 'Unknown')}")
            return response
        except Exception as e:
            logger.warning(f"Failed login attempt: {str(e)}")
            return Response(
                {"detail": "Invalid credentials."},
                status=status.HTTP_401_UNAUTHORIZED
            )

CustomUser = get_user_model()

class UserDetailsView(APIView):
    """
    Get authenticated user details.
    Requires valid JWT token.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            user = request.user
            serializer = UserSerializer(user)
            logger.info(f"User details retrieved for: {user.username}")
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error retrieving user details: {str(e)}")
            return Response(
                {"detail": "Error retrieving user details."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

def gather(request):
    """Helper function for data gathering."""
    print(request.question)
    return "Hello World"