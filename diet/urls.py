from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from myapp import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Public & Auth
    path('', views.home, name='home'),
    path('login', views.login, name='login'),
    path('login/', views.login),
    path('logout', views.logout, name='logout'),
    path('logout/', views.logout),
    path('user_registration', views.user_registration, name='user_registration'),
    path('user_registration/', views.user_registration),
    path('nutritionist_registration', views.nutritionist_registration, name='nutritionist_registration'),
    path('nutritionist_registration/', views.nutritionist_registration),

    # Dashboards
    path('admin_home', views.admin_home, name='admin_home'),
    path('admin_home/', views.admin_home),
    path('user_home', views.user_home, name='user_home'),
    path('user_home/', views.user_home),
    path('nutritionist_home', views.nutritionist_home, name='nutritionist_home'),
    path('nutritionist_home/', views.nutritionist_home),

    # Profiles
    path('user_profile', views.user_profile, name='user_profile'),
    path('user_profile/', views.user_profile),
    path('nutritionist_profile', views.nutritionist_profile, name='nutritionist_profile'),
    path('nutritionist_profile/', views.nutritionist_profile),

    # Admin — Users & Nutritionists
    path('view_users', views.view_users, name='view_users'),
    path('view_nutritionists', views.view_nutritionists, name='view_nutritionists'),
    path('approve_nutritionist/<int:nutritionist_id>', views.approve_nutritionist, name='approve_nutritionist'),
    path('reject_nutritionist/<int:nutritionist_id>', views.reject_nutritionist, name='reject_nutritionist'),
    path('delete_user/<int:user_id>', views.delete_user, name='delete_user'),
    path('delete_nutritionist/<int:nutritionist_id>', views.delete_nutritionist, name='delete_nutritionist'),
    path('block_user/<int:user_id>', views.block_user, name='block_user'),
    path('unblock_user/<int:user_id>', views.unblock_user, name='unblock_user'),
    path('block_nutritionist/<int:nutritionist_id>', views.block_nutritionist, name='block_nutritionist'),
    path('unblock_nutritionist/<int:nutritionist_id>', views.unblock_nutritionist, name='unblock_nutritionist'),

    # Foods
    path('add_food', views.add_food, name='add_food'),
    path('view_foods_admin', views.view_foods_admin, name='view_foods_admin'),
    path('update_food/<int:food_id>', views.update_food, name='update_food'),
    path('delete_food/<int:food_id>', views.delete_food, name='delete_food'),
    path('user_view_foods', views.user_view_foods, name='user_view_foods'),
    path('nutritionist_view_foods', views.nutritionist_view_foods, name='nutritionist_view_foods'),

    # Diet Tips
    path('add_diet_tip', views.add_diet_tip, name='add_diet_tip'),
    path('view_diet_tips_admin', views.view_diet_tips_admin, name='view_diet_tips_admin'),
    path('update_diet_tip/<int:tip_id>', views.update_diet_tip, name='update_diet_tip'),
    path('delete_diet_tip/<int:tip_id>', views.delete_diet_tip, name='delete_diet_tip'),
    path('user_view_diet_tips', views.user_view_diet_tips, name='user_view_diet_tips'),
    path('nutritionist_view_diet_tips', views.nutritionist_view_diet_tips, name='nutritionist_view_diet_tips'),

    # Workout Food Charts
    path('add_workout_chart', views.add_workout_chart, name='add_workout_chart'),
    path('view_workout_charts_admin', views.view_workout_charts_admin, name='view_workout_charts_admin'),
    path('update_workout_chart/<int:chart_id>', views.update_workout_chart, name='update_workout_chart'),
    path('delete_workout_chart/<int:chart_id>', views.delete_workout_chart, name='delete_workout_chart'),
    path('user_view_workout_charts', views.user_view_workout_charts, name='user_view_workout_charts'),
    path('nutritionist_view_workout_charts', views.nutritionist_view_workout_charts, name='nutritionist_view_workout_charts'),

    # Diet Plans
    path('add_diet_plan', views.add_diet_plan, name='add_diet_plan'),
    path('nutritionist_diet_plans', views.nutritionist_diet_plans, name='nutritionist_diet_plans'),
    path('nutritionist_view_diet_plans', views.nutritionist_diet_plans, name='nutritionist_view_diet_plans'),
    path('update_diet_plan/<int:plan_id>', views.update_diet_plan, name='update_diet_plan'),
    path('delete_diet_plan/<int:plan_id>', views.delete_diet_plan, name='delete_diet_plan'),
    path('user_view_diet_plans', views.user_view_diet_plans, name='user_view_diet_plans'),
    path('user_view_diet_plan_details/<int:plan_id>', views.user_view_diet_plan_details, name='user_view_diet_plan_details'),
    path('admin_view_diet_plans', views.admin_view_diet_plans, name='admin_view_diet_plans'),

    # Feedback
    path('add_feedback', views.add_feedback, name='add_feedback'),
    path('edit_feedback/<int:feedback_id>', views.edit_feedback, name='edit_feedback'),
    path('user_view_feedback', views.user_view_feedback, name='user_view_feedback'),
    path('nutritionist_view_feedback', views.nutritionist_view_feedback, name='nutritionist_view_feedback'),
    path('reply_feedback/<int:feedback_id>', views.reply_feedback, name='reply_feedback'),
    path('admin_view_feedback', views.admin_view_feedback, name='admin_view_feedback'),

    # Nutritionist Selection & Personal Diet Plan Requests
    path('user_view_nutritionists', views.user_view_nutritionists, name='user_view_nutritionists'),
    path('request_diet_plan/<int:nutritionist_id>', views.request_diet_plan, name='request_diet_plan'),
    path('user_view_requests', views.user_view_requests, name='user_view_requests'),
    path('nutritionist_view_requests', views.nutritionist_view_requests, name='nutritionist_view_requests'),
    path('accept_request/<int:request_id>', views.accept_request, name='accept_request'),
    path('reject_request/<int:request_id>', views.reject_request, name='reject_request'),
    path('nutritionist_view_user_details/<int:user_id>', views.nutritionist_view_user_details, name='nutritionist_view_user_details'),
    path('suggest_diet_plan/<int:request_id>', views.suggest_diet_plan, name='suggest_diet_plan'),

    # User Progress
    path('add_progress', views.add_progress, name='add_progress'),
    path('user_view_progress', views.user_view_progress, name='user_view_progress'),

    # Reports
    path('add_report', views.add_report, name='add_report'),
    path('user_view_reports', views.user_view_reports, name='user_view_reports'),
    path('user_view_report_details/<int:report_id>', views.user_view_report_details, name='user_view_report_details'),
    path('admin_view_reports', views.admin_view_reports, name='admin_view_reports'),
    path('update_report/<int:report_id>', views.update_report, name='update_report'),
    path('delete_report/<int:report_id>', views.delete_report, name='delete_report'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
