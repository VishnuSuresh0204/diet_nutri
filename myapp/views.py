
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.db import transaction
from django.utils import timezone

from datetime import date
from .models import *


def _validate_plan_dates(start_raw, end_raw, require_dates=True, allow_past_start=False):
    """Parse and validate diet plan start/end dates."""
    if require_dates and (not start_raw or not end_raw):
        return None, None, 'Start date and end date are required.'

    try:
        start_dt = date.fromisoformat(start_raw) if start_raw else None
        end_dt = date.fromisoformat(end_raw) if end_raw else None
    except ValueError:
        return None, None, 'Invalid date format. Use YYYY-MM-DD.'

    today = timezone.localdate()
    if start_dt and not allow_past_start and start_dt < today:
        return None, None, 'Start date cannot be in the past.'

    if end_dt and not start_dt:
        return None, None, 'Start date is required when end date is provided.'

    if start_dt and end_dt and end_dt < start_dt:
        return None, None, 'End date cannot be earlier than start date.'

    return start_dt, end_dt, None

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




# ==========================================
# 7. USER DASHBOARD
# ==========================================

def user_home(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    context = {

        'user': user,

        'total_diet_plans': DietPlan.objects.filter(
            user=user
        ).count(),

        'active_diet_plans': DietPlan.objects.filter(
            user=user,
            is_active=True
        ).count(),

        'total_feedback': Feedback.objects.filter(
            user=user
        ).count(),

        'total_reports': Report.objects.filter(
            user=user
        ).count(),

        'recent_diet_plans': DietPlan.objects.filter(
            user=user
        ).order_by('-created_at')[:5],

    }

    return render(request, 'USER/home.html', context)



# ==========================================
# 8. NUTRITIONIST DASHBOARD
# ==========================================

def nutritionist_home(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid']
    )

    context = {

        'nutritionist': nutritionist,

        'total_diet_plans': DietPlan.objects.filter(
            nutritionist=nutritionist
        ).count(),

        'active_diet_plans': DietPlan.objects.filter(
            nutritionist=nutritionist,
            is_active=True
        ).count(),

        'total_feedback': Feedback.objects.filter(
            nutritionist=nutritionist
        ).count(),

        'total_users': UserRegistration.objects.count(),

    }

    return render(
        request,
        'NUTRITIONIST/home.html',
        context
    )



# ==========================================
# 9. USER PROFILE
# ==========================================

def user_profile(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    if request.method == 'POST':

        email = request.POST.get('email')

        if UserRegistration.objects.filter(
            email=email
        ).exclude(id=user.id).exists():

            messages.error(request, 'Email already exists.')
            return redirect('/user_profile')

        user.name = request.POST.get('name')
        user.email = email
        user.phone = request.POST.get('phone')
        user.address = request.POST.get('address')

        user.age = request.POST.get('age') or None
        user.gender = request.POST.get('gender')
        user.height = request.POST.get('height') or None
        user.weight = request.POST.get('weight') or None

        user.activity_level = request.POST.get('activity_level')
        user.food_preference = request.POST.get('food_preference')
        user.allergies = request.POST.get('allergies')
        user.health_goal = request.POST.get('health_goal')

        user.save()

        user.login.email = email
        user.login.save(update_fields=['email'])

        messages.success(request, 'Profile updated successfully.')

        return redirect('/user_profile')

    return render(
        request,
        'USER/profile.html',
        {'user': user}
    )



# ==========================================
# 10. NUTRITIONIST PROFILE
# ==========================================

def nutritionist_profile(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid']
    )

    if request.method == 'POST':

        email = request.POST.get('email')

        if NutritionistRegistration.objects.filter(
            email=email
        ).exclude(id=nutritionist.id).exists():

            messages.error(request, 'Email already exists.')
            return redirect('/nutritionist_profile')

        nutritionist.name = request.POST.get('name')
        nutritionist.email = email
        nutritionist.phone = request.POST.get('phone')
        nutritionist.address = request.POST.get('address')
        nutritionist.qualification = request.POST.get('qualification')
        nutritionist.specialization = request.POST.get('specialization')
        nutritionist.experience = request.POST.get('experience') or 0

        if request.FILES.get('certificate'):
            nutritionist.certificate = request.FILES.get('certificate')

        if request.FILES.get('profile_image'):
            nutritionist.profile_image = request.FILES.get('profile_image')

        nutritionist.save()

        nutritionist.login.email = email
        nutritionist.login.save(update_fields=['email'])

        messages.success(
            request,
            'Nutritionist profile updated successfully.'
        )

        return redirect('/nutritionist_profile')

    return render(
        request,
        'NUTRITIONIST/profile.html',
        {'nutritionist': nutritionist}
    )



# ==========================================
# 11. VIEW USERS - ADMIN
# ==========================================

def view_users(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    users = UserRegistration.objects.select_related(
        'login'
    ).order_by('-created_at')

    return render(
        request,
        'ADMIN/view_users.html',
        {'users': users}
    )



# ==========================================
# 12. VIEW NUTRITIONISTS - ADMIN
# ==========================================

def view_nutritionists(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    nutritionists = NutritionistRegistration.objects.select_related(
        'login'
    ).order_by('-created_at')

    return render(
        request,
        'ADMIN/view_nutritionists.html',
        {'nutritionists': nutritionists}
    )


# ==========================================
# 13. APPROVE NUTRITIONIST - ADMIN
# ==========================================

def approve_nutritionist(request, nutritionist_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        id=nutritionist_id
    )

    if request.method == 'POST':

        nutritionist.status = 'approved'
        nutritionist.save(update_fields=['status'])

        messages.success(
            request,
            'Nutritionist approved successfully.'
        )

    return redirect('/view_nutritionists')


# ==========================================
# 14. REJECT NUTRITIONIST - ADMIN
# ==========================================

def reject_nutritionist(request, nutritionist_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        id=nutritionist_id
    )

    if request.method == 'POST':

        nutritionist.status = 'rejected'
        nutritionist.save(update_fields=['status'])

        messages.success(
            request,
            'Nutritionist registration rejected.'
        )

    return redirect('/view_nutritionists')


# ==========================================
# 15. DELETE USER - ADMIN
# ==========================================

def delete_user(request, user_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        id=user_id
    )

    if request.method == 'POST':

        user.login.delete()

        messages.success(
            request,
            'User deleted successfully.'
        )

    return redirect('/view_users')


# ==========================================
# 16. DELETE NUTRITIONIST - ADMIN
# ==========================================

def delete_nutritionist(request, nutritionist_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        id=nutritionist_id
    )

    if request.method == 'POST':

        nutritionist.login.delete()

        messages.success(
            request,
            'Nutritionist deleted successfully.'
        )

    return redirect('/view_nutritionists')


# ==========================================
# 16B. BLOCK / UNBLOCK USER & NUTRITIONIST - ADMIN
# ==========================================

def block_user(request, user_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    user = get_object_or_404(UserRegistration, id=user_id)

    if request.method == 'POST':
        user.login.is_active = False
        user.login.save(update_fields=['is_active'])
        messages.warning(request, f'User {user.name} has been blocked.')

    return redirect('/view_users')


def unblock_user(request, user_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    user = get_object_or_404(UserRegistration, id=user_id)

    if request.method == 'POST':
        user.login.is_active = True
        user.login.save(update_fields=['is_active'])
        messages.success(request, f'User {user.name} has been unblocked.')

    return redirect('/view_users')


def block_nutritionist(request, nutritionist_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        id=nutritionist_id,
        status='approved'
    )

    if request.method == 'POST':
        nutritionist.login.is_active = False
        nutritionist.login.save(update_fields=['is_active'])
        messages.warning(request, f'Nutritionist {nutritionist.name} has been blocked.')

    return redirect('/view_nutritionists')


def unblock_nutritionist(request, nutritionist_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        id=nutritionist_id,
        status='approved'
    )

    if request.method == 'POST':
        nutritionist.login.is_active = True
        nutritionist.login.save(update_fields=['is_active'])
        messages.success(request, f'Nutritionist {nutritionist.name} has been unblocked.')

    return redirect('/view_nutritionists')



# ==========================================
# 17. ADD FOOD - ADMIN
# ==========================================

def add_food(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    if request.method == 'POST':

        name = request.POST.get('name')
        category = request.POST.get('category')

        calories = request.POST.get('calories') or 0
        protein = request.POST.get('protein') or 0
        carbohydrates = request.POST.get('carbohydrates') or 0
        fats = request.POST.get('fats') or 0
        fiber = request.POST.get('fiber') or 0

        serving_size = request.POST.get('serving_size')
        description = request.POST.get('description')

        image = request.FILES.get('image')

        if not all([name, category]):
            messages.error(request, 'Please fill all required fields.')
            return redirect('/add_food')

        Food.objects.create(
            name=name,
            category=category,
            calories=calories,
            protein=protein,
            carbohydrates=carbohydrates,
            fats=fats,
            fiber=fiber,
            serving_size=serving_size or '100g',
            description=description,
            image=image
        )

        messages.success(request, 'Food added successfully.')
        return redirect('/view_foods_admin')

    return render(request, 'ADMIN/add_food.html')


# ==========================================
# 18. VIEW FOODS - ADMIN
# ==========================================

def view_foods_admin(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    foods = Food.objects.all().order_by('-created_at')

    return render(
        request,
        'ADMIN/view_foods.html',
        {'foods': foods}
    )


# ==========================================
# 19. UPDATE FOOD - ADMIN
# ==========================================

def update_food(request, food_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    food = get_object_or_404(Food, id=food_id)

    if request.method == 'POST':

        food.name = request.POST.get('name')
        food.category = request.POST.get('category')

        food.calories = request.POST.get('calories') or 0
        food.protein = request.POST.get('protein') or 0
        food.carbohydrates = request.POST.get('carbohydrates') or 0
        food.fats = request.POST.get('fats') or 0
        food.fiber = request.POST.get('fiber') or 0

        food.serving_size = request.POST.get('serving_size')
        food.description = request.POST.get('description')

        if request.FILES.get('image'):
            food.image = request.FILES.get('image')

        food.save()

        messages.success(request, 'Food updated successfully.')
        return redirect('/view_foods_admin')

    return render(
        request,
        'ADMIN/update_food.html',
        {'food': food}
    )


# ==========================================
# 20. DELETE FOOD - ADMIN
# ==========================================

def delete_food(request, food_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    food = get_object_or_404(Food, id=food_id)

    if request.method == 'POST':

        food.delete()

        messages.success(request, 'Food deleted successfully.')

    return redirect('/view_foods_admin')


# ==========================================
# 21. VIEW FOOD DATABASE - USER
# ==========================================

def user_view_foods(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    foods = Food.objects.all().order_by('name')

    search = request.GET.get('search')

    if search:
        foods = foods.filter(name__icontains=search)

    return render(
        request,
        'USER/view_foods.html',
        {
            'foods': foods,
            'search': search
        }
    )


# ==========================================
# 22. VIEW FOOD DATABASE - NUTRITIONIST
# ==========================================

def nutritionist_view_foods(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    foods = Food.objects.all().order_by('name')

    search = request.GET.get('search')

    if search:
        foods = foods.filter(name__icontains=search)

    return render(
        request,
        'NUTRITIONIST/view_foods.html',
        {
            'foods': foods,
            'search': search
        }
    )


# ==========================================
# 23. ADD DIET TIP - ADMIN
# ==========================================

def add_diet_tip(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    if request.method == 'POST':

        title = request.POST.get('title')
        category = request.POST.get('category')
        importance = request.POST.get('importance')

        description = request.POST.get('description')
        how_to_implement = request.POST.get('how_to_implement')

        image = request.FILES.get('image')

        if not all([title, category, importance]):
            messages.error(request, 'Please fill all required fields.')
            return redirect('/add_diet_tip')

        DietTip.objects.create(
            title=title,
            category=category,
            importance=importance,
            description=description,
            how_to_implement=how_to_implement,
            image=image
        )

        messages.success(request, 'Diet tip added successfully.')
        return redirect('/view_diet_tips_admin')

    return render(request, 'ADMIN/add_diet_tip.html')


# ==========================================
# 24. VIEW DIET TIPS - ADMIN
# ==========================================

def view_diet_tips_admin(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    tips = DietTip.objects.all().order_by('-created_at')

    return render(
        request,
        'ADMIN/view_diet_tips.html',
        {'tips': tips}
    )


# ==========================================
# 25. UPDATE DIET TIP - ADMIN
# ==========================================

def update_diet_tip(request, tip_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    tip = get_object_or_404(DietTip, id=tip_id)

    if request.method == 'POST':

        tip.title = request.POST.get('title')
        tip.category = request.POST.get('category')
        tip.importance = request.POST.get('importance')

        tip.description = request.POST.get('description')
        tip.how_to_implement = request.POST.get('how_to_implement')

        if request.FILES.get('image'):
            tip.image = request.FILES.get('image')

        tip.save()

        messages.success(request, 'Diet tip updated successfully.')
        return redirect('/view_diet_tips_admin')

    return render(
        request,
        'ADMIN/update_diet_tip.html',
        {'tip': tip}
    )


# ==========================================
# 26. DELETE DIET TIP - ADMIN
# ==========================================

def delete_diet_tip(request, tip_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    tip = get_object_or_404(DietTip, id=tip_id)

    if request.method == 'POST':

        tip.delete()

        messages.success(request, 'Diet tip deleted successfully.')

    return redirect('/view_diet_tips_admin')


# ==========================================
# 27. VIEW DIET TIPS - USER
# ==========================================

def user_view_diet_tips(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    tips = DietTip.objects.all().order_by('-created_at')

    return render(
        request,
        'USER/view_diet_tips.html',
        {'tips': tips}
    )


# ==========================================
# 28. VIEW DIET TIPS - NUTRITIONIST
# ==========================================

def nutritionist_view_diet_tips(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    tips = DietTip.objects.all().order_by('-created_at')

    return render(
        request,
        'NUTRITIONIST/view_diet_tips.html',
        {'tips': tips}
    )



# ==========================================
# 29. ADD WORKOUT FOOD CHART - ADMIN
# ==========================================

def add_workout_chart(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    if request.method == 'POST':

        title = request.POST.get('title')
        description = request.POST.get('description')
        content = request.POST.get('content')

        image = request.FILES.get('image')

        if not all([title, description, content]):
            messages.error(request, 'Please fill all required fields.')
            return redirect('/add_workout_chart')

        WorkoutFoodChart.objects.create(
            title=title,
            description=description,
            content=content,
            image=image
        )

        messages.success(
            request,
            'Workout food chart added successfully.'
        )

        return redirect('/view_workout_charts_admin')

    return render(request, 'ADMIN/add_workout_chart.html')


# ==========================================
# 30. VIEW WORKOUT CHARTS - ADMIN
# ==========================================

def view_workout_charts_admin(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    charts = WorkoutFoodChart.objects.all().order_by('-created_at')

    return render(
        request,
        'ADMIN/view_workout_charts.html',
        {'charts': charts}
    )


# ==========================================
# 31. UPDATE WORKOUT CHART - ADMIN
# ==========================================

def update_workout_chart(request, chart_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    chart = get_object_or_404(
        WorkoutFoodChart,
        id=chart_id
    )

    if request.method == 'POST':

        chart.title = request.POST.get('title')
        chart.description = request.POST.get('description')
        chart.content = request.POST.get('content')

        if request.FILES.get('image'):
            chart.image = request.FILES.get('image')

        chart.save()

        messages.success(request, 'Workout chart updated successfully.')
        return redirect('/view_workout_charts_admin')

    return render(
        request,
        'ADMIN/update_workout_chart.html',
        {'chart': chart}
    )


# ==========================================
# 32. DELETE WORKOUT CHART - ADMIN
# ==========================================

def delete_workout_chart(request, chart_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    chart = get_object_or_404(
        WorkoutFoodChart,
        id=chart_id
    )

    if request.method == 'POST':

        chart.delete()

        messages.success(request, 'Workout chart deleted successfully.')

    return redirect('/view_workout_charts_admin')


# ==========================================
# 33. VIEW WORKOUT CHARTS - USER
# ==========================================

def user_view_workout_charts(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    charts = WorkoutFoodChart.objects.all().order_by('-created_at')

    return render(
        request,
        'USER/view_workout_charts.html',
        {'charts': charts}
    )


# ==========================================
# 34. VIEW WORKOUT CHARTS - NUTRITIONIST
# ==========================================

def nutritionist_view_workout_charts(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    charts = WorkoutFoodChart.objects.all().order_by('-created_at')

    return render(
        request,
        'NUTRITIONIST/view_workout_charts.html',
        {'charts': charts}
    )


# ==========================================
# 35. ADD DIET PLAN - NUTRITIONIST
# ==========================================

def add_diet_plan(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid'],
        status='approved'
    )

    users = UserRegistration.objects.all().order_by('name')

    if request.method == 'POST':

        user_id = request.POST.get('user')

        title = request.POST.get('title')
        description = request.POST.get('description')

        diet_type = request.POST.get('diet_type')
        goal = request.POST.get('goal')

        daily_calories = request.POST.get('daily_calories') or 0

        breakfast = request.POST.get('breakfast')
        lunch = request.POST.get('lunch')
        dinner = request.POST.get('dinner')
        snack = request.POST.get('snack')

        content = request.POST.get('content')

        start_raw = request.POST.get('start_date') or None
        end_raw = request.POST.get('end_date') or None

        if not all([user_id, title, description, diet_type, goal]):
            messages.error(request, 'Please fill all required fields.')
            return redirect('/add_diet_plan')

        start_date, end_date, date_err = _validate_plan_dates(
            start_raw, end_raw, require_dates=True, allow_past_start=False
        )
        if date_err:
            messages.error(request, date_err)
            return redirect('/add_diet_plan')

        user = get_object_or_404(
            UserRegistration,
            id=user_id
        )

        DietPlan.objects.create(
            user=user,
            nutritionist=nutritionist,
            title=title,
            description=description,
            diet_type=diet_type,
            goal=goal,
            daily_calories=daily_calories,
            breakfast=breakfast,
            lunch=lunch,
            dinner=dinner,
            snack=snack,
            content=content,
            start_date=start_date,
            end_date=end_date,
            is_active=True
        )

        messages.success(request, 'Diet plan created successfully.')

        return redirect('/nutritionist_diet_plans')

    return render(
        request,
        'NUTRITIONIST/add_diet_plan.html',
        {'users': users}
    )


# ==========================================
# 36. VIEW DIET PLANS - NUTRITIONIST
# ==========================================

def nutritionist_diet_plans(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid']
    )

    plans = DietPlan.objects.filter(
        nutritionist=nutritionist
    ).select_related('user').order_by('-created_at')

    return render(
        request,
        'NUTRITIONIST/diet_plans.html',
        {'plans': plans}
    )



# ==========================================
# 35. UPDATE DIET PLAN - NUTRITIONIST
# ==========================================

def update_diet_plan(request, plan_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid']
    )

    diet_plan = get_object_or_404(
        DietPlan,
        id=plan_id,
        nutritionist=nutritionist
    )

    users = UserRegistration.objects.all().order_by('name')

    if request.method == 'POST':

        user = get_object_or_404(
            UserRegistration,
            id=request.POST.get('user')
        )

        diet_plan.user = user
        diet_plan.title = request.POST.get('title')
        diet_plan.description = request.POST.get('description')
        diet_plan.diet_type = request.POST.get('diet_type')
        diet_plan.goal = request.POST.get('goal')
        diet_plan.daily_calories = request.POST.get('daily_calories') or 0

        diet_plan.breakfast = request.POST.get('breakfast', '')
        diet_plan.lunch = request.POST.get('lunch', '')
        diet_plan.dinner = request.POST.get('dinner', '')
        diet_plan.snack = request.POST.get('snack', '')
        diet_plan.content = request.POST.get('content', '')

        start_date, end_date, date_err = _validate_plan_dates(
            request.POST.get('start_date') or None,
            request.POST.get('end_date') or None,
            require_dates=True,
            allow_past_start=True
        )
        if date_err:
            messages.error(request, date_err)
            return redirect(f'/update_diet_plan/{diet_plan.id}')

        diet_plan.start_date = start_date
        diet_plan.end_date = end_date

        diet_plan.is_active = request.POST.get('is_active') == 'on'

        diet_plan.save()

        messages.success(request, 'Diet plan updated successfully.')
        return redirect('/nutritionist_view_diet_plans')

    return render(
        request,
        'NUTRITIONIST/update_diet_plan.html',
        {
            'diet_plan': diet_plan,
            'users': users
        }
    )


# ==========================================
# 36. DELETE DIET PLAN - NUTRITIONIST
# ==========================================

def delete_diet_plan(request, plan_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid']
    )

    diet_plan = get_object_or_404(
        DietPlan,
        id=plan_id,
        nutritionist=nutritionist
    )

    if request.method == 'POST':

        diet_plan.delete()

        messages.success(request, 'Diet plan deleted successfully.')

    return redirect('/nutritionist_view_diet_plans')



# ==========================================
# 37. VIEW DIET PLANS - USER
# ==========================================

def user_view_diet_plans(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    diet_plans = DietPlan.objects.filter(
        user=user
    ).select_related('nutritionist').order_by('-created_at')

    return render(
        request,
        'USER/view_diet_plans.html',
        {'diet_plans': diet_plans}
    )


# ==========================================
# 38. VIEW DIET PLAN DETAILS - USER
# ==========================================

def user_view_diet_plan_details(request, plan_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    diet_plan = get_object_or_404(
        DietPlan,
        id=plan_id,
        user=user
    )

    return render(
        request,
        'USER/diet_plan_details.html',
        {'diet_plan': diet_plan}
    )


# ==========================================
# 39. VIEW ALL DIET PLANS - ADMIN
# ==========================================

def admin_view_diet_plans(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    diet_plans = DietPlan.objects.select_related(
        'user',
        'nutritionist'
    ).order_by('-created_at')

    return render(
        request,
        'ADMIN/view_diet_plans.html',
        {'diet_plans': diet_plans}
    )


# ==========================================
# 40. ADD FEEDBACK - USER (ONLY AFTER REQUEST ACCEPTED, ONE TIME ONLY)
# ==========================================

def add_feedback(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    today = timezone.localdate()

    accepted_ids = DietPlanRequest.objects.filter(
        user=user,
        status='accepted'
    ).values_list('nutritionist_id', flat=True).distinct()

    accepted_nutritionists = NutritionistRegistration.objects.filter(
        id__in=accepted_ids,
        status='approved'
    )

    ended_nutri_ids = DietPlan.objects.filter(
        user=user,
        nutritionist_id__in=accepted_ids,
        end_date__isnull=False,
        end_date__lt=today
    ).values_list('nutritionist_id', flat=True).distinct()

    ended_nutritionists = NutritionistRegistration.objects.filter(
        id__in=ended_nutri_ids,
        status='approved'
    )

    given_ids = set(
        Feedback.objects.filter(
            user=user,
            nutritionist__isnull=False
        ).values_list('nutritionist_id', flat=True)
    )

    eligible_nutritionists = ended_nutritionists.exclude(id__in=given_ids)
    existing_feedbacks = Feedback.objects.filter(user=user).select_related('nutritionist')

    if request.method == 'POST':

        nutritionist_id = request.POST.get('nutritionist')

        if not nutritionist_id:
            messages.error(request, 'Please select an accepted nutritionist.')
            return redirect('/add_feedback')

        nutritionist = get_object_or_404(
            NutritionistRegistration,
            id=nutritionist_id,
            status='approved'
        )

        if not DietPlanRequest.objects.filter(
            user=user,
            nutritionist=nutritionist,
            status='accepted'
        ).exists():
            messages.error(
                request,
                'You can submit feedback only after your diet plan request is accepted.'
            )
            return redirect('/add_feedback')

        if not DietPlan.objects.filter(
            user=user,
            nutritionist=nutritionist,
            end_date__isnull=False,
            end_date__lt=today
        ).exists():
            messages.error(
                request,
                'You can submit feedback only after your diet plan end date has passed.'
            )
            return redirect('/add_feedback')

        existing = Feedback.objects.filter(
            user=user,
            nutritionist=nutritionist
        ).first()

        if existing:
            messages.warning(
                request,
                'You can submit feedback only once per nutritionist. You may edit your existing feedback.'
            )
            return redirect(f'/edit_feedback/{existing.id}')

        try:
            rating = int(request.POST.get('rating') or 5)

            if rating < 1 or rating > 5:
                raise ValueError

        except (ValueError, TypeError):
            messages.error(request, 'Rating must be between 1 and 5.')
            return redirect('/add_feedback')

        Feedback.objects.create(
            user=user,
            nutritionist=nutritionist,
            subject=request.POST.get('subject'),
            message=request.POST.get('message'),
            rating=rating
        )

        messages.success(request, 'Feedback submitted successfully.')
        return redirect('/user_view_feedback')

    return render(
        request,
        'USER/add_feedback.html',
        {
            'nutritionists': eligible_nutritionists,
            'has_accepted': accepted_nutritionists.exists(),
            'has_ended_plan': ended_nutritionists.exists(),
            'existing_feedbacks': existing_feedbacks,
        }
    )


def edit_feedback(request, feedback_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    feedback = get_object_or_404(
        Feedback,
        id=feedback_id,
        user=user
    )

    if request.method == 'POST':

        try:
            rating = int(request.POST.get('rating') or 5)

            if rating < 1 or rating > 5:
                raise ValueError

        except (ValueError, TypeError):
            messages.error(request, 'Rating must be between 1 and 5.')
            return redirect(f'/edit_feedback/{feedback.id}')

        feedback.subject = request.POST.get('subject')
        feedback.message = request.POST.get('message')
        feedback.rating = rating
        feedback.save(update_fields=['subject', 'message', 'rating', 'updated_at'])

        messages.success(request, 'Feedback updated successfully.')
        return redirect('/user_view_feedback')

    return render(
        request,
        'USER/edit_feedback.html',
        {'feedback': feedback}
    )


# ==========================================
# 41. VIEW FEEDBACK - USER
# ==========================================

def user_view_feedback(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    feedbacks = Feedback.objects.filter(
        user=user
    ).select_related('nutritionist').order_by('-created_at')

    return render(
        request,
        'USER/view_feedback.html',
        {'feedbacks': feedbacks}
    )

# ==========================================
# 42. VIEW FEEDBACK - NUTRITIONIST
# ==========================================

def nutritionist_view_feedback(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid']
    )

    feedbacks = Feedback.objects.filter(
        nutritionist=nutritionist
    ).select_related('user').order_by('-created_at')

    return render(
        request,
        'NUTRITIONIST/view_feedback.html',
        {'feedbacks': feedbacks}
    )

# ==========================================
# 43. REPLY TO FEEDBACK - NUTRITIONIST
# ==========================================

def reply_feedback(request, feedback_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid']
    )

    feedback = get_object_or_404(
        Feedback,
        id=feedback_id,
        nutritionist=nutritionist
    )

    if request.method == 'POST':

        feedback.reply = request.POST.get('reply')
        feedback.save(update_fields=['reply', 'updated_at'])

        messages.success(request, 'Reply submitted successfully.')
        return redirect('/nutritionist_view_feedback')

    return render(
        request,
        'NUTRITIONIST/reply_feedback.html',
        {'feedback': feedback}
    )

# ==========================================
# 44. VIEW ALL FEEDBACK - ADMIN
# ==========================================

def admin_view_feedback(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    feedbacks = Feedback.objects.select_related(
        'user',
        'nutritionist'
    ).order_by('-created_at')

    return render(
        request,
        'ADMIN/view_feedback.html',
        {'feedbacks': feedbacks}
    )

# ==========================================
# 45. ADD REPORT - USER
# ==========================================

def add_report(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    nutritionists = NutritionistRegistration.objects.filter(
        status='approved'
    )

    if request.method == 'POST':

        nutritionist_id = request.POST.get('nutritionist')
        nutritionist = None

        if nutritionist_id:
            nutritionist = get_object_or_404(
                NutritionistRegistration,
                id=nutritionist_id,
                status='approved'
            )

        Report.objects.create(
            user=user,
            nutritionist=nutritionist,
            report_type=request.POST.get('report_type'),
            subject=request.POST.get('subject'),
            description=request.POST.get('description'),
            status='pending'
        )

        messages.success(request, 'Report submitted successfully.')
        return redirect('/user_view_reports')

    return render(
        request,
        'USER/add_report.html',
        {'nutritionists': nutritionists}
    )

# ==========================================
# 46. VIEW REPORTS - USER
# ==========================================

def user_view_reports(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    reports = Report.objects.filter(
        user=user
    ).select_related('nutritionist').order_by('-created_at')

    return render(
        request,
        'USER/view_reports.html',
        {'reports': reports}
    )

# ==========================================
# 47. VIEW REPORT DETAILS - USER
# ==========================================

def user_view_report_details(request, report_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    report = get_object_or_404(
        Report,
        id=report_id,
        user=user
    )

    return render(
        request,
        'USER/report_details.html',
        {'report': report}
    )

# ==========================================
# 48. VIEW ALL REPORTS - ADMIN
# ==========================================

def admin_view_reports(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    reports = Report.objects.select_related(
        'user',
        'nutritionist'
    ).order_by('-created_at')

    return render(
        request,
        'ADMIN/view_reports.html',
        {'reports': reports}
    )

# ==========================================
# 49. UPDATE REPORT - ADMIN
# ==========================================

def update_report(request, report_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    report = get_object_or_404(
        Report,
        id=report_id
    )

    if request.method == 'POST':

        report.status = request.POST.get('status')
        report.admin_response = request.POST.get('admin_response')

        report.save()

        messages.success(request, 'Report updated successfully.')
        return redirect('/admin_view_reports')

    return render(
        request,
        'ADMIN/update_report.html',
        {'report': report}
    )

# ==========================================
# 50. DELETE REPORT - ADMIN
# ==========================================

def delete_report(request, report_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Admin':
        return redirect('/login')

    report = get_object_or_404(
        Report,
        id=report_id
    )

    if request.method == 'POST':

        report.delete()

        messages.success(request, 'Report deleted successfully.')

    return redirect('/admin_view_reports')


# ==========================================
# 51. BROWSE NUTRITIONISTS & REQUEST DIET PLAN - USER
# ==========================================

def user_view_nutritionists(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    nutritionists = NutritionistRegistration.objects.filter(
        status='approved',
        login__is_active=True
    ).order_by('-experience', 'name')

    user_requests = DietPlanRequest.objects.filter(
        user=user
    ).order_by('-created_at')

    latest_by_nutri = {}
    for req in user_requests:
        if req.nutritionist_id not in latest_by_nutri:
            latest_by_nutri[req.nutritionist_id] = req

    nutri_items = [
        {'nutritionist': n, 'request': latest_by_nutri.get(n.id)}
        for n in nutritionists
    ]

    return render(
        request,
        'USER/view_nutritionists.html',
        {'nutri_items': nutri_items}
    )


def request_diet_plan(request, nutritionist_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        id=nutritionist_id,
        status='approved',
        login__is_active=True
    )

    existing_active = DietPlanRequest.objects.filter(
        user=user,
        nutritionist=nutritionist,
        status__in=['pending', 'accepted']
    ).first()

    if request.method == 'POST':

        if existing_active:
            messages.info(
                request,
                f'You already have a {existing_active.status} request with {nutritionist.name}.'
            )
            return redirect('/user_view_requests')

        DietPlanRequest.objects.create(
            user=user,
            nutritionist=nutritionist,
            message=request.POST.get('message', ''),
            status='pending'
        )

        messages.success(
            request,
            f'Personal diet plan request sent to {nutritionist.name}.'
        )
        return redirect('/user_view_requests')

    return render(
        request,
        'USER/request_diet_plan.html',
        {
            'nutritionist': nutritionist,
            'existing_active': existing_active,
        }
    )


def user_view_requests(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    requests_list = DietPlanRequest.objects.filter(
        user=user
    ).select_related('nutritionist').order_by('-created_at')

    return render(
        request,
        'USER/view_requests.html',
        {'requests_list': requests_list}
    )


# ==========================================
# 52. NUTRITIONIST — REQUESTS, USER FULL DETAILS & SUGGEST PLAN
# ==========================================

def nutritionist_view_requests(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid']
    )

    requests_list = DietPlanRequest.objects.filter(
        nutritionist=nutritionist
    ).select_related('user').order_by('-created_at')

    return render(
        request,
        'NUTRITIONIST/view_requests.html',
        {'requests_list': requests_list}
    )


def accept_request(request, request_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid']
    )

    plan_request = get_object_or_404(
        DietPlanRequest,
        id=request_id,
        nutritionist=nutritionist
    )

    if request.method == 'POST':
        plan_request.status = 'accepted'
        plan_request.save(update_fields=['status', 'updated_at'])
        messages.success(
            request,
            f'Accepted diet plan request from {plan_request.user.name}.'
        )

    return redirect('/nutritionist_view_requests')


def reject_request(request, request_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid']
    )

    plan_request = get_object_or_404(
        DietPlanRequest,
        id=request_id,
        nutritionist=nutritionist
    )

    if request.method == 'POST':
        plan_request.status = 'rejected'
        plan_request.save(update_fields=['status', 'updated_at'])
        messages.info(
            request,
            f'Rejected diet plan request from {plan_request.user.name}.'
        )

    return redirect('/nutritionist_view_requests')


def nutritionist_view_user_details(request, user_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid']
    )

    target_user = get_object_or_404(UserRegistration, id=user_id)

    has_relation = (
        DietPlanRequest.objects.filter(user=target_user, nutritionist=nutritionist).exists()
        or DietPlan.objects.filter(user=target_user, nutritionist=nutritionist).exists()
    )

    if not has_relation:
        messages.error(request, 'You do not have access to this member profile.')
        return redirect('/nutritionist_view_requests')

    accepted_request = DietPlanRequest.objects.filter(
        user=target_user,
        nutritionist=nutritionist,
        status='accepted'
    ).order_by('-created_at').first()

    diet_plans = DietPlan.objects.filter(
        user=target_user,
        nutritionist=nutritionist
    ).order_by('-created_at')

    progress_logs = UserProgress.objects.filter(
        user=target_user
    ).select_related('diet_plan').order_by('-created_at')

    return render(
        request,
        'NUTRITIONIST/user_details.html',
        {
            'target_user': target_user,
            'accepted_request': accepted_request,
            'diet_plans': diet_plans,
            'progress_logs': progress_logs,
        }
    )


def suggest_diet_plan(request, request_id):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'Nutritionist':
        return redirect('/login')

    nutritionist = get_object_or_404(
        NutritionistRegistration,
        login_id=request.session['userid'],
        status='approved'
    )

    plan_request = get_object_or_404(
        DietPlanRequest,
        id=request_id,
        nutritionist=nutritionist,
        status='accepted'
    )

    target_user = plan_request.user

    if request.method == 'POST':

        title = request.POST.get('title')
        description = request.POST.get('description')
        diet_type = request.POST.get('diet_type')
        goal = request.POST.get('goal')
        daily_calories = request.POST.get('daily_calories') or 0

        if not all([title, description, diet_type, goal]):
            messages.error(request, 'Please fill all required fields.')
            return redirect(f'/suggest_diet_plan/{plan_request.id}')

        start_date, end_date, date_err = _validate_plan_dates(
            request.POST.get('start_date') or None,
            request.POST.get('end_date') or None,
            require_dates=True,
            allow_past_start=False
        )
        if date_err:
            messages.error(request, date_err)
            return redirect(f'/suggest_diet_plan/{plan_request.id}')

        DietPlan.objects.create(
            user=target_user,
            nutritionist=nutritionist,
            title=title,
            description=description,
            diet_type=diet_type,
            goal=goal,
            daily_calories=daily_calories,
            breakfast=request.POST.get('breakfast', ''),
            lunch=request.POST.get('lunch', ''),
            dinner=request.POST.get('dinner', ''),
            snack=request.POST.get('snack', ''),
            content=request.POST.get('content', ''),
            start_date=start_date,
            end_date=end_date,
            is_active=True
        )

        messages.success(
            request,
            f'Personalized diet plan suggested for {target_user.name}.'
        )
        return redirect(f'/nutritionist_view_user_details/{target_user.id}')

    return render(
        request,
        'NUTRITIONIST/suggest_diet_plan.html',
        {
            'plan_request': plan_request,
            'target_user': target_user,
        }
    )


# ==========================================
# 53. USER PROGRESS UPLOAD & VIEW
# ==========================================

def add_progress(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    diet_plans = DietPlan.objects.filter(
        user=user
    ).order_by('-created_at')

    if request.method == 'POST':

        try:
            current_weight = float(request.POST.get('current_weight'))
            if current_weight <= 0:
                raise ValueError
        except (ValueError, TypeError):
            messages.error(request, 'Please enter a valid current weight.')
            return redirect('/add_progress')

        diet_plan = None
        diet_plan_id = request.POST.get('diet_plan')
        if diet_plan_id:
            diet_plan = get_object_or_404(DietPlan, id=diet_plan_id, user=user)

        calories_raw = request.POST.get('calories_consumed')
        calories_consumed = float(calories_raw) if calories_raw else None

        UserProgress.objects.create(
            user=user,
            diet_plan=diet_plan,
            current_weight=current_weight,
            calories_consumed=calories_consumed,
            workout_done=request.POST.get('workout_done', ''),
            adherence_level=request.POST.get('adherence_level') or 'high',
            notes=request.POST.get('notes', ''),
            progress_image=request.FILES.get('progress_image')
        )

        messages.success(request, 'Progress uploaded successfully.')
        return redirect('/user_view_progress')

    return render(
        request,
        'USER/add_progress.html',
        {'diet_plans': diet_plans}
    )


def user_view_progress(request):

    if 'userid' not in request.session:
        return redirect('/login')

    if request.session.get('usertype') != 'User':
        return redirect('/login')

    user = get_object_or_404(
        UserRegistration,
        login_id=request.session['userid']
    )

    progress_logs = UserProgress.objects.filter(
        user=user
    ).select_related('diet_plan').order_by('-created_at')

    return render(
        request,
        'USER/view_progress.html',
        {'progress_logs': progress_logs}
    )
