from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from growth_tracker.models import AgeBasedVaccineSchedule


class Command(BaseCommand):
    help = 'Populate age-based vaccine schedule with standard vaccination data'

    def handle(self, *args, **options):
        # Clear existing vaccine schedules
        AgeBasedVaccineSchedule.objects.all().delete()
        
        # Standard vaccine schedule based on Indian pediatric recommendations
        vaccine_data = [
            # At Birth
            {
                'vaccine_name': 'BCG',
                'vaccine_type': 'bcg',
                'age_months': 0,
                'age_description': 'At Birth',
                'description': 'Bacillus Calmette-Guérin vaccine for tuberculosis protection',
                'is_booster': False,
                'dose_number': 1,
                'next_dose_after_months': None,
            },
            {
                'vaccine_name': 'Hepatitis B - Birth Dose',
                'vaccine_type': 'hepatitis_b',
                'age_months': 0,
                'age_description': 'At Birth',
                'description': 'Hepatitis B vaccine for liver protection',
                'is_booster': False,
                'dose_number': 1,
                'next_dose_after_months': 6,
            },
            {
                'vaccine_name': 'OPV 0',
                'vaccine_type': 'polio',
                'age_months': 0,
                'age_description': 'At Birth',
                'description': 'Oral Polio Vaccine for polio protection',
                'is_booster': False,
                'dose_number': 0,
                'next_dose_after_months': 6,
            },
            
            # 6 Weeks
            {
                'vaccine_name': 'DTP 1',
                'vaccine_type': 'dtp',
                'age_months': 1,
                'age_description': '6 Weeks',
                'description': 'Diphtheria, Tetanus, and Pertussis vaccine',
                'is_booster': False,
                'dose_number': 1,
                'next_dose_after_months': 1,
            },
            {
                'vaccine_name': 'Hepatitis B 1',
                'vaccine_type': 'hepatitis_b',
                'age_months': 1,
                'age_description': '6 Weeks',
                'description': 'Hepatitis B vaccine second dose',
                'is_booster': False,
                'dose_number': 2,
                'next_dose_after_months': 1,
            },
            {
                'vaccine_name': 'OPV 1',
                'vaccine_type': 'polio',
                'age_months': 1,
                'age_description': '6 Weeks',
                'description': 'Oral Polio Vaccine first dose',
                'is_booster': False,
                'dose_number': 1,
                'next_dose_after_months': 1,
            },
            {
                'vaccine_name': 'Hib 1',
                'vaccine_type': 'hib',
                'age_months': 1,
                'age_description': '6 Weeks',
                'description': 'Haemophilus influenzae type b vaccine',
                'is_booster': False,
                'dose_number': 1,
                'next_dose_after_months': 1,
            },
            {
                'vaccine_name': 'Pneumococcal 1',
                'vaccine_type': 'pneumococcal',
                'age_months': 1,
                'age_description': '6 Weeks',
                'description': 'Pneumococcal conjugate vaccine for pneumonia protection',
                'is_booster': False,
                'dose_number': 1,
                'next_dose_after_months': 1,
            },
            {
                'vaccine_name': 'Rotavirus 1',
                'vaccine_type': 'rotavirus',
                'age_months': 1,
                'age_description': '6 Weeks',
                'description': 'Rotavirus vaccine for diarrhea protection',
                'is_booster': False,
                'dose_number': 1,
                'next_dose_after_months': 1,
            },
            
            # 10 Weeks
            {
                'vaccine_name': 'DTP 2',
                'vaccine_type': 'dtp',
                'age_months': 2,
                'age_description': '10 Weeks',
                'description': 'Diphtheria, Tetanus, and Pertussis vaccine second dose',
                'is_booster': False,
                'dose_number': 2,
                'next_dose_after_months': 1,
            },
            {
                'vaccine_name': 'Hepatitis B 2',
                'vaccine_type': 'hepatitis_b',
                'age_months': 2,
                'age_description': '10 Weeks',
                'description': 'Hepatitis B vaccine third dose',
                'is_booster': False,
                'dose_number': 3,
                'next_dose_after_months': 6,
            },
            {
                'vaccine_name': 'OPV 2',
                'vaccine_type': 'polio',
                'age_months': 2,
                'age_description': '10 Weeks',
                'description': 'Oral Polio Vaccine second dose',
                'is_booster': False,
                'dose_number': 2,
                'next_dose_after_months': 1,
            },
            {
                'vaccine_name': 'Hib 2',
                'vaccine_type': 'hib',
                'age_months': 2,
                'age_description': '10 Weeks',
                'description': 'Haemophilus influenzae type b vaccine second dose',
                'is_booster': False,
                'dose_number': 2,
                'next_dose_after_months': 1,
            },
            {
                'vaccine_name': 'Pneumococcal 2',
                'vaccine_type': 'pneumococcal',
                'age_months': 2,
                'age_description': '10 Weeks',
                'description': 'Pneumococcal conjugate vaccine second dose',
                'is_booster': False,
                'dose_number': 2,
                'next_dose_after_months': 1,
            },
            {
                'vaccine_name': 'Rotavirus 2',
                'vaccine_type': 'rotavirus',
                'age_months': 2,
                'age_description': '10 Weeks',
                'description': 'Rotavirus vaccine second dose',
                'is_booster': False,
                'dose_number': 2,
                'next_dose_after_months': 1,
            },
            
            # 14 Weeks
            {
                'vaccine_name': 'DTP 3',
                'vaccine_type': 'dtp',
                'age_months': 3,
                'age_description': '14 Weeks',
                'description': 'Diphtheria, Tetanus, and Pertussis vaccine third dose',
                'is_booster': False,
                'dose_number': 3,
                'next_dose_after_months': 12,
            },
            {
                'vaccine_name': 'OPV 3',
                'vaccine_type': 'polio',
                'age_months': 3,
                'age_description': '14 Weeks',
                'description': 'Oral Polio Vaccine third dose',
                'is_booster': False,
                'dose_number': 3,
                'next_dose_after_months': 12,
            },
            {
                'vaccine_name': 'Hib 3',
                'vaccine_type': 'hib',
                'age_months': 3,
                'age_description': '14 Weeks',
                'description': 'Haemophilus influenzae type b vaccine third dose',
                'is_booster': False,
                'dose_number': 3,
                'next_dose_after_months': 12,
            },
            {
                'vaccine_name': 'Pneumococcal 3',
                'vaccine_type': 'pneumococcal',
                'age_months': 3,
                'age_description': '14 Weeks',
                'description': 'Pneumococcal conjugate vaccine third dose',
                'is_booster': False,
                'dose_number': 3,
                'next_dose_after_months': 9,
            },
            {
                'vaccine_name': 'Rotavirus 3',
                'vaccine_type': 'rotavirus',
                'age_months': 3,
                'age_description': '14 Weeks',
                'description': 'Rotavirus vaccine third dose',
                'is_booster': False,
                'dose_number': 3,
                'next_dose_after_months': None,
            },
            
            # 6 Months
            {
                'vaccine_name': 'Hepatitis B 3',
                'vaccine_type': 'hepatitis_b',
                'age_months': 6,
                'age_description': '6 Months',
                'description': 'Hepatitis B vaccine booster dose',
                'is_booster': True,
                'dose_number': 4,
                'next_dose_after_months': None,
            },
            {
                'vaccine_name': 'OPV 4',
                'vaccine_type': 'polio',
                'age_months': 6,
                'age_description': '6 Months',
                'description': 'Oral Polio Vaccine booster dose',
                'is_booster': True,
                'dose_number': 4,
                'next_dose_after_months': 6,
            },
            
            # 9 Months
            {
                'vaccine_name': 'MMR 1',
                'vaccine_type': 'mmr',
                'age_months': 9,
                'age_description': '9 Months',
                'description': 'Measles, Mumps, and Rubella vaccine',
                'is_booster': False,
                'dose_number': 1,
                'next_dose_after_months': 12,
            },
            {
                'vaccine_name': 'Pneumococcal Booster',
                'vaccine_type': 'pneumococcal',
                'age_months': 9,
                'age_description': '9 Months',
                'description': 'Pneumococcal conjugate vaccine booster dose',
                'is_booster': True,
                'dose_number': 4,
                'next_dose_after_months': None,
            },
            
            # 12 Months
            {
                'vaccine_name': 'Hepatitis A 1',
                'vaccine_type': 'hepatitis_a',
                'age_months': 12,
                'age_description': '12 Months',
                'description': 'Hepatitis A vaccine first dose',
                'is_booster': False,
                'dose_number': 1,
                'next_dose_after_months': 6,
            },
            {
                'vaccine_name': 'Varicella 1',
                'vaccine_type': 'varicella',
                'age_months': 12,
                'age_description': '12 Months',
                'description': 'Chickenpox vaccine first dose',
                'is_booster': False,
                'dose_number': 1,
                'next_dose_after_months': 36,
            },
            
            # 15 Months
            {
                'vaccine_name': 'MMR 2',
                'vaccine_type': 'mmr',
                'age_months': 15,
                'age_description': '15 Months',
                'description': 'Measles, Mumps, and Rubella vaccine second dose',
                'is_booster': True,
                'dose_number': 2,
                'next_dose_after_months': None,
            },
            
            # 16-18 Months
            {
                'vaccine_name': 'DTP Booster 1',
                'vaccine_type': 'dtp_booster',
                'age_months': 16,
                'age_description': '16-18 Months',
                'description': 'Diphtheria, Tetanus, and Pertussis booster dose',
                'is_booster': True,
                'dose_number': 4,
                'next_dose_after_months': 24,
            },
            {
                'vaccine_name': 'OPV 5',
                'vaccine_type': 'polio_booster',
                'age_months': 16,
                'age_description': '16-18 Months',
                'description': 'Oral Polio Vaccine booster dose',
                'is_booster': True,
                'dose_number': 5,
                'next_dose_after_months': 24,
            },
            {
                'vaccine_name': 'Hib Booster',
                'vaccine_type': 'hib',
                'age_months': 16,
                'age_description': '16-18 Months',
                'description': 'Haemophilus influenzae type b booster dose',
                'is_booster': True,
                'dose_number': 4,
                'next_dose_after_months': None,
            },
            
            # 18 Months
            {
                'vaccine_name': 'Hepatitis A 2',
                'vaccine_type': 'hepatitis_a',
                'age_months': 18,
                'age_description': '18 Months',
                'description': 'Hepatitis A vaccine second dose',
                'is_booster': True,
                'dose_number': 2,
                'next_dose_after_months': None,
            },
            
            # 2 Years
            {
                'vaccine_name': 'Typhoid 1',
                'vaccine_type': 'typhoid',
                'age_months': 24,
                'age_description': '2 Years',
                'description': 'Typhoid vaccine first dose',
                'is_booster': False,
                'dose_number': 1,
                'next_dose_after_months': 24,
            },
            
            # 4-6 Years
            {
                'vaccine_name': 'DTP Booster 2',
                'vaccine_type': 'dtp_booster',
                'age_months': 60,
                'age_description': '4-6 Years',
                'description': 'Diphtheria, Tetanus, and Pertussis second booster dose',
                'is_booster': True,
                'dose_number': 5,
                'next_dose_after_months': 60,
            },
            {
                'vaccine_name': 'OPV 6',
                'vaccine_type': 'polio_booster',
                'age_months': 60,
                'age_description': '4-6 Years',
                'description': 'Oral Polio Vaccine final booster dose',
                'is_booster': True,
                'dose_number': 6,
                'next_dose_after_months': None,
            },
            {
                'vaccine_name': 'MMR 3',
                'vaccine_type': 'mmr_booster',
                'age_months': 60,
                'age_description': '4-6 Years',
                'description': 'Measles, Mumps, and Rubella vaccine third dose',
                'is_booster': True,
                'dose_number': 3,
                'next_dose_after_months': None,
            },
            {
                'vaccine_name': 'Varicella 2',
                'vaccine_type': 'varicella',
                'age_months': 60,
                'age_description': '4-6 Years',
                'description': 'Chickenpox vaccine second dose',
                'is_booster': True,
                'dose_number': 2,
                'next_dose_after_months': None,
            },
            
            # 10 Years
            {
                'vaccine_name': 'Tdap Booster',
                'vaccine_type': 'dtp_booster',
                'age_months': 120,
                'age_description': '10 Years',
                'description': 'Tetanus, Diphtheria, and Pertussis adolescent booster',
                'is_booster': True,
                'dose_number': 6,
                'next_dose_after_months': 60,
            },
            
            # Yearly vaccines
            {
                'vaccine_name': 'Influenza Vaccine',
                'vaccine_type': 'influenza',
                'age_months': 6,
                'age_description': '6 Months + (Yearly)',
                'description': 'Seasonal influenza vaccine for flu protection',
                'is_booster': True,
                'dose_number': 1,
                'next_dose_after_months': 12,
            },
            {
                'vaccine_name': 'COVID-19 Vaccine',
                'vaccine_type': 'covid19',
                'age_months': 12,
                'age_description': '1 Year + (As per guidelines)',
                'description': 'COVID-19 vaccine for coronavirus protection',
                'is_booster': True,
                'dose_number': 1,
                'next_dose_after_months': 6,
            },
        ]
        
        created_count = 0
        for vaccine_info in vaccine_data:
            vaccine = AgeBasedVaccineSchedule.objects.create(**vaccine_info)
            created_count += 1
            self.stdout.write(
                self.style.SUCCESS(f'Created: {vaccine.vaccine_name} - {vaccine.age_description}')
            )
        
        self.stdout.write(
            self.style.SUCCESS(f'\nSuccessfully created {created_count} vaccine schedules!')
        )
