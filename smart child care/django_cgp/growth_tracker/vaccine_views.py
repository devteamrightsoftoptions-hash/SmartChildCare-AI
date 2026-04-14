from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from .models import Child, AgeBasedVaccineSchedule, ChildVaccinationRecord, VaccinationAlert
from .vaccine_service import VaccineService


@login_required
def age_based_vaccine_schedule(request, child_id):
    """Age-based vaccination schedule with automatic tracking"""
    if request.user.is_superuser:
        child = get_object_or_404(Child, id=child_id)
    else:
        child = get_object_or_404(Child, id=child_id, user=request.user)
    
    # Generate/update vaccination records for this child
    VaccineService.generate_child_vaccine_records(child)
    VaccineService.update_vaccine_status(child, upcoming_days=10)
    
    # Get vaccination records
    records = ChildVaccinationRecord.objects.filter(child=child).order_by('scheduled_date')
    
    # Get vaccine summary
    summary = VaccineService.get_vaccine_summary(child)
    
    # Get overdue and upcoming vaccines
    overdue_vaccines = VaccineService.get_overdue_vaccines(child)
    upcoming_vaccines = VaccineService.get_upcoming_vaccines(child)
    
    # Get alerts
    alerts = VaccinationAlert.objects.filter(
        child=child,
        is_resolved=False
    ).order_by('-alert_date')[:5]
    
    # Generate chart data
    chart_data = VaccineService.generate_vaccine_chart_data(child)
    
    context = {
        'child': child,
        'vaccination_records': records,
        'summary': summary,
        'overdue_vaccines': overdue_vaccines,
        'upcoming_vaccines': upcoming_vaccines,
        'alerts': alerts,
        'chart_data': chart_data,
        'today': timezone.now().date(),
    }
    
    return render(request, 'age_based_vaccine_schedule.html', context)


@login_required
def mark_vaccine_administered(request, record_id):
    """Mark a vaccine as administered"""
    record = get_object_or_404(ChildVaccinationRecord, id=record_id)
    
    # Ensure user owns this record
    if record.child.user != request.user:
        messages.error(request, "You don't have permission to access this record.")
        return redirect('dashboard')

    today = timezone.now().date()
    was_administered = record.status == 'administered'

    if not was_administered and record.scheduled_date > today:
        messages.error(
            request,
            f"This vaccine is scheduled for {record.scheduled_date.strftime('%b %d, %Y')} and cannot be marked as administered yet.",
        )
        return redirect('vaccination_schedule', cid=record.child.id)
    
    if request.method == 'POST':
        administered_date = request.POST.get('administered_date')
        administered_by = request.POST.get('administered_by')
        batch_number = request.POST.get('batch_number')
        notes = request.POST.get('notes')
        
        # Convert date string to date object
        if administered_date:
            from datetime import datetime
            administered_date = datetime.strptime(administered_date, '%Y-%m-%d').date()
        else:
            administered_date = timezone.now().date()
        
        # Validate that administered date is not in the future or before birth
        if administered_date > today:
            messages.error(request, "Cannot mark a vaccine as administered with a future date. Please select today's date or a past date.")
            context = {
                'record': record,
                'child': record.child,
                'administered_date': administered_date,
                'administered_by': administered_by,
                'batch_number': batch_number,
                'notes': notes,
            }
            return render(request, 'mark_vaccine_administered.html', context)
            
        if administered_date < record.child.dob:
            messages.error(request, "Cannot mark a vaccine as administered before the child's date of birth.")
            context = {
                'record': record,
                'child': record.child,
                'administered_date': administered_date,
                'administered_by': administered_by,
                'batch_number': batch_number,
                'notes': notes,
            }
            return render(request, 'mark_vaccine_administered.html', context)

        if (not was_administered) and administered_date < record.scheduled_date:
            messages.error(
                request,
                f"Cannot mark this vaccine as administered before its scheduled date ({record.scheduled_date.strftime('%b %d, %Y')}).",
            )
            context = {
                'record': record,
                'child': record.child,
                'administered_date': administered_date,
                'administered_by': administered_by,
                'batch_number': batch_number,
                'notes': notes,
            }
            return render(request, 'mark_vaccine_administered.html', context)
        
        # Mark as administered
        next_record = VaccineService.mark_vaccine_administered(
            record, administered_date, administered_by, batch_number, notes
        )
        
        messages.success(request, f"{record.vaccine_schedule.vaccine_name} marked as administered.")
        
        if next_record:
            messages.info(request, f"Next dose scheduled: {next_record.vaccine_schedule.vaccine_name}")
        
        return redirect('vaccination_schedule', cid=record.child.id)
    
    context = {
        'record': record,
        'child': record.child,
    }
    
    return render(request, 'mark_vaccine_administered.html', context)


@login_required
def vaccine_alerts(request, child_id):
    """View all vaccine alerts for a child"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    alerts = VaccinationAlert.objects.filter(
        child=child
    ).order_by('-alert_date')
    
    # Filter by status if specified
    status_filter = request.GET.get('status')
    if status_filter:
        if status_filter == 'unread':
            alerts = alerts.filter(is_read=False)
        elif status_filter == 'resolved':
            alerts = alerts.filter(is_resolved=True)
        elif status_filter == 'active':
            alerts = alerts.filter(is_resolved=False)
    
    context = {
        'child': child,
        'alerts': alerts,
        'status_filter': status_filter,
    }
    
    return render(request, 'vaccine_alerts.html', context)


@login_required
def mark_alert_read(request, alert_id):
    """Mark an alert as read"""
    alert = get_object_or_404(VaccinationAlert, id=alert_id)
    
    # Ensure user owns this alert
    if alert.child.user != request.user:
        return JsonResponse({'status': 'error', 'message': 'Permission denied'})
    
    alert.is_read = True
    alert.save()
    
    return JsonResponse({'status': 'success'})


@login_required
def resolve_alert(request, alert_id):
    """Resolve an alert"""
    alert = get_object_or_404(VaccinationAlert, id=alert_id)
    
    # Ensure user owns this alert
    if alert.child.user != request.user:
        messages.error(request, "You don't have permission to access this alert.")
        return redirect('dashboard')
    
    alert.is_resolved = True
    alert.resolved_date = timezone.now()
    alert.save()
    
    messages.success(request, "Alert resolved successfully.")
    
    return redirect('vaccine_alerts', child_id=alert.child.id)


@login_required
def vaccine_timeline(request, child_id):
    """Interactive vaccine timeline view"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    # Generate/update vaccination records
    VaccineService.generate_child_vaccine_records(child)
    VaccineService.update_vaccine_status(child, upcoming_days=10)
    
    # Get all records for timeline
    records = ChildVaccinationRecord.objects.filter(child=child).order_by('scheduled_date')
    
    # Group records by age groups
    timeline_data = {}
    for record in records:
        age_group = record.vaccine_schedule.age_description
        if age_group not in timeline_data:
            timeline_data[age_group] = []
        
        timeline_data[age_group].append({
            'id': record.id,
            'vaccine_name': record.vaccine_schedule.vaccine_name,
            'vaccine_type': record.vaccine_schedule.get_vaccine_type_display(),
            'scheduled_date': record.scheduled_date,
            'administered_date': record.administered_date,
            'status': record.status,
            'description': record.vaccine_schedule.description,
            'is_booster': record.vaccine_schedule.is_booster,
            'dose_number': record.vaccine_schedule.dose_number,
        })
    
    context = {
        'child': child,
        'timeline_data': timeline_data,
        'summary': VaccineService.get_vaccine_summary(child),
    }
    
    return render(request, 'vaccine_timeline.html', context)


@login_required
def update_all_vaccines(request, child_id):
    """Update all vaccination records for a child (manual trigger)"""
    child = get_object_or_404(Child, id=child_id, user=request.user)
    
    # Generate and update records
    new_records = VaccineService.generate_child_vaccine_records(child)
    VaccineService.update_vaccine_status(child, upcoming_days=10)
    
    messages.success(request, f"Vaccination records updated. {len(new_records)} new records created.")
    
    return redirect('age_based_vaccine_schedule', child_id=child.id)
