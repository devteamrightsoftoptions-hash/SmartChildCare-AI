from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.conf import settings
from datetime import date


class Child(models.Model):
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
    ]
    
    BLOOD_GROUP_CHOICES = [
        ('', 'Unknown'),
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    mother_name = models.CharField(max_length=100)
    father_name = models.CharField(max_length=100, null=True, blank=True)
    guardian_name = models.CharField(max_length=100, null=True, blank=True)
    guardian_contact = models.CharField(max_length=20, null=True, blank=True)
    child_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    dob = models.DateField()
    birth_city = models.CharField(max_length=100, null=True, blank=True)
    birth_district = models.CharField(max_length=100, null=True, blank=True)
    birth_country = models.CharField(max_length=100, null=True, blank=True)
    measurement_date = models.DateField(null=True, blank=True)
    blood_group = models.CharField(max_length=3, choices=BLOOD_GROUP_CHOICES, null=True, blank=True)
    birth_weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    birth_height = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    current_height = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    current_weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    known_allergies = models.TextField(null=True, blank=True)
    medical_conditions = models.TextField(null=True, blank=True)
    disabilities = models.TextField(null=True, blank=True)
    additional_info = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'children'
    
    def __str__(self):
        return f"{self.child_name} ({self.user.username})"
    
    def get_age_in_months(self, on_date=None):
        if on_date is None:
            on_date = date.today()
        years = on_date.year - self.dob.year
        months = on_date.month - self.dob.month
        if on_date.day < self.dob.day:
            months -= 1
        return years * 12 + months
    
    @property
    def get_bmi(self):
        if self.current_height and self.current_weight:
            height_m = float(self.current_height) / 100
            weight_kg = float(self.current_weight)
            if height_m > 0:
                bmi = weight_kg / (height_m * height_m)
                return round(bmi, 2)
        return "N/A"

    def get_age_years_months(self, on_date=None):
        if on_date is None:
            on_date = date.today()
        years = on_date.year - self.dob.year
        months = on_date.month - self.dob.month
        days = on_date.day - self.dob.day
        if days < 0:
            months -= 1
        if months < 0:
            years -= 1
            months += 12
        return years, months


class GrowthRecord(models.Model):
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    record_date = models.DateField()
    height = models.DecimalField(max_digits=6, decimal_places=2)
    weight = models.DecimalField(max_digits=6, decimal_places=2)
    note = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'growth_records'
        ordering = ['record_date']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.record_date}"


class MilestoneQuestion(models.Model):
    CATEGORIES = [
        ('social_emotional', 'Social & Emotional'),
        ('language_communication', 'Language & Communication'),
        ('cognitive_development', 'Cognitive Development'),
        ('physical_development', 'Physical Development'),
    ]
    
    AGE_GROUPS = [
        ('0-1_months', '0-1 Months'),
        ('1-3_months', '1-3 Months'),
        ('3-6_months', '3-6 Months'),
        ('6-12_months', '6-12 Months'),
        ('12-18_months', '12-18 Months'),
        ('18-24_months', '18-24 Months'),
        ('2-3_years', '2-3 Years'),
        ('3-4_years', '3-4 Years'),
        ('4-5_years', '4-5 Years'),
        ('5-6_years', '5-6 Years'),
    ]
    
    category = models.CharField(max_length=50, choices=CATEGORIES, default='social_emotional')
    age_group = models.CharField(max_length=50, choices=AGE_GROUPS)
    question = models.TextField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'milestone_questions'
        ordering = ['age_group', 'category', 'id']
    
    def __str__(self):
        return f"{self.question} ({self.age_group})"


class MilestoneRecord(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('achieved', 'Achieved'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    question = models.ForeignKey(MilestoneQuestion, on_delete=models.CASCADE)
    age_group = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    record_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'milestones_records'
        unique_together = ['child', 'question']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.question.question[:50]}... ({self.status})"


class ParentNote(models.Model):
    """AI-generated personalized notes for parents about their child's development"""
    NOTE_TYPES = [
        ('milestone_insight', 'Milestone Insight'),
        ('developmental_tip', 'Developmental Tip'),
        ('activity_suggestion', 'Activity Suggestion'),
        ('concern_alert', 'Concern Alert'),
        ('encouragement', 'Encouragement'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    milestone_record = models.ForeignKey(MilestoneRecord, on_delete=models.CASCADE, null=True, blank=True)
    note_type = models.CharField(max_length=30, choices=NOTE_TYPES)
    title = models.CharField(max_length=200)
    content = models.TextField()
    priority = models.CharField(max_length=10, choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')], default='medium')
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'parent_notes'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.title}"


class AgeBasedVaccineSchedule(models.Model):
    """Standard vaccine schedule based on child age"""
    VACCINE_TYPES = [
        ('bcg', 'BCG'),
        ('hepatitis_b', 'Hepatitis B'),
        ('dtp', 'DTP'),
        ('polio', 'Polio'),
        ('hib', 'Hib'),
        ('pneumococcal', 'Pneumococcal'),
        ('rotavirus', 'Rotavirus'),
        ('mmr', 'MMR'),
        ('varicella', 'Varicella'),
        ('hepatitis_a', 'Hepatitis A'),
        ('typhoid', 'Typhoid'),
        ('influenza', 'Influenza'),
        ('covid19', 'COVID-19'),
        ('dtp_booster', 'DTP Booster'),
        ('polio_booster', 'Polio Booster'),
        ('mmr_booster', 'MMR Booster'),
    ]
    
    vaccine_name = models.CharField(max_length=100)
    vaccine_type = models.CharField(max_length=20, choices=VACCINE_TYPES)
    age_months = models.PositiveIntegerField(help_text="Age in months when vaccine is due")
    age_description = models.CharField(max_length=50, help_text="Human readable age description (e.g., 'At Birth', '6 Weeks')")
    description = models.TextField(help_text="Vaccine description and purpose")
    is_booster = models.BooleanField(default=False, help_text="Whether this is a booster dose")
    dose_number = models.PositiveIntegerField(default=1, help_text="Dose number for multi-dose vaccines")
    next_dose_after_months = models.PositiveIntegerField(null=True, blank=True, help_text="Months after which next dose is due")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'age_based_vaccine_schedule'
        ordering = ['age_months', 'vaccine_name']
        unique_together = ['vaccine_type', 'age_months', 'dose_number']
    
    def __str__(self):
        return f"{self.vaccine_name} - {self.age_description}"


class ChildVaccinationRecord(models.Model):
    """Track vaccination status for each child based on age-based schedule"""
    STATUS_CHOICES = [
        ('not_due', 'Not Due Yet'),
        ('due', 'Due Now'),
        ('overdue', 'Overdue'),
        ('administered', 'Administered'),
        ('skipped', 'Skipped'),
        ('contraindicated', 'Contraindicated'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    vaccine_schedule = models.ForeignKey(AgeBasedVaccineSchedule, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_due')
    scheduled_date = models.DateField(help_text="Date when vaccine was/is due")
    administered_date = models.DateField(null=True, blank=True)
    administered_by = models.CharField(max_length=100, null=True, blank=True)
    batch_number = models.CharField(max_length=50, null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    adverse_reactions = models.TextField(null=True, blank=True)
    next_due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'child_vaccination_records'
        ordering = ['scheduled_date']
        unique_together = ['child', 'vaccine_schedule']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.vaccine_schedule.vaccine_name} ({self.status})"
    
    def get_age_at_scheduled_date(self):
        """Calculate child's age in months at scheduled date"""
        return self.child.get_age_in_months(self.scheduled_date)
    
    def is_overdue(self):
        """Check if vaccine is overdue"""
        if self.status in ['administered', 'skipped', 'contraindicated']:
            return False
        return self.scheduled_date < timezone.now().date()
    
    def days_overdue(self):
        """Calculate days overdue"""
        if not self.is_overdue():
            return 0
        return (timezone.now().date() - self.scheduled_date).days


class VaccinationAlert(models.Model):
    """Alerts for missed or upcoming vaccines"""
    ALERT_TYPES = [
        ('missed', 'Missed Vaccine'),
        ('upcoming', 'Upcoming Vaccine'),
        ('overdue', 'Overdue Vaccine'),
        ('booster_due', 'Booster Due'),
    ]
    
    PRIORITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    vaccination_record = models.ForeignKey(ChildVaccinationRecord, on_delete=models.CASCADE)
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    priority = models.CharField(max_length=10, choices=PRIORITY_LEVELS)
    title = models.CharField(max_length=200)
    message = models.TextField()
    alert_date = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    is_resolved = models.BooleanField(default=False)
    resolved_date = models.DateTimeField(null=True, blank=True)
    next_reminder_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'vaccination_alerts'
        ordering = ['-alert_date']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.title}"


class DoctorVisit(models.Model):
    VISIT_TYPES = [
        ('routine', 'Routine Checkup'),
        ('emergency', 'Emergency'),
        ('specialist', 'Specialist Consultation'),
        ('vaccination', 'Vaccination'),
        ('followup', 'Follow-up'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    visit_date = models.DateField()
    doctor_name = models.CharField(max_length=100)
    hospital_clinic = models.CharField(max_length=100)
    visit_type = models.CharField(max_length=20, choices=VISIT_TYPES)
    symptoms = models.TextField(null=True, blank=True)
    diagnosis = models.TextField(null=True, blank=True)
    treatment = models.TextField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'doctor_visits'
        ordering = ['-visit_date']
    
    def __str__(self):
        return f"{self.child.child_name} - Dr. {self.doctor_name} ({self.visit_date})"


class MedicalReport(models.Model):
    REPORT_TYPES = [
        ('lab', 'Lab Report'),
        ('xray', 'X-Ray'),
        ('scan', 'CT/MRI Scan'),
        ('prescription', 'Prescription'),
        ('discharge', 'Discharge Summary'),
        ('other', 'Other'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    report_date = models.DateField()
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    file_path = models.FileField(upload_to='medical_reports/%Y/%m/%d/', null=True, blank=True)
    doctor_name = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'medical_reports'
        ordering = ['-report_date']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.title}"




class EducationalResource(models.Model):
    CATEGORIES = [
        ('nutrition', 'Nutrition & Feeding'),
        ('development', 'Child Development'),
        ('health', 'Health & Wellness'),
        ('safety', 'Safety & First Aid'),
        ('sleep', 'Sleep & Rest'),
        ('behavior', 'Behavior & Discipline'),
        ('education', 'Early Learning'),
        ('exercise', 'Physical Activity'),
        ('mental_health', 'Mental Health'),
        ('parenting', 'Parenting Tips'),
    ]
    
    CONTENT_TYPES = [
        ('article', 'Article'),
        ('video', 'Video'),
        ('book', 'Book/PDF'),
        ('website', 'Website'),
        ('app', 'Mobile App'),
        ('course', 'Online Course'),
        ('podcast', 'Podcast'),
        ('infographic', 'Infographic'),
    ]
    
    AGE_GROUPS = [
        ('0-6_months', '0-6 Months'),
        ('6-12_months', '6-12 Months'),
        ('1-2_years', '1-2 Years'),
        ('2-3_years', '2-3 Years'),
        ('3-4_years', '3-4 Years'),
        ('4-5_years', '4-5 Years'),
        ('5-6_years', '5-6 Years'),
        ('all_ages', 'All Ages'),
    ]
    
    title = models.CharField(max_length=255)
    description = models.TextField(default='')
    category = models.CharField(max_length=20, choices=CATEGORIES, default='nutrition')
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES, default='article')
    age_group = models.CharField(max_length=20, choices=AGE_GROUPS, default='all_ages')
    url = models.URLField(max_length=500, null=True, blank=True)
    file_path = models.FileField(upload_to='resources/%Y/%m/%d/', null=True, blank=True)
    author = models.CharField(max_length=100, null=True, blank=True)
    source = models.CharField(max_length=200, null=True, blank=True)
    reading_time = models.PositiveIntegerField(null=True, blank=True, help_text="Estimated reading time in minutes")
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'educational_resources'
        ordering = ['-is_featured', 'category', 'title']
        indexes = [
            models.Index(fields=['category', 'age_group']),
            models.Index(fields=['is_featured', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.get_category_display()})"

    @property
    def file_url(self):
        if not self.file_path:
            return None
        
        # If it's a FieldFile, use .url first
        if hasattr(self.file_path, 'url'):
            try:
                return self.file_path.url
            except (AttributeError, ValueError):
                pass
        
        raw = str(self.file_path).lstrip('/')
        if not raw:
            return None
            
        if raw.startswith('http://') or raw.startswith('https://'):
            return raw
            
        # Correctly handle media/static prefixes
        media_url_stripped = settings.MEDIA_URL.strip('/')
        static_url_stripped = settings.STATIC_URL.strip('/')
        
        if raw.startswith(media_url_stripped + '/'):
            return f"/{raw}"
        elif raw.startswith(static_url_stripped + '/'):
            return f"/{raw}"
        
        # Default assume relative to media
        return f"{settings.MEDIA_URL}{raw}"


class NutritionPlan(models.Model):
    MEAL_TYPES = [
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'Dinner'),
        ('snack', 'Snack'),
        ('feeding', 'Feeding'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPES)
    food_items = models.TextField(help_text="JSON data about food items")
    calories = models.PositiveIntegerField(default=0)
    protein = models.FloatField(default=0.0)
    carbs = models.FloatField(default=0.0)
    fat = models.FloatField(default=0.0)
    fiber = models.FloatField(default=0.0)
    plan_date = models.DateField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'nutrition_plans'
        ordering = ['-plan_date', 'meal_type']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.get_meal_type_display()} ({self.plan_date})"


class DailyNutritionIntake(models.Model):
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    intake_date = models.DateField()
    calories = models.PositiveIntegerField(default=0)
    protein = models.FloatField(default=0.0)
    carbs = models.FloatField(default=0.0)
    fat = models.FloatField(default=0.0)
    fiber = models.FloatField(default=0.0)
    calcium = models.FloatField(default=0.0)
    iron = models.FloatField(default=0.0)
    vitamin_a = models.FloatField(default=0.0)
    vitamin_c = models.FloatField(default=0.0)
    water_ml = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'daily_nutrition_intake'
        unique_together = ['child', 'intake_date']
        ordering = ['-intake_date']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.intake_date}"


class AllergyProfile(models.Model):
    ALLERGY_TYPES = [
        ('milk', 'Milk/Dairy'),
        ('egg', 'Egg'),
        ('nuts', 'Nuts'),
        ('gluten', 'Gluten'),
        ('soy', 'Soy'),
        ('fish', 'Fish'),
        ('shellfish', 'Shellfish'),
        ('wheat', 'Wheat'),
        ('peanuts', 'Peanuts'),
        ('sesame', 'Sesame'),
    ]
    
    SEVERITY_LEVELS = [
        ('mild', 'Mild'),
        ('moderate', 'Moderate'),
        ('severe', 'Severe'),
        ('anaphylaxis', 'Anaphylaxis'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    allergen = models.CharField(max_length=20, choices=ALLERGY_TYPES)
    severity = models.CharField(max_length=15, choices=SEVERITY_LEVELS)
    symptoms = models.TextField(blank=True)
    diagnosed_date = models.DateField()
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'allergy_profiles'
        unique_together = ['child', 'allergen']
        ordering = ['-severity', 'allergen']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.get_allergen_display()} ({self.get_severity_display()})"


class NutritionGoal(models.Model):
    GOAL_TYPES = [
        ('weight_gain', 'Weight Gain'),
        ('weight_loss', 'Weight Loss'),
        ('muscle_building', 'Muscle Building'),
        ('height_growth', 'Height Growth'),
        ('general_health', 'General Health'),
        ('immune_boost', 'Immune Boost'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    goal_type = models.CharField(max_length=20, choices=GOAL_TYPES)
    target_calories = models.PositiveIntegerField()
    target_protein = models.FloatField()
    target_duration_weeks = models.PositiveIntegerField()
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    progress_notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'nutrition_goals'
        ordering = ['-start_date']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.get_goal_type_display()}"


class DigitalPrescription(models.Model):
    PRESCRIPTION_STATUS = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('discontinued', 'Discontinued'),
        ('expired', 'Expired'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    doctor_name = models.CharField(max_length=255)
    prescription_date = models.DateField()
    valid_until = models.DateField()
    medications = models.JSONField(default=dict)  # Store medication details
    instructions = models.TextField()
    status = models.CharField(max_length=15, choices=PRESCRIPTION_STATUS, default='active')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'digital_prescriptions'
        ordering = ['-prescription_date']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.doctor_name} ({self.prescription_date})"


class MedicationAdherence(models.Model):
    ADHERENCE_STATUS = [
        ('taken', 'Taken'),
        ('missed', 'Missed'),
        ('delayed', 'Delayed'),
        ('skipped', 'Skipped'),
    ]
    
    prescription = models.ForeignKey(DigitalPrescription, on_delete=models.CASCADE)
    medication_name = models.CharField(max_length=255)
    scheduled_time = models.TimeField()
    taken_time = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=ADHERENCE_STATUS)
    dose = models.CharField(max_length=100)
    notes = models.TextField(blank=True)
    adherence_date = models.DateField()
    
    class Meta:
        db_table = 'medication_adherence'
        ordering = ['-adherence_date', 'scheduled_time']
    
    def __str__(self):
        return f"{self.prescription.child.child_name} - {self.medication_name} ({self.adherence_date})"


class LabResult(models.Model):
    RESULT_STATUS = [
        ('normal', 'Normal'),
        ('abnormal', 'Abnormal'),
        ('critical', 'Critical'),
        ('pending', 'Pending'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    test_name = models.CharField(max_length=255)
    test_date = models.DateField()
    lab_name = models.CharField(max_length=255)
    result_values = models.JSONField(default=dict)  # Store test results
    normal_range = models.JSONField(default=dict)  # Store normal ranges
    status = models.CharField(max_length=10, choices=RESULT_STATUS)
    doctor_notes = models.TextField(blank=True)
    report_file = models.FileField(upload_to='lab_reports/%Y/%m/%d/', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'lab_results'
        ordering = ['-test_date']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.test_name} ({self.test_date})"


class EmergencyContact(models.Model):
    RELATIONSHIP_CHOICES = [
        ('mother', 'Mother'),
        ('father', 'Father'),
        ('guardian', 'Guardian'),
        ('grandparent', 'Grandparent'),
        ('sibling', 'Sibling'),
        ('other', 'Other'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    relationship = models.CharField(max_length=20, choices=RELATIONSHIP_CHOICES)
    phone_primary = models.CharField(max_length=20)
    phone_secondary = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    is_primary = models.BooleanField(default=False)
    is_emergency = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'emergency_contacts'
        ordering = ['-is_primary', 'name']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.name} ({self.get_relationship_display()})"


class HealthAlert(models.Model):
    ALERT_TYPES = [
        ('medication', 'Medication Reminder'),
        ('appointment', 'Appointment Reminder'),
        ('emergency', 'Emergency Alert'),
        ('followup', 'Follow-up Required'),
        ('lab_result', 'Lab Result Alert'),
    ]
    
    ALERT_PRIORITY = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE)
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    priority = models.CharField(max_length=10, choices=ALERT_PRIORITY)
    title = models.CharField(max_length=255)
    message = models.TextField()
    alert_date = models.DateTimeField()
    is_read = models.BooleanField(default=False)
    is_resolved = models.BooleanField(default=False)
    resolved_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'health_alerts'
        ordering = ['-alert_date']
    
    def __str__(self):
        return f"{self.child.child_name} - {self.title} ({self.get_priority_display()})"


class WHOReference(models.Model):
    """WHO Growth Standards Reference Data"""
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
    ]
    
    age_months = models.PositiveIntegerField(help_text="Age in months")
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    median_height = models.DecimalField(max_digits=6, decimal_places=2, help_text="Median height for age")
    sd_height = models.DecimalField(max_digits=6, decimal_places=2, help_text="Standard deviation for height")
    median_weight = models.DecimalField(max_digits=6, decimal_places=2, help_text="Median weight for age")
    sd_weight = models.DecimalField(max_digits=6, decimal_places=2, help_text="Standard deviation for weight")
    median_bmi = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Median BMI for age")
    sd_bmi = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Standard deviation for BMI")
    
    class Meta:
        db_table = 'who_reference'
        unique_together = ['age_months', 'gender']
        ordering = ['age_months', 'gender']
        indexes = [
            models.Index(fields=['age_months', 'gender']),
        ]
    
    def __str__(self):
        return f"WHO Reference - {self.get_gender_display()} at {self.age_months} months"
