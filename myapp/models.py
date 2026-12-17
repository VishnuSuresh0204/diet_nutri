
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator


# ==========================================
# LOGIN
# ==========================================

class Login(AbstractUser):

    user_type = models.CharField(max_length=50, blank=True)

    # Do not store actual passwords in this field.
    view_pass = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.username


# ==========================================
# USER REGISTRATION
# ==========================================

class UserRegistration(models.Model):

    login = models.OneToOneField(
        Login,
        on_delete=models.CASCADE,
        related_name='user_profile'
    )

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True)

    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=20, blank=True)
    height = models.FloatField(null=True, blank=True)
    weight = models.FloatField(null=True, blank=True)

    activity_level = models.CharField(max_length=50, blank=True)
    food_preference = models.CharField(max_length=100, blank=True)
    allergies = models.TextField(blank=True)
    health_goal = models.CharField(max_length=100, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# ==========================================
# NUTRITIONIST REGISTRATION
# ==========================================

class NutritionistRegistration(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    login = models.OneToOneField(
        Login,
        on_delete=models.CASCADE,
        related_name='nutrision_profile'
    )

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True)

    qualification = models.CharField(max_length=200)
    specialization = models.CharField(max_length=200)
    experience = models.IntegerField(default=0)

    certificate = models.FileField(
        upload_to='certificates/',
        blank=True,
        null=True
    )

    profile_image = models.ImageField(
        upload_to='nutritionists/',
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# ==========================================
# FOOD DATABASE
# ==========================================

class Food(models.Model):

    FOOD_CATEGORY_CHOICES = [
        ('fruit', 'Fruits'),
        ('vegetable', 'Vegetables'),
        ('grains', 'Grains'),
        ('dairy', 'Dairy Products'),
        ('protein', 'Protein Foods'),
        ('meat', 'Meat'),
        ('seafood', 'Seafood'),
        ('nuts', 'Nuts and Seeds'),
        ('beverages', 'Beverages'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)

    category = models.CharField(
        max_length=50,
        choices=FOOD_CATEGORY_CHOICES
    )

    calories = models.FloatField(default=0)
    protein = models.FloatField(default=0)
    carbohydrates = models.FloatField(default=0)
    fats = models.FloatField(default=0)
    fiber = models.FloatField(default=0)

    serving_size = models.CharField(
        max_length=100,
        default='100g'
    )

    description = models.TextField(blank=True)

    image = models.ImageField(
        upload_to='foods/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# ==========================================
# DIET PLAN
# ==========================================

class DietPlan(models.Model):

    DIET_TYPE_CHOICES = [
        ('low_carb', 'Low Carb'),
        ('low_fat', 'Low Fat'),
        ('high_protein', 'High Protein'),
        ('balanced', 'Balanced'),
        ('keto', 'Keto'),
        ('vegan', 'Vegan'),
        ('mediterranean', 'Mediterranean'),
    ]

    GOAL_CHOICES = [
        ('weight_loss', 'Weight Loss'),
        ('weight_gain', 'Weight Gain'),
        ('muscle_building', 'Muscle Building'),
        ('maintenance', 'Maintenance'),
    ]

    user = models.ForeignKey(
        UserRegistration,
        on_delete=models.CASCADE,
        related_name='diet_plans'
    )

    nutritionist = models.ForeignKey(
        NutritionistRegistration,
        on_delete=models.CASCADE,
        related_name='created_diet_plans'
    )

    title = models.CharField(max_length=200)
    description = models.TextField()

    diet_type = models.CharField(
        max_length=50,
        choices=DIET_TYPE_CHOICES,
        default='balanced'
    )

    goal = models.CharField(
        max_length=50,
        choices=GOAL_CHOICES,
        default='maintenance'
    )

    daily_calories = models.FloatField(default=0)

    breakfast = models.TextField(blank=True)
    lunch = models.TextField(blank=True)
    dinner = models.TextField(blank=True)
    snack = models.TextField(blank=True)

    content = models.TextField(blank=True)

    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


# ==========================================
# DIET TIPS
# ==========================================

class DietTip(models.Model):

    TIP_CATEGORY_CHOICES = [
        ('nutrition', 'Nutrition'),
        ('hydration', 'Hydration'),
        ('lifestyle', 'Lifestyle'),
        ('mental_health', 'Mental Health'),
        ('exercise', 'Exercise'),
    ]

    IMPORTANCE_CHOICES = [
        ('essential', 'Essential'),
        ('recommended', 'Recommended'),
        ('optional', 'Optional'),
    ]

    title = models.CharField(max_length=200)

    category = models.CharField(
        max_length=50,
        choices=TIP_CATEGORY_CHOICES,
        default='nutrition'
    )

    importance = models.CharField(
        max_length=50,
        choices=IMPORTANCE_CHOICES,
        default='recommended'
    )

    description = models.TextField(blank=True)
    how_to_implement = models.TextField(blank=True)

    image = models.ImageField(
        upload_to='diet_tips/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# ==========================================
# WORKOUT FOOD CHART
# ==========================================

class WorkoutFoodChart(models.Model):

    title = models.CharField(max_length=200)
    description = models.TextField()
    content = models.TextField()

    image = models.ImageField(
        upload_to='food_charts/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# ==========================================
# FEEDBACK
# ==========================================

class Feedback(models.Model):

    user = models.ForeignKey(
        UserRegistration,
        on_delete=models.CASCADE,
        related_name='feedbacks'
    )

    nutritionist = models.ForeignKey(
        NutritionistRegistration,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='feedbacks'
    )

    subject = models.CharField(max_length=200)
    message = models.TextField()

    rating = models.IntegerField(
        default=5,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    reply = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.subject


# ==========================================
# REPORT
# ==========================================

class Report(models.Model):

    REPORT_TYPE_CHOICES = [
        ('nutritionist', 'Nutritionist Complaint'),
        ('diet_plan', 'Diet Plan Issue'),
        ('technical', 'Technical Issue'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('reviewed', 'Reviewed'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(
        UserRegistration,
        on_delete=models.CASCADE,
        related_name='reports'
    )

    nutritionist = models.ForeignKey(
        NutritionistRegistration,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports'
    )

    report_type = models.CharField(
        max_length=50,
        choices=REPORT_TYPE_CHOICES
    )

    subject = models.CharField(max_length=200)
    description = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    admin_response = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.subject


# ==========================================
# DIET PLAN REQUEST (USER -> NUTRITIONIST)
# ==========================================

class DietPlanRequest(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(
        UserRegistration,
        on_delete=models.CASCADE,
        related_name='diet_requests'
    )

    nutritionist = models.ForeignKey(
        NutritionistRegistration,
        on_delete=models.CASCADE,
        related_name='received_requests'
    )

    message = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.name} -> {self.nutritionist.name} ({self.status})"


# ==========================================
# USER PROGRESS
# ==========================================

class UserProgress(models.Model):

    ADHERENCE_CHOICES = [
        ('high', 'High (Followed Strictly)'),
        ('medium', 'Moderate (Mostly Followed)'),
        ('low', 'Low (Needs Adjustment)'),
    ]

    user = models.ForeignKey(
        UserRegistration,
        on_delete=models.CASCADE,
        related_name='progress_logs'
    )

    diet_plan = models.ForeignKey(
        DietPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='progress_logs'
    )

    current_weight = models.FloatField()
    calories_consumed = models.FloatField(null=True, blank=True)
    workout_done = models.CharField(max_length=200, blank=True)
    adherence_level = models.CharField(
        max_length=20,
        choices=ADHERENCE_CHOICES,
        default='high'
    )
    notes = models.TextField(blank=True)
    progress_image = models.ImageField(
        upload_to='progress/',
        blank=True,
        null=True
    )
    recorded_date = models.DateField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.name} - {self.current_weight}kg ({self.recorded_date})"

