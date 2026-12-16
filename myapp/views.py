
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.db import transaction
from django.utils import timezone

from .models import *

# ==========================================
# 1. HOME
# ==========================================

def home(request):
    return render(request, 'home.html')


# ==========================================
# 2. LOGIN
# ==========================================

def login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            if not user.is_active:
                messages.error(request, 'Your account is inactive.')
                return redirect('/login')

            # Nutritionist approval check
            if user.user_type == 'Nutritionist':

                try:
                    nutritionist = NutritionistRegistration.objects.get(
                        login=user
                    )

                    if nutritionist.status != 'approved':
                        messages.error(
                            request,
                            'Your registration is not approved yet.'
                        )
                        return redirect('/login')

                except NutritionistRegistration.DoesNotExist:
                    messages.error(request, 'Nutritionist profile not found.')
                    return redirect('/login')

            auth_login(request, user)

            request.session['userid'] = user.id
            request.session['username'] = user.username

            if user.is_superuser or user.user_type == 'Admin':

                request.session['usertype'] = 'Admin'
                return redirect('/admin_home')

            request.session['usertype'] = user.user_type

            if user.user_type == 'User':
                return redirect('/user_home')

            elif user.user_type == 'Nutritionist':
                return redirect('/nutritionist_home')

            else:
                auth_logout(request)
                request.session.flush()

                messages.error(request, 'Invalid user type.')
                return redirect('/login')

        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')


# ==========================================
# 3. LOGOUT
# ==========================================

def logout(request):

    auth_logout(request)
    request.session.flush()

    return redirect('/')



# ==========================================
# 4. USER REGISTRATION
# ==========================================

def user_registration(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        age = request.POST.get('age') or None
        gender = request.POST.get('gender')
        height = request.POST.get('height') or None
        weight = request.POST.get('weight') or None

        activity_level = request.POST.get('activity_level')
        food_preference = request.POST.get('food_preference')
        allergies = request.POST.get('allergies')
        health_goal = request.POST.get('health_goal')

        if not all([name, username, email, phone, password]):
            messages.error(request, 'Please fill all required fields.')
            return redirect('/user_registration')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('/user_registration')

        if Login.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('/user_registration')

        if UserRegistration.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return redirect('/user_registration')

        with transaction.atomic():

            user = Login.objects.create_user(
                username=username,
                email=email,
                password=password,
                user_type='User',
                view_pass=''
            )

            UserRegistration.objects.create(
                login=user,
                name=name,
                email=email,
                phone=phone,
                address=address,
                age=age,
                gender=gender,
                height=height,
                weight=weight,
                activity_level=activity_level,
                food_preference=food_preference,
                allergies=allergies,
                health_goal=health_goal
            )

        messages.success(
            request,
            'User registration completed successfully.'
        )

        return redirect('/login')

    return render(request, 'user_registration.html')



# ==========================================
# 5. NUTRITIONIST REGISTRATION
# ==========================================

def nutritionist_registration(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        qualification = request.POST.get('qualification')
        specialization = request.POST.get('specialization')
        experience = request.POST.get('experience', 0)

        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        certificate = request.FILES.get('certificate')
        profile_image = request.FILES.get('profile_image')

        if not all([
            name, username, email, phone,
            qualification, specialization, password
        ]):
            messages.error(request, 'Please fill all required fields.')
            return redirect('/nutritionist_registration')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('/nutritionist_registration')

        if Login.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('/nutritionist_registration')

        if NutritionistRegistration.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return redirect('/nutritionist_registration')

        if Login.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return redirect('/nutritionist_registration')

        try:
            experience = int(experience)

            if experience < 0:
                raise ValueError

        except (ValueError, TypeError):
            messages.error(request, 'Invalid experience.')
            return redirect('/nutritionist_registration')

        with transaction.atomic():

            user = Login.objects.create_user(
                username=username,
                email=email,
                password=password,
                user_type='Nutritionist',
                view_pass=''
            )

            NutritionistRegistration.objects.create(
                login=user,
                name=name,
                email=email,
                phone=phone,
                address=address,
                qualification=qualification,
                specialization=specialization,
                experience=experience,
                certificate=certificate,
                profile_image=profile_image,
                status='pending'
            )

        messages.success(
            request,
            'Nutritionist registration submitted successfully. '
            'Wait for admin approval.'
        )

        return redirect('/login')

    return render(request, 'nutritionist_registration.html')



# ==========================================
# 6. ADMIN DASHBOARD
# ==========================================

def admin_home(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    context = {

        'total_users': UserRegistration.objects.count(),

        'total_nutritionists': NutritionistRegistration.objects.count(),

        'approved_nutritionists': NutritionistRegistration.objects.filter(
            status='approved'
        ).count(),

        'pending_nutritionists': NutritionistRegistration.objects.filter(
            status='pending'
        ).count(),

        'total_foods': Food.objects.count(),

        'total_diet_plans': DietPlan.objects.count(),

        'active_diet_plans': DietPlan.objects.filter(
            is_active=True
        ).count(),

        'total_diet_tips': DietTip.objects.count(),

        'total_workout_charts': WorkoutFoodChart.objects.count(),

        'total_feedback': Feedback.objects.count(),

        'total_reports': Report.objects.count(),

        'pending_reports': Report.objects.filter(
            status='pending'
        ).count(),

    }

    return render(request, 'ADMIN/home.html', context)
