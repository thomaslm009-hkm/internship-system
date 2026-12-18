from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import InternshipRequest


class StudentNestedSerializer(serializers.ModelSerializer):
    """Challenge A: Nested student representation (username, email, role)."""
    role = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ['username', 'email', 'role']

    def get_role(self, obj):
        groups = list(obj.groups.values_list('name', flat=True))
        if obj.is_superuser and 'Admin' not in groups:
            groups.append('Admin')
        return ', '.join(groups) if groups else 'User'


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = StudentNestedSerializer(read_only=True)

    class Meta:
        model = InternshipRequest
        fields = [
            'id',
            'student',
            'company_name',
            'position',
            'start_date',
            'end_date',
            'status',
            'created_at',
        ]
        read_only_fields = ['id', 'student', 'status', 'created_at']

    def validate(self, data):
        """Challenge C: Ensure start_date is strictly earlier than end_date."""
        start_date = data.get('start_date') or (self.instance.start_date if self.instance else None)
        end_date = data.get('end_date') or (self.instance.end_date if self.instance else None)

        if start_date and end_date and start_date >= end_date:
            raise serializers.ValidationError({
                'end_date': 'end_date must be strictly later than start_date (start_date < end_date).'
            })
        return data
