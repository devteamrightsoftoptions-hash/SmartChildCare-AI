from django.urls import path
from . import views
from . import ai_views

app_name = 'growth_tracker'

urlpatterns = [
    # Existing URLs...
    path('', views.dashboard, name='dashboard'),
    path('add_child/', views.add_child, name='add_child'),
    path('edit_child/<int:child_id>/', views.edit_child, name='edit_child'),
    path('delete_child/<int:child_id>/', views.delete_child, name='delete_child'),
    path('child/<int:child_id>/', views.child_detail, name='child_detail'),
    
    # Growth tracking URLs
    path('growth/add/<int:child_id>/', views.add_growth_record, name='add_growth_record'),
    path('growth/list/<int:child_id>/', views.growth_list, name='growth_list'),
    path('growth/edit/<int:record_id>/', views.edit_growth_record, name='edit_growth_record'),
    path('growth/delete/<int:record_id>/', views.delete_growth_record, name='delete_growth_record'),
    
    # Vaccination URLs
    path('vaccination/add/<int:child_id>/', views.add_vaccination, name='add_vaccination'),
    path('vaccination/list/<int:child_id>/', views.vaccination_list, name='vaccination_list'),
    path('vaccination/edit/<int:vaccination_id>/', views.edit_vaccination, name='edit_vaccination'),
    path('vaccination/delete/<int:vaccination_id>/', views.delete_vaccination, name='delete_vaccination'),
    
    # Medical records URLs
    path('medical/add/<int:child_id>/', views.add_medical_report, name='add_medical_report'),
    path('medical/list/<int:child_id>/', views.medical_reports, name='medical_reports'),
    path('medical/edit/<int:report_id>/', views.edit_medical_report, name='edit_medical_report'),
    path('medical/delete/<int:report_id>/', views.delete_medical_report, name='delete_medical_report'),
    
    # Doctor visit URLs
    path('doctor/add/<int:child_id>/', views.add_doctor_visit, name='add_doctor_visit'),
    path('doctor/list/<int:child_id>/', views.doctor_visits, name='doctor_visits'),
    path('doctor/edit/<int:visit_id>/', views.edit_doctor_visit, name='edit_doctor_visit'),
    path('doctor/delete/<int:visit_id>/', views.delete_doctor_visit, name='delete_doctor_visit'),
    
    # Milestone URLs
    path('milestones/<int:child_id>/', views.milestones_overview, name='milestones_overview'),
    path('milestones/quiz/<int:child_id>/', views.milestone_quiz, name='milestone_quiz'),
    path('milestones/submit/<int:child_id>/', views.submit_milestone_quiz, name='submit_milestone_quiz'),
    
    # AI Milestone URLs
    path('ai/milestones/<int:child_id>/', views.ai_milestones_overview, name='ai_milestones_overview'),
    path('ai/milestones/quiz/<int:child_id>/', views.ai_milestones_quiz, name='ai_milestones_quiz'),
    
    # Education URLs
    path('education/resources/', views.education_resources, name='education_resources'),
    path('education/resources/<int:resource_id>/', views.education_resource_detail, name='education_resource_detail'),
    path('education/add/', views.add_education_resource, name='add_education_resource'),
    path('education/edit/<int:resource_id>/', views.edit_education_resource, name='edit_education_resource'),
    path('education/delete/<int:resource_id>/', views.delete_education_resource, name='delete_education_resource'),
    
    # Nutrition URLs
    path('nutrition/plan/<int:child_id>/', views.nutrition_plan, name='nutrition_plan'),
    path('nutrition/goals/<int:child_id>/', views.nutrition_goals, name='nutrition_goals'),
    
    # Smart Reminders URLs
    path('reminders/', views.smart_reminders_entry, name='smart_reminders'),
    
    # AI Integration URLs - NEW
    path('ai/vaccination/<int:child_id>/', ai_views.vaccination_ai_dashboard, name='ai_vaccination_dashboard'),
    path('ai/growth/<int:child_id>/', ai_views.growth_analytics_dashboard, name='ai_growth_analytics'),
    path('ai/medical/<int:child_id>/', ai_views.medical_document_ai, name='ai_medical_document_ai'),
    path('ai/insights/<int:child_id>/', ai_views.ai_insights_overview, name='ai_insights_overview'),
    path('ai/health-score/<int:child_id>/', ai_views.ai_health_score_dashboard, name='ai_health_score_dashboard'),
    path('ai/predictive/<int:child_id>/', ai_views.ai_predictive_insights, name='ai_predictive_insights'),
    
    # AI Vaccination Analysis URLs
    path('ai/vaccination/risk/<int:child_id>/', ai_views.ai_vaccination_risk_analysis, name='ai_vaccination_risk_analysis'),
    path('ai/vaccination/schedule/<int:child_id>/', ai_views.ai_predict_vaccination_schedule, name='ai_predict_vaccination_schedule'),
    
    # AI Growth Analysis URLs
    path('ai/growth/trends/<int:child_id>/', ai_views.ai_growth_trend_analysis, name='ai_growth_trend_analysis'),
    path('ai/growth/chart-data/<int:child_id>/', ai_views.ai_growth_chart_data, name='ai_growth_chart_data'),
    
    # AI Medical Document URLs
    path('ai/medical/upload/<int:child_id>/', ai_views.ai_medical_document_upload, name='ai_medical_document_upload'),
    
    # AI API Endpoints
    path('api/analyze-document/', ai_views.analyze_medical_document, name='api_analyze_medical_document'),
    path('api/classify-document/', ai_views.classify_medical_document, name='api_classify_medical_document'),
]
