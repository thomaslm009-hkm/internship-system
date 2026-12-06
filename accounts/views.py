from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib import messages
from django.core.exceptions import PermissionDenied

from .forms import CustomUserCreationForm, InternshipRequestForm
from .models import CustomUser, InternshipRequest


def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def register_view(request):
    """Challenge B: User registration view using CustomUserCreationForm."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            new_user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            new_user.groups.add(student_group)
            messages.success(
                request,
                f"Account created for {new_user.username}! You can now log in.",
            )
            return redirect('login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomUserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


@login_required
def profile_view(request):
    """Challenge A: Authenticated profile page displaying user details and role."""
    user_groups = list(request.user.groups.values_list('name', flat=True))
    if request.user.is_superuser and 'Admin' not in user_groups:
        assigned_role = 'Admin (Superuser)'
    elif user_groups:
        assigned_role = ', '.join(user_groups)
    else:
        assigned_role = 'Unassigned'

    return render(
        request,
        'accounts/profile.html',
        {
            'user': request.user,
            'user_groups': user_groups,
            'assigned_role': assigned_role,
        },
    )


@login_required
def dashboard(request):
    """Challenge C: Dynamic role-based dashboard with Student/Lecturer/Admin widgets."""
    user_groups = list(request.user.groups.values_list('name', flat=True))
    is_admin = request.user.is_superuser or 'Admin' in user_groups
    is_lecturer = 'Lecturer' in user_groups
    is_student = 'Student' in user_groups

    context = {
        'user': request.user,
        'user_groups': user_groups,
        'is_admin': is_admin,
        'is_lecturer': is_lecturer,
        'is_student': is_student,
    }

    if is_student:
        context['my_requests'] = InternshipRequest.objects.filter(student=request.user)
        context['request_form'] = InternshipRequestForm()

    if is_lecturer or is_admin:
        context['review_queue'] = InternshipRequest.objects.select_related('student').all()

    if is_admin:
        context['all_users'] = CustomUser.objects.prefetch_related('groups').all().order_by('username')

    return render(request, 'accounts/dashboard.html', context)


@login_required
def create_internship_request(request):
    """Challenge D: Allow Students (or Admins) to submit an InternshipRequest."""
    if request.method != 'POST':
        return redirect('dashboard')

    is_allowed = (
        request.user.groups.filter(name='Student').exists()
        or request.user.is_superuser
    )
    if not is_allowed:
        raise PermissionDenied

    form = InternshipRequestForm(request.POST)
    if form.is_valid():
        internship_req = form.save(commit=False)
        internship_req.student = request.user
        internship_req.save()
        messages.success(
            request,
            f"Internship request for {internship_req.company_name} submitted!",
        )
    else:
        messages.error(request, "Please fill out all internship request fields.")

    return redirect('dashboard')


@login_required
def review_internship_request(request, pk):
    """Challenge D: Allow Lecturers (or Superusers) to approve/reject requests."""
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied

    if request.method == 'POST':
        internship_req = get_object_or_404(InternshipRequest, pk=pk)
        action = request.POST.get('action')
        if action == 'approve':
            internship_req.status = 'APPROVED'
            internship_req.save()
            messages.success(
                request,
                f"Approved {internship_req.student.username}'s request at {internship_req.company_name}.",
            )
        elif action == 'reject':
            internship_req.status = 'REJECTED'
            internship_req.save()
            messages.warning(
                request,
                f"Rejected {internship_req.student.username}'s request at {internship_req.company_name}.",
            )

    next_url = request.POST.get('next') or 'dashboard'
    return redirect(next_url)


@login_required
def lecturer_dashboard(request):
    # Check if user belongs to 'Lecturer' group or is superuser
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied  # Triggers 403 Forbidden Response
    review_queue = InternshipRequest.objects.select_related('student').all()
    return render(
        request,
        'accounts/lecturer_dashboard.html',
        {
            'user': request.user,
            'review_queue': review_queue,
        },
    )
