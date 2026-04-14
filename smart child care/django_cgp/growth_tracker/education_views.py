from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models
from .models import EducationalResource

CONTENT_TYPE_CTA_LABELS = {
    'article': 'Read Article',
    'video': 'Get Video',
    'book': 'Get PDF',
    'website': 'Visit Website',
    'app': 'Open App',
    'course': 'Explore Course',
    'podcast': 'Listen to Podcast',
    'infographic': 'View Infographic',
}
DEFAULT_CTA_LABEL = 'Access Resource'


def _assign_resource_cta_label(resource):
    """Attach a CTA label that matches the resource type."""
    resource.cta_label = CONTENT_TYPE_CTA_LABELS.get(resource.content_type, DEFAULT_CTA_LABEL)
    return resource


def annotate_resources_with_cta(resources):
    """Ensure every resource instance carries a CTA label."""
    for resource in resources:
        _assign_resource_cta_label(resource)
    return resources


# ==================== EDUCATION RESOURCES VIEWS ====================

@login_required
def education_resources(request):
    """Display educational resources with filtering options"""
    resources = EducationalResource.objects.filter(is_active=True)
    
    # Get filter parameters
    category_filter = request.GET.get('category')
    age_filter = request.GET.get('age_group')
    content_type_filter = request.GET.get('content_type')
    search_query = request.GET.get('search')
    
    # Apply filters
    if category_filter:
        resources = resources.filter(category=category_filter)
    if age_filter:
        resources = resources.filter(age_group=age_filter)
    if content_type_filter:
        resources = resources.filter(content_type=content_type_filter)
    if search_query:
        resources = resources.filter(
            models.Q(title__icontains=search_query) |
            models.Q(description__icontains=search_query) |
            models.Q(author__icontains=search_query)
        )

    resources = annotate_resources_with_cta(resources)
    
    # Get featured resources
    featured_resources = resources.filter(is_featured=True)[:3]
    
    # Get categories for filter dropdown
    categories = EducationalResource.CATEGORIES
    age_groups = EducationalResource.AGE_GROUPS
    content_types = EducationalResource.CONTENT_TYPES
    
    # Get children and selected child for sidebar (matching dashboard UI)
    children = []
    selected_child = None
    if request.user.is_authenticated:
        from .models import Child
        children = Child.objects.filter(user=request.user).order_by('-id')
        
        selected_child_id = request.GET.get('child')
        if selected_child_id:
            try:
                selected_child = children.get(id=int(selected_child_id))
            except (Child.DoesNotExist, ValueError, TypeError):
                selected_child = children.first()
        else:
            selected_child = children.first()

    context = {
        'resources': resources,
        'featured_resources': featured_resources,
        'categories': categories,
        'age_groups': age_groups,
        'content_types': content_types,
        'selected_category': category_filter,
        'selected_age_group': age_filter,
        'selected_content_type': content_type_filter,
        'search_query': search_query or '',
        'children': children,
        'selected_child': selected_child,
        'name': request.user.first_name or request.user.username,
    }
    
    return render(request, 'education/resources.html', context)


@login_required
def education_resource_detail(request, resource_id):
    """Display detailed view of an educational resource"""
    resource = get_object_or_404(EducationalResource, id=resource_id, is_active=True)
    _assign_resource_cta_label(resource)
    
    # Get related resources (same category, different age groups)
    related_resources = EducationalResource.objects.filter(
        category=resource.category,
        age_group=resource.age_group,
        is_active=True
    ).exclude(id=resource.id)[:4]
    
    # Get children and selected child for sidebar (matching dashboard UI)
    children = []
    selected_child = None
    if request.user.is_authenticated:
        from .models import Child
        children = Child.objects.filter(user=request.user).order_by('-id')
        
        selected_child_id = request.GET.get('child')
        if selected_child_id:
            try:
                selected_child = children.get(id=int(selected_child_id))
            except (Child.DoesNotExist, ValueError, TypeError):
                selected_child = children.first()
        else:
            selected_child = children.first()

    context = {
        'resource': resource,
        'related_resources': related_resources,
        'children': children,
        'selected_child': selected_child,
        'name': request.user.first_name or request.user.username,
    }
    
    return render(request, 'education/resource_detail.html', context)


@login_required
def add_education_resource(request):
    """Add a new educational resource (admin only)"""
    if not request.user.is_superuser:
        messages.error(request, "You don't have permission to add resources.")
        return redirect('education_resources')
    
    if request.method == 'POST':
        form = EducationalResourceForm(request.POST, request.FILES)
        if form.is_valid():
            resource = form.save()
            messages.success(request, f"Resource '{resource.title}' added successfully!")
            return redirect('education_resources')
    else:
        form = EducationalResourceForm()
    
    return render(request, 'education/add_resource.html', {'form': form})


@login_required
def edit_education_resource(request, resource_id):
    """Edit an educational resource (admin only)"""
    if not request.user.is_superuser:
        messages.error(request, "You don't have permission to edit resources.")
        return redirect('education_resources')
    
    resource = get_object_or_404(EducationalResource, id=resource_id)
    
    if request.method == 'POST':
        form = EducationalResourceForm(request.POST, request.FILES, instance=resource)
        if form.is_valid():
            resource = form.save()
            messages.success(request, f"Resource '{resource.title}' updated successfully!")
            return redirect('education_resources')
    else:
        form = EducationalResourceForm(instance=resource)
    
    return render(request, 'education/edit_resource.html', {'form': form, 'resource': resource})


@login_required
def delete_education_resource(request, resource_id):
    """Delete an educational resource (admin only)"""
    if not request.user.is_superuser:
        messages.error(request, "You don't have permission to delete resources.")
        return redirect('education_resources')
    
    resource = get_object_or_404(EducationalResource, id=resource_id)
    
    if request.method == 'POST':
        title = resource.title
        resource.delete()
        messages.success(request, f"Resource '{title}' deleted successfully!")
        return redirect('education_resources')
    
    return render(request, 'education/delete_resource.html', {'resource': resource})
