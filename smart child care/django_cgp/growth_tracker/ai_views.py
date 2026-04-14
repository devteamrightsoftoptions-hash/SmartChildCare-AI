from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .models import Child, AgeBasedVaccineSchedule, ChildVaccinationRecord, VaccinationAlert, GrowthRecord, MedicalReport
from .enhanced_ai_services import VaccinationRiskAI
from .growth_analytics_ai import GrowthChartsAnalyticsAI
from .medical_nlp_ai import MedicalNLPProcessor
import json
from datetime import timedelta


@login_required
def vaccination_ai_dashboard(request, child_id):
    """AI-powered vaccination dashboard with risk prediction and personalization"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    # Initialize AI services
    vaccination_ai = VaccinationRiskAI()
    
    # Generate AI predictions and personalized schedule
    risk_prediction = vaccination_ai.predict_missed_vaccination_risk(child)
    personalized_schedule = vaccination_ai.generate_personalized_schedule(child)
    
    # Get current vaccination status
    vaccination_records = ChildVaccinationRecord.objects.filter(child=child).order_by('scheduled_date')
    upcoming_vaccinations = vaccination_records.filter(status='due')
    overdue_vaccinations = vaccination_records.filter(status='overdue')
    
    context = {
        'child': child,
        'risk_prediction': risk_prediction,
        'personalized_schedule': personalized_schedule,
        'vaccinations': vaccination_records,
        'upcoming_vaccinations': upcoming_vaccinations,
        'overdue_vaccinations': overdue_vaccinations,
        'page_title': f'AI Vaccination Dashboard - {child.child_name}'
    }
    
    return render(request, 'ai/vaccination_dashboard.html', context)


@login_required
def growth_analytics_dashboard(request, child_id):
    """AI-powered growth analytics dashboard with WHO comparison"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    # Initialize AI services
    growth_ai = GrowthChartsAnalyticsAI()
    
    # Generate comprehensive growth analysis
    growth_analysis = growth_ai.generate_growth_analysis(child)
    
    # Get growth records
    growth_records = GrowthRecord.objects.filter(child=child).order_by('record_date')
    
    context = {
        'child': child,
        'growth_analysis': growth_analysis,
        'growth_records': growth_records,
        'page_title': f'Growth Analytics - {child.child_name}'
    }
    
    return render(request, 'ai/growth_analytics.html', context)


@login_required
def medical_document_ai(request, child_id):
    """AI-powered medical document analysis and classification"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    # Initialize AI services
    medical_nlp = MedicalNLPProcessor()
    
    # Get medical reports
    medical_reports = MedicalReport.objects.filter(child=child).order_by('-report_date')
    
    context = {
        'child': child,
        'medical_reports': medical_reports,
        'page_title': f'Medical AI Analysis - {child.child_name}'
    }
    
    return render(request, 'ai/medical_document_ai.html', context)


@require_POST
@csrf_exempt
def analyze_medical_document(request):
    """API endpoint for medical document analysis"""
    try:
        data = json.loads(request.body)
        document_text = data.get('document_text', '')
        document_type = data.get('document_type', 'general')
        
        # Initialize NLP processor
        medical_nlp = MedicalNLPProcessor()
        
        # Analyze document
        analysis = medical_nlp.analyze_medical_document(document_text, document_type)
        
        # Generate summary
        summary = medical_nlp.generate_medical_summary(analysis)
        
        return JsonResponse({
            'status': 'success',
            'analysis': analysis,
            'summary': summary
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=400)


@require_POST
@csrf_exempt
def classify_medical_document(request):
    """API endpoint for medical document classification"""
    try:
        data = json.loads(request.body)
        document_text = data.get('document_text', '')
        
        # Initialize NLP processor
        medical_nlp = MedicalNLPProcessor()
        
        # Classify document
        classification = medical_nlp.classify_medical_document(document_text)
        
        return JsonResponse({
            'status': 'success',
            'classification': classification
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=400)


@login_required
def ai_insights_overview(request, child_id):
    """Comprehensive AI insights overview for a child"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    # Initialize all AI services
    vaccination_ai = VaccinationRiskAI()
    growth_ai = GrowthChartsAnalyticsAI()
    medical_nlp = MedicalNLPProcessor()
    
    # Generate comprehensive insights
    vaccination_insights = vaccination_ai.predict_missed_vaccination_risk(child)
    growth_insights = growth_ai.generate_growth_analysis(child)
    
    # Calculate overall AI score
    overall_score = calculate_overall_ai_score(vaccination_insights, growth_insights)
    
    # Generate AI recommendations
    ai_recommendations = generate_comprehensive_recommendations(
        vaccination_insights, growth_insights, child
    )
    
    context = {
        'child': child,
        'vaccination_insights': vaccination_insights,
        'growth_insights': growth_insights,
        'overall_score': overall_score,
        'ai_recommendations': ai_recommendations,
        'page_title': f'AI Insights - {child.child_name}'
    }
    
    return render(request, 'ai/ai_insights_overview.html', context)


def calculate_overall_ai_score(vaccination_insights, growth_insights):
    """Calculate overall AI health score"""
    scores = []
    
    # Vaccination score (inverse of risk score)
    if vaccination_insights:
        vaccination_score = 1.0 - vaccination_insights.get('risk_score', 0.5)
        scores.append(vaccination_score)
    
    # Growth score based on risk level
    if growth_insights:
        growth_risk_score = growth_insights.get('risk_assessment', {}).get('risk_score', 0.5)
        growth_score = 1.0 - growth_risk_score
        scores.append(growth_score)
    
    # Calculate average
    if scores:
        overall_score = sum(scores) / len(scores)
    else:
        overall_score = 0.5  # Neutral score
    
    return {
        'score': round(overall_score * 100, 1),
        'grade': get_score_grade(overall_score),
        'color': get_score_color(overall_score)
    }


def get_score_grade(score):
    """Get grade based on score"""
    if score >= 0.9:
        return 'Excellent'
    elif score >= 0.8:
        return 'Very Good'
    elif score >= 0.7:
        return 'Good'
    elif score >= 0.6:
        return 'Fair'
    elif score >= 0.5:
        return 'Below Average'
    else:
        return 'Needs Attention'


def get_score_color(score):
    """Get color based on score"""
    if score >= 0.8:
        return '#28a745'  # Green
    elif score >= 0.6:
        return '#ffc107'  # Yellow
    else:
        return '#dc3545'  # Red


def generate_comprehensive_recommendations(vaccination_insights, growth_insights, child):
    """Generate comprehensive AI recommendations"""
    recommendations = []
    
    # Vaccination recommendations
    if vaccination_insights:
        vaccination_recommendations = vaccination_insights.get('recommendations', [])
        recommendations.extend([{
            'category': 'Vaccination',
            'priority': 'high' if vaccination_insights.get('risk_score', 0) > 0.6 else 'medium',
            'text': rec
        } for rec in vaccination_recommendations[:3]])
    
    # Growth recommendations
    if growth_insights:
        growth_recommendations = growth_insights.get('recommendations', [])
        recommendations.extend([{
            'category': 'Growth',
            'priority': 'high' if growth_insights.get('risk_assessment', {}).get('risk_score', 0) > 0.6 else 'medium',
            'text': rec
        } for rec in growth_recommendations[:3]])
    
    # Sort by priority
    priority_order = {'high': 0, 'medium': 1, 'low': 2}
    recommendations.sort(key=lambda x: priority_order.get(x['priority'], 3))
    
    return recommendations[:5]  # Return top 5 recommendations


@login_required
def ai_vaccination_risk_analysis(request, child_id):
    """Detailed vaccination risk analysis"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    vaccination_ai = VaccinationRiskAI()
    risk_analysis = vaccination_ai.predict_missed_vaccination_risk(child)
    
    # Get historical data for visualization
    vaccination_records = ChildVaccinationRecord.objects.filter(child=child).order_by('scheduled_date')
    vaccination_history = []
    
    for vaccination_record in vaccination_records:
        vaccination_history.append({
            'vaccine_name': vaccination_record.vaccine_schedule.vaccine_name,
            'scheduled_date': vaccination_record.scheduled_date.strftime('%Y-%m-%d'),
            'administered_date': vaccination_record.administered_date.strftime('%Y-%m-%d') if vaccination_record.administered_date else None,
            'administered': vaccination_record.status == 'administered',
            'delay_days': (vaccination_record.administered_date - vaccination_record.scheduled_date).days if vaccination_record.administered_date and vaccination_record.administered_date > vaccination_record.scheduled_date else 0
        })
    
    context = {
        'child': child,
        'risk_analysis': risk_analysis,
        'vaccination_history': vaccination_history,
        'page_title': f'Vaccination Risk Analysis - {child.child_name}'
    }
    
    return render(request, 'ai/vaccination_risk_analysis.html', context)


@login_required
def ai_growth_chart_data(request, child_id):
    """API endpoint for growth chart data"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    growth_ai = GrowthChartsAnalyticsAI()
    chart_data = growth_ai._prepare_chart_data(
        growth_ai.generate_growth_analysis(child).get('measurements', []),
        child
    )
    
    return JsonResponse({
        'status': 'success',
        'chart_data': chart_data
    })


@login_required
def ai_predict_vaccination_schedule(request, child_id):
    """API endpoint for AI vaccination schedule prediction"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    vaccination_ai = VaccinationRiskAI()
    personalized_schedule = vaccination_ai.generate_personalized_schedule(child)
    
    return JsonResponse({
        'status': 'success',
        'schedule': personalized_schedule
    })


@login_required
def ai_growth_trend_analysis(request, child_id):
    """Detailed growth trend analysis"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    growth_ai = GrowthChartsAnalyticsAI()
    growth_analysis = growth_ai.generate_growth_analysis(child)
    
    context = {
        'child': child,
        'growth_analysis': growth_analysis,
        'page_title': f'Growth Trend Analysis - {child.child_name}'
    }
    
    return render(request, 'ai/growth_trend_analysis.html', context)


@login_required
def ai_medical_document_upload(request, child_id):
    """Handle medical document upload and AI analysis"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    if request.method == 'POST':
        # Handle file upload
        uploaded_file = request.FILES.get('medical_document')
        document_text = request.POST.get('document_text', '')
        
        if uploaded_file:
            try:
                # Read file content
                document_text = uploaded_file.read().decode('utf-8')
            except Exception as e:
                messages.error(request, f'Error reading file: {e}')
                return redirect('ai_medical_document_upload', child_id=child_id)
        
        if document_text:
            # Analyze document
            medical_nlp = MedicalNLPProcessor()
            analysis = medical_nlp.analyze_medical_document(document_text)
            
            # Save analysis results
            # You might want to save this to a model or session
            
            context = {
                'child': child,
                'analysis': analysis,
                'document_text': document_text,
                'page_title': f'Document Analysis - {child.child_name}'
            }
            
            return render(request, 'ai/document_analysis_result.html', context)
        else:
            messages.error(request, 'Please provide document text or upload a file')
    
    context = {
        'child': child,
        'page_title': f'Upload Medical Document - {child.child_name}'
    }
    
    return render(request, 'ai/medical_document_upload.html', context)


@login_required
def ai_health_score_dashboard(request, child_id):
    """AI health score dashboard with comprehensive metrics"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    # Initialize AI services
    vaccination_ai = VaccinationRiskAI()
    growth_ai = GrowthChartsAnalyticsAI()
    
    # Generate insights
    vaccination_insights = vaccination_ai.predict_missed_vaccination_risk(child)
    growth_insights = growth_ai.generate_growth_analysis(child)
    
    # Calculate detailed scores
    vaccination_score = {
        'score': round((1.0 - vaccination_insights.get('risk_score', 0.5)) * 100, 1),
        'factors': {
            'compliance': vaccination_insights.get('risk_factors', {}).get('compliance_factor', 0.5) * 100,
            'parent_behavior': vaccination_insights.get('risk_factors', {}).get('parent_behavior_factor', 0.5) * 100,
            'delay_patterns': (1.0 - vaccination_insights.get('risk_factors', {}).get('delay_pattern_factor', 0.5)) * 100
        }
    }
    
    growth_score = {
        'score': round((1.0 - growth_insights.get('risk_assessment', {}).get('risk_score', 0.5)) * 100, 1),
        'factors': {
            'current_status': (1.0 - growth_insights.get('risk_assessment', {}).get('risk_score', 0.5)) * 100,
            'trend_stability': 0.8 * 100,  # Would calculate from actual trends
            'percentile_consistency': 0.7 * 100  # Would calculate from actual data
        }
    }
    
    # Overall health score
    overall_score = calculate_overall_ai_score(vaccination_insights, growth_insights)
    
    context = {
        'child': child,
        'vaccination_score': vaccination_score,
        'growth_score': growth_score,
        'overall_score': overall_score,
        'vaccination_insights': vaccination_insights,
        'growth_insights': growth_insights,
        'page_title': f'AI Health Score - {child.child_name}'
    }
    
    return render(request, 'ai/health_score_dashboard.html', context)


@login_required
def ai_predictive_insights(request, child_id):
    """AI predictive insights and future health projections"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    # Initialize AI services
    vaccination_ai = VaccinationRiskAI()
    growth_ai = GrowthChartsAnalyticsAI()
    
    # Generate predictions
    vaccination_predictions = vaccination_ai.predict_missed_vaccination_risk(child)
    growth_predictions = growth_ai.generate_growth_analysis(child)
    
    # Extract predictive insights
    predictive_insights = {
        'vaccination': {
            'next_6_months_risk': vaccination_predictions.get('risk_score', 0.5),
            'likely_missed_vaccinations': vaccination_predictions.get('predictions', []),
            'recommended_actions': vaccination_predictions.get('recommendations', [])
        },
        'growth': {
            'trend_projection': growth_predictions.get('trend_analysis', {}),
            'risk_trajectory': growth_predictions.get('risk_assessment', {}),
            'monitoring_needs': growth_predictions.get('next_actions', [])
        }
    }
    
    context = {
        'child': child,
        'predictive_insights': predictive_insights,
        'page_title': f'AI Predictive Insights - {child.child_name}'
    }
    
    return render(request, 'ai/predictive_insights.html', context)
