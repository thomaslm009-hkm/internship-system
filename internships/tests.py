from datetime import date
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import StudentProfile, InternshipRequest


class InternshipCRUDAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            username='student_test',
            email='student_test@university.edu',
            first_name='Thomas',
            last_name='Student',
            password='Password123!',
            student_id='65019999',
            faculty='Digital Technology & Innovation',
        )
        self.profile = StudentProfile.objects.create(
            user=self.user,
            student_id='65019999',
            gpa=Decimal('3.75'),
            major='Digital Technology & Innovation',
        )
        self.internship = InternshipRequest.objects.create(
            student=self.profile,
            company_name='Agoda Thailand',
            position='Backend Developer Intern',
            start_date=date(2027, 1, 10),
            end_date=date(2027, 5, 10),
        )

    def test_api_root_lists_router_endpoints(self):
        response = self.client.get('/api/v1/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('students', response.data)
        self.assertIn('requests', response.data)

    def test_student_profile_gpa_validation(self):
        url = reverse('student-detail', kwargs={'pk': self.profile.pk})
        bad_res = self.client.patch(url, {'gpa': '1.85'}, format='json')
        self.assertEqual(bad_res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('gpa', bad_res.data)

        good_res = self.client.patch(url, {'gpa': '3.80'}, format='json')
        self.assertEqual(good_res.status_code, status.HTTP_200_OK)
        self.assertEqual(good_res.data['gpa'], '3.80')

    def test_list_requests_nested_detail_without_n_plus_one(self):
        url = reverse('internship-request-list')
        with self.assertNumQueries(1):
            response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        item = response.data[0]
        self.assertEqual(item['student'], self.profile.pk)
        self.assertEqual(item['student_detail']['student_id'], '65019999')
        self.assertEqual(item['student_detail']['full_name'], 'Thomas Student')
        self.assertEqual(item['student_detail']['email'], 'student_test@university.edu')

    def test_create_internship_request_success_201(self):
        url = reverse('internship-request-list')
        payload = {
            'student': self.profile.pk,
            'company_name': 'LINE MAN Wongnai',
            'position': 'Software Engineer Intern',
            'start_date': '2027-06-01',
            'end_date': '2027-09-01',
            'status': 'APPROVED',  # read_only should ignore this
        }
        response = self.client.post(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'PENDING')
        self.assertEqual(response.data['student_detail']['student_id'], '65019999')

    def test_create_internship_request_invalid_dates_400(self):
        url = reverse('internship-request-list')
        payload = {
            'student': self.profile.pk,
            'company_name': 'Invalid Date Corp',
            'position': 'QA Intern',
            'start_date': '2027-06-01',
            'end_date': '2027-05-01',
        }
        response = self.client.post(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('end_date', response.data)

    def test_update_and_patch_internship_request(self):
        url = reverse('internship-request-detail', kwargs={'pk': self.internship.pk})
        put_payload = {
            'student': self.profile.pk,
            'company_name': 'Agoda Services Co., Ltd.',
            'position': 'Full Stack Intern',
            'start_date': '2027-01-15',
            'end_date': '2027-05-15',
        }
        put_res = self.client.put(url, put_payload, format='json')
        self.assertEqual(put_res.status_code, status.HTTP_200_OK)
        self.assertEqual(put_res.data['company_name'], 'Agoda Services Co., Ltd.')

        bad_patch = self.client.patch(url, {'end_date': '2027-01-10'}, format='json')
        self.assertEqual(bad_patch.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('end_date', bad_patch.data)

        good_patch = self.client.patch(url, {'position': 'Backend Intern'}, format='json')
        self.assertEqual(good_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(good_patch.data['position'], 'Backend Intern')

    def test_custom_approve_and_reject_actions(self):
        approve_url = reverse('internship-request-approve-request', kwargs={'pk': self.internship.pk})
        approve_res = self.client.post(approve_url)
        self.assertEqual(approve_res.status_code, status.HTTP_200_OK)
        self.assertEqual(approve_res.data['message'], 'Internship request successfully approved.')
        self.assertEqual(approve_res.data['data']['status'], 'APPROVED')

        reject_url = reverse('internship-request-reject-request', kwargs={'pk': self.internship.pk})
        reject_res = self.client.post(reject_url)
        self.assertEqual(reject_res.status_code, status.HTTP_200_OK)
        self.assertEqual(reject_res.data['message'], 'Internship request successfully rejected.')
        self.assertEqual(reject_res.data['data']['status'], 'REJECTED')

    def test_delete_internship_request_204(self):
        url = reverse('internship-request-detail', kwargs={'pk': self.internship.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(InternshipRequest.objects.filter(pk=self.internship.pk).exists())
