from django.contrib.auth import get_user_model
from rest_framework import generics

from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


def _resolve_student(user):
    if user and user.is_authenticated:
        return user
    User = get_user_model()
    return User.objects.filter(username='student1').first() or User.objects.first()


# GET list of requests & POST new request
class InternshipRequestListCreateView(generics.ListCreateAPIView):
    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer

    def perform_create(self, serializer):
        serializer.save(student=_resolve_student(self.request.user))


# GET detail, PUT full update, PATCH partial update, DELETE item
class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer
