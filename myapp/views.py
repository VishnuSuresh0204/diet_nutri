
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

        start_date = request.POST.get('start_date') or None
        end_date = request.POST.get('end_date') or None

        if not all([user_id, title, description, diet_type, goal]):
            messages.error(request, 'Please fill all required fields.')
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

        diet_plan.breakfast = request.POST.get('breakfast')
        diet_plan.lunch = request.POST.get('lunch')
        diet_plan.dinner = request.POST.get('dinner')
        diet_plan.snack = request.POST.get('snack')
        diet_plan.content = request.POST.get('content')

        diet_plan.start_date = request.POST.get('start_date') or None
        diet_plan.end_date = request.POST.get('end_date') or None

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
# 40. ADD FEEDBACK - USER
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
        {'nutritionists': nutritionists}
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
