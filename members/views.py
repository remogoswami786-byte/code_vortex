from django.http import HttpResponse

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import StudentProfile

# Create your views here.


# def login(request):
#     return render(request,"student/login.html")

# def remo(request):
#     return HttpResponse("Hello, Remo")
from django.shortcuts import render


def contact_view(request):
    context = {
        "brand_name": "Code Vortex",
        "location": "Shri Ram Group of Institutions (SRGI), Jabalpur",
        "email": "codevortexsrgi@gmail.com",
        "instagram_url": "https://www.instagram.com/code_vortex_club?knvt=aGF0emoycDU1MXNy",
        "instagram_handle": "@code_vortex_club",
        "contacts": [
            {
                "name": "Kamal Rai",
                "phone_display": "+91 88894 25163",
                "phone_raw": "8889425163",
            },
            {
                "name": "Shachi Jain",
                "phone_display": "+91 88392 92995",
                "phone_raw": "8839292995",
            },
        ],
    }
    return render(request, "student/contact_us.html", context)



# 1. Sign Up View
def signup_view(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        roll_number = request.POST.get('roll_number', '').strip()
        semester = request.POST.get('semester', 'Semester 1')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # Validation checks
        if password != confirm_password:
            messages.error(request, 'Passwords match nahi kar rahe hain 🤷‍♂️!')
            return redirect('members:signup')

        if User.objects.filter(username=email).exists():
            messages.error(request, 'This email is already registered!😥')
            return redirect('members:signup')

        if StudentProfile.objects.filter(roll_number=roll_number).exists():
            messages.error(request, 'This roll number is already registered!!')
            return redirect('members:signup')

        # Name ko first_name aur last_name me split karna
        name_parts = full_name.split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''

        # User create karna (password automatically hash hoga)
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # StudentProfile save karna
        StudentProfile.objects.create(
            user=user,
            roll_number=roll_number,
            semester=semester
        )

        messages.success(request, 'Account created! Now log in..')
        return redirect('members:login')

    return render(request, 'student/signup.html')


# 2. Login View (Email ya Roll Number dono se login)
def login_view(request):
    if request.method == 'POST':
        identifier = request.POST.get('identifier', '').strip()
        password = request.POST.get('password')
        remember_me = request.POST.get('remember_me')

        # Agar user ne roll number dala hai to uska email (username) dhundho
        username = identifier
        profile = StudentProfile.objects.filter(roll_number=identifier).first()
        if profile:
            username = profile.user.username

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            # Agar Remember Me check nahi hai to browser band hote hi logout
            if not remember_me:
                request.session.set_expiry(0)
            return redirect('members:dashboard')
        else:
            messages.error(request, 'Wrong Email/Roll Number or Password!')

    return render(request, 'student/login.html')

# 3. Dashboard View
@login_required(login_url='login')
def dashboard_view(request):
    profile = StudentProfile.objects.filter(user=request.user).first()
    context = {
        'semester': profile.semester if profile else 'Semester -',
        'roll_number': profile.roll_number if profile else '',
        'upcoming_events_count': 0,
        'active_contests_count': 0,
        'total_participations_count': 0,
        'certificates_count': 0,
    }
    return render(request, 'student/dashboard.html', context)


# 4. Logout View
def logout_view(request):
    logout(request)
    return redirect('members:login')