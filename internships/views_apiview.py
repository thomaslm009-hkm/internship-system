from django.contrib.auth import get_user_model
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


def _resolve_student(user):
    if user and user.is_authenticated:
        return user
    User = get_user_model()
    return User.objects.filter(username='student1').first() or User.objects.first()


class InternshipRequestListAPIView(APIView):
    def get(self, request):
        requests = InternshipRequest.objects.all()
        serializer = InternshipRequestSerializer(requests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = InternshipRequestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=_resolve_student(request.user))
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
