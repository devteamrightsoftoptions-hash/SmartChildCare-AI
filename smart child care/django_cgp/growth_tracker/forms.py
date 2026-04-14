from django import forms
from django.contrib.auth.models import User
from .models import Child, GrowthRecord, EducationalResource, AgeBasedVaccineSchedule, ChildVaccinationRecord, VaccinationAlert, DoctorVisit, MedicalReport, NutritionPlan, DailyNutritionIntake, AllergyProfile, NutritionGoal, DigitalPrescription, MedicationAdherence, LabResult, EmergencyContact, HealthAlert


class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    
    class Meta:
        model = User
        fields = ['first_name', 'email']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].label = 'Name'
        self.fields['email'].label = 'Email'
    
    def clean_email(self):
        email = self.cleaned_data.get('email').lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already registered.")
        return email
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        
        return cleaned_data


class ChildForm(forms.ModelForm):
    dob = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    measurement_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    birth_height = forms.DecimalField(required=False, max_digits=5, decimal_places=2)
    birth_weight = forms.DecimalField(required=False, max_digits=5, decimal_places=2)
    current_height = forms.DecimalField(required=False, max_digits=5, decimal_places=2)
    current_weight = forms.DecimalField(required=False, max_digits=5, decimal_places=2)
    
    class Meta:
        model = Child
        fields = ['mother_name', 'father_name', 'guardian_name', 'guardian_contact', 
                 'child_name', 'gender', 'dob', 'birth_city', 'birth_district', 'birth_country',
                 'measurement_date', 'blood_group', 'birth_weight', 'birth_height', 'current_height', 
                 'current_weight', 'known_allergies', 'medical_conditions', 
                 'disabilities', 'additional_info']
        widgets = {
            'gender': forms.Select(choices=Child.GENDER_CHOICES),
            'blood_group': forms.Select(choices=Child.BLOOD_GROUP_CHOICES),
            'birth_city': forms.TextInput(attrs={'placeholder': 'Enter city name'}),
            'birth_district': forms.TextInput(attrs={'placeholder': 'Enter district name'}),
            'birth_country': forms.TextInput(attrs={'placeholder': 'Enter country name'}),
            'known_allergies': forms.Textarea(attrs={'rows': 3, 'placeholder': 'List any known allergies (e.g., peanuts, dairy, etc.)'}),
            'medical_conditions': forms.Textarea(attrs={'rows': 3, 'placeholder': 'List any existing medical conditions'}),
            'disabilities': forms.Textarea(attrs={'rows': 3, 'placeholder': 'List any disabilities or special needs'}),
            'additional_info': forms.Textarea(attrs={'rows': 4}),
            'guardian_contact': forms.TextInput(attrs={'placeholder': 'Phone number'}),
        }


class GrowthRecordForm(forms.ModelForm):
    record_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = GrowthRecord
        fields = ['record_date', 'height', 'weight', 'note']
        widgets = {
            'note': forms.Textarea(attrs={'rows': 3}),
        }


class EducationalResourceForm(forms.ModelForm):
    class Meta:
        model = EducationalResource
        fields = ['title', 'description', 'category', 'content_type', 'age_group', 
                 'url', 'file_path', 'author', 'source', 'reading_time', 
                 'is_featured', 'is_active']
        widgets = {
            'category': forms.Select(choices=EducationalResource.CATEGORIES),
            'content_type': forms.Select(choices=EducationalResource.CONTENT_TYPES),
            'age_group': forms.Select(choices=EducationalResource.AGE_GROUPS),
            'description': forms.Textarea(attrs={'rows': 4}),
            'reading_time': forms.NumberInput(attrs={'min': 1, 'max': 300}),
            'file_path': forms.ClearableFileInput()
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].widget.attrs.update({'placeholder': 'Enter resource title'})
        self.fields['description'].widget.attrs.update({'placeholder': 'Provide a detailed description of the resource'})
        self.fields['url'].widget.attrs.update({'placeholder': 'https://example.com/resource'})
        self.fields['author'].widget.attrs.update({'placeholder': 'Author name'})
        self.fields['source'].widget.attrs.update({'placeholder': 'Source organization or website'})


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'email', 'is_superuser']
        widgets = {
            'is_superuser': forms.Select(choices=[(False, 'User'), (True, 'Admin')]),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].label = 'Name'
        self.fields['is_superuser'].label = 'Role'


class DoctorVisitForm(forms.ModelForm):
    visit_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = DoctorVisit
        fields = ['visit_date', 'doctor_name', 'hospital_clinic', 'visit_type', 
                 'symptoms', 'diagnosis', 'treatment', 'notes']
        widgets = {
            'visit_type': forms.Select(choices=DoctorVisit.VISIT_TYPES),
            'symptoms': forms.Textarea(attrs={'rows': 3}),
            'diagnosis': forms.Textarea(attrs={'rows': 3}),
            'treatment': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


class MedicalReportForm(forms.ModelForm):
    report_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = MedicalReport
        fields = ['report_date', 'report_type', 'title', 'description', 
                 'file_path', 'doctor_name']
        widgets = {
            'report_type': forms.Select(choices=MedicalReport.REPORT_TYPES),
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class NutritionPlanForm(forms.ModelForm):
    plan_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = NutritionPlan
        fields = ['meal_type', 'food_items', 'calories', 'protein', 'carbs', 'fat', 'fiber', 'plan_date']
        widgets = {
            'meal_type': forms.Select(choices=NutritionPlan.MEAL_TYPES),
            'food_items': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Enter food items as JSON'}),
        }


class DailyNutritionIntakeForm(forms.ModelForm):
    intake_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = DailyNutritionIntake
        fields = ['intake_date', 'calories', 'protein', 'carbs', 'fat', 'fiber', 
                 'calcium', 'iron', 'vitamin_a', 'vitamin_c', 'water_ml', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


class AllergyProfileForm(forms.ModelForm):
    diagnosed_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = AllergyProfile
        fields = ['allergen', 'severity', 'symptoms', 'diagnosed_date', 'notes', 'is_active']
        widgets = {
            'allergen': forms.Select(choices=AllergyProfile.ALLERGY_TYPES),
            'severity': forms.Select(choices=AllergyProfile.SEVERITY_LEVELS),
            'symptoms': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }


class NutritionGoalForm(forms.ModelForm):
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = NutritionGoal
        fields = ['goal_type', 'target_calories', 'target_protein', 'target_duration_weeks', 
                 'start_date', 'end_date', 'is_active', 'progress_notes']
        widgets = {
            'goal_type': forms.Select(choices=NutritionGoal.GOAL_TYPES),
            'progress_notes': forms.Textarea(attrs={'rows': 3}),
        }


class DigitalPrescriptionForm(forms.ModelForm):
    prescription_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    valid_until = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = DigitalPrescription
        fields = ['doctor_name', 'prescription_date', 'valid_until', 'medications', 
                 'instructions', 'status', 'notes']
        widgets = {
            'status': forms.Select(choices=DigitalPrescription.PRESCRIPTION_STATUS),
            'instructions': forms.Textarea(attrs={'rows': 4}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }


class MedicationAdherenceForm(forms.ModelForm):
    scheduled_time = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}))
    taken_time = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}), required=False)
    adherence_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = MedicationAdherence
        fields = ['medication_name', 'scheduled_time', 'taken_time', 'status', 'dose', 'notes', 'adherence_date']
        widgets = {
            'status': forms.Select(choices=MedicationAdherence.ADHERENCE_STATUS),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }


class LabResultForm(forms.ModelForm):
    test_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = LabResult
        fields = ['test_name', 'test_date', 'lab_name', 'result_values', 'normal_range', 
                 'status', 'doctor_notes', 'report_file']
        widgets = {
            'status': forms.Select(choices=LabResult.RESULT_STATUS),
            'doctor_notes': forms.Textarea(attrs={'rows': 3}),
        }


class EmergencyContactForm(forms.ModelForm):
    class Meta:
        model = EmergencyContact
        fields = ['name', 'relationship', 'phone_primary', 'phone_secondary', 
                 'email', 'address', 'is_primary', 'is_emergency']
        widgets = {
            'relationship': forms.Select(choices=EmergencyContact.RELATIONSHIP_CHOICES),
            'address': forms.Textarea(attrs={'rows': 2}),
        }


class HealthAlertForm(forms.ModelForm):
    alert_date = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}))
    
    class Meta:
        model = HealthAlert
        fields = ['alert_type', 'priority', 'title', 'message', 'alert_date', 'is_read', 'is_resolved']
        widgets = {
            'alert_type': forms.Select(choices=HealthAlert.ALERT_TYPES),
            'priority': forms.Select(choices=HealthAlert.ALERT_PRIORITY),
            'message': forms.Textarea(attrs={'rows': 4}),
        }
