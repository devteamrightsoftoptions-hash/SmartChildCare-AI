from django.urls import path
from django.shortcuts import render
from . import views
from . import ai_views
from . import vaccine_views
from .ml_integration import ml_health_prediction, ml_model_status, ml_model_info

urlpatterns = [
    # Home and Auth
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Admin
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/delete_user/<int:uid>/', views.admin_delete_user, name='admin_delete_user'),
    path('admin-dashboard/edit_user/<int:uid>/', views.admin_edit_user, name='admin_edit_user'),
    path('admin-dashboard/resources/', views.admin_resources, name='admin_resources'),
    path('admin-dashboard/resources/add/', views.admin_add_resource, name='admin_add_resource'),
    path('admin-dashboard/resources/edit/<int:rid>/', views.admin_edit_resource, name='admin_edit_resource'),
    path('admin-dashboard/resources/delete/<int:rid>/', views.admin_delete_resource, name='admin_delete_resource'),
    path('admin-dashboard/resources/bulk-delete/', views.admin_bulk_delete_resources, name='admin_bulk_delete_resources'),
    path('admin-dashboard/resources/seed/', views.admin_seed_resources, name='admin_seed_resources'),
    
    # Child CRUD
    path('child/add/', views.child_add, name='child_add'),
    path('child/edit/<int:cid>/', views.child_edit, name='child_edit'),
    path('child/delete/<int:cid>/', views.child_delete, name='child_delete'),
    
    # Growth Records
    path('growth/<int:cid>/', views.growth_list, name='growth_list'),
    path('growth/add/<int:cid>/', views.growth_add, name='growth_add'),
    path('growth/delete/<int:rid>/<int:cid>/', views.growth_delete, name='growth_delete'),
    
    # Milestones
    path('milestones_overview/<int:cid>/', views.milestones_overview, name='milestones_overview'),
    path('milestone_questions/<int:cid>/<group_label>/', views.milestone_questions, name='milestone_questions'),
    path('parent_notes/<int:cid>/', views.parent_notes, name='parent_notes'),
    
    # AI Milestones
    path('ai_milestones_overview/<int:cid>/', views.ai_milestones_overview, name='ai_milestones_overview'),
    path('ai_milestones_quiz/<int:cid>/', views.ai_milestones_quiz, name='ai_milestones_quiz'),
    path('update_milestone_status/<int:cid>/', views.update_milestone_status, name='update_milestone_status'),
    path('update_0_6_milestone_status/<int:cid>/', views.update_0_6_milestone_status, name='update_0_6_milestone_status'),
    path('get_milestone_insights/<int:cid>/', views.get_milestone_insights, name='get_milestone_insights'),
    path('get_milestone_activities/<int:cid>/', views.get_milestone_activities, name='get_milestone_activities'),
    path('reset_milestone_questions/<int:cid>/', views.reset_milestone_questions, name='reset_milestone_questions'),
    path('reset_0_6_milestone_questions/<int:cid>/', views.reset_0_6_milestone_questions, name='reset_0_6_milestone_questions'),
    
    # Educational Resources
    path('education/', views.education_resources, name='education_resources'),
    path('education/resource/<int:resource_id>/', views.education_resource_detail, name='education_resource_detail'),
    path('education/download/<int:rid>/', views.educational_resource_download, name='educational_resource_download'),
    path('education/add/', views.add_education_resource, name='add_education_resource'),
    path('education/edit/<int:resource_id>/', views.edit_education_resource, name='edit_education_resource'),
    path('education/delete/<int:resource_id>/', views.delete_education_resource, name='delete_education_resource'),
    
    # Age-Based Vaccination System - NEW
    path('vaccines/<int:child_id>/', vaccine_views.age_based_vaccine_schedule, name='age_based_vaccine_schedule'),
    path('vaccines/mark-administered/<int:record_id>/', vaccine_views.mark_vaccine_administered, name='mark_vaccine_administered'),
    # path('vaccines/alerts/<int:child_id>/', vaccine_views.vaccine_alerts, name='vaccine_alerts'),
    path('vaccines/alert/mark-read/<int:alert_id>/', vaccine_views.mark_alert_read, name='mark_alert_read'),
    path('vaccines/alert/resolve/<int:alert_id>/', vaccine_views.resolve_alert, name='resolve_alert'),
    path('vaccines/timeline/<int:child_id>/', vaccine_views.vaccine_timeline, name='vaccine_timeline'),
    path('vaccines/update/<int:child_id>/', vaccine_views.update_all_vaccines, name='update_all_vaccines'),
    
    # Vaccination & Medical Records (Legacy - keeping for compatibility)
    path('vaccination/<int:cid>/', views.vaccination_schedule, name='vaccination_schedule'),
    path('vaccination/add/<int:cid>/', views.vaccination_add, name='vaccination_add'),
    path('vaccination/edit/<int:vid>/', views.vaccination_edit, name='vaccination_edit'),
    path('vaccination/delete/<int:vid>/', views.vaccination_delete, name='vaccination_delete'),
    
    path('doctor_visits/<int:cid>/', views.doctor_visits, name='doctor_visits'),
    path('doctor_visit/add/<int:cid>/', views.doctor_visit_add, name='doctor_visit_add'),
    path('doctor_visit/edit/<int:vid>/', views.doctor_visit_edit, name='doctor_visit_edit'),
    path('doctor_visit/delete/<int:vid>/', views.doctor_visit_delete, name='doctor_visit_delete'),
    
    path('medical_reports/<int:cid>/', views.medical_reports, name='medical_reports'),
    path('medical-reports/add/<int:cid>/', views.medical_report_add, name='medical_report_add'),
    path('medical-reports/download/<int:rid>/', views.medical_report_download, name='medical_report_download'),
    path('medical_report/edit/<int:rid>/', views.medical_report_edit, name='medical_report_edit'),
    path('medical_report/delete/<int:rid>/', views.medical_report_delete, name='medical_report_delete'),
    
    # Smart Reminders
    path('smart_reminders/', views.smart_reminders_entry, name='smart_reminders_entry'),
    path('smart_reminders/<int:cid>/', views.smart_reminders, name='smart_reminders'),
    
    # AI Integration URLs - NEW
    path('ai/vaccination/<int:cid>/', ai_views.vaccination_ai_dashboard, name='ai_vaccination_dashboard'),
    path('ai/growth/<int:cid>/', ai_views.growth_analytics_dashboard, name='ai_growth_analytics'),
    path('ai/medical/<int:cid>/', ai_views.medical_document_ai, name='ai_medical_document_ai'),
    path('ai/insights/<int:cid>/', ai_views.ai_insights_overview, name='ai_insights_overview'),
    path('ai/health-score/<int:cid>/', ai_views.ai_health_score_dashboard, name='ai_health_score_dashboard'),
    path('ai/predictive/<int:cid>/', ai_views.ai_predictive_insights, name='ai_predictive_insights'),
    
    # AI Vaccination Analysis URLs
    path('ai/vaccination/risk/<int:cid>/', ai_views.ai_vaccination_risk_analysis, name='ai_vaccination_risk_analysis'),
    path('ai/vaccination/schedule/<int:cid>/', ai_views.ai_predict_vaccination_schedule, name='ai_predict_vaccination_schedule'),
    
    # AI Growth Analysis URLs
    path('ai/growth/trends/<int:cid>/', ai_views.ai_growth_trend_analysis, name='ai_growth_trend_analysis'),
    path('ai/growth/chart-data/<int:cid>/', ai_views.ai_growth_chart_data, name='ai_growth_chart_data'),
    
    # AI Medical Document URLs
    path('ai/medical/upload/<int:cid>/', ai_views.ai_medical_document_upload, name='ai_medical_document_upload'),
    
    # AI API Endpoints
    path('api/analyze-document/', ai_views.analyze_medical_document, name='api_analyze_medical_document'),
    path('api/classify-document/', ai_views.classify_medical_document, name='api_classify_medical_document'),
    
    # AI Test Page
    path('ai-test/', lambda request: render(request, 'ai_test.html'), name='ai_test'),
    
    # Automatic Health Analysis
    path('health-analysis/', views.health_analysis_page, name='health_analysis_page'),
    path('api/analyze-child/', views.analyze_child, name='analyze_child'),
    
    # ML Model Integration - NEW
    path('api/ml-predict/', ml_health_prediction, name='ml_health_prediction'),
    path('api/ml-status/', ml_model_status, name='ml_model_status'),
    path('api/ml-info/', ml_model_info, name='ml_model_info'),
    
    # Legacy AI URLs (keeping for compatibility)
    path('ai_vaccination_predictor/<int:cid>/', views.ai_vaccination_predictor, name='ai_vaccination_predictor'),
    path('ai_growth_analyzer/<int:cid>/', views.ai_growth_analyzer, name='ai_growth_analyzer'),
    
    # Nutrition AI
    path('nutrition/<int:cid>/', views.nutrition_planner, name='nutrition_planner'),
    path('api/nutrition-ai/', views.nutrition_ai, name='nutrition_ai'),
    path('api/nutrition-calendar/<int:cid>/', views.nutrition_calendar_api, name='nutrition_calendar_api'),

    # Disability Care AI
    path('disability-care/', views.disability_care_view, name='disability_care_page'),
    path('disability-care/<int:cid>/', views.disability_care_view, name='disability_care_child'),
    path('api/disability-support/', views.disability_support, name='disability_care'),
]
