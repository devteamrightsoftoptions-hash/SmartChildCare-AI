from django.contrib import admin
from .models import Child, GrowthRecord, MilestoneQuestion, MilestoneRecord, EducationalResource


@admin.register(EducationalResource)
class EducationalResourceAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'age_group', 'content_type', 'is_featured', 'is_active', 'created_at']
    list_filter = ['category', 'age_group', 'content_type', 'is_featured', 'is_active', 'created_at']
    search_fields = ['title', 'description', 'author', 'source']
    list_editable = ['is_featured', 'is_active']
    ordering = ['-is_featured', 'category', 'title']


@admin.register(MilestoneQuestion)
class MilestoneQuestionAdmin(admin.ModelAdmin):
    list_display = ['question', 'age_group']
    list_filter = ['age_group']
    search_fields = ['question']


@admin.register(Child)
class ChildAdmin(admin.ModelAdmin):
    list_display = ['child_name', 'gender', 'dob', 'user']
    list_filter = ['gender', 'created_at']
    search_fields = ['child_name', 'mother_name']
    date_hierarchy = 'dob'


@admin.register(GrowthRecord)
class GrowthRecordAdmin(admin.ModelAdmin):
    list_display = ['child', 'record_date', 'height', 'weight']
    list_filter = ['record_date']
    date_hierarchy = 'record_date'


@admin.register(MilestoneRecord)
class MilestoneRecordAdmin(admin.ModelAdmin):
    list_display = ['child', 'question', 'status', 'record_date']
    list_filter = ['status', 'age_group', 'record_date']
