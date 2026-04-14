from __future__ import annotations

from typing import Any

from .models import EducationalResource


def get_sample_resources() -> list[dict[str, Any]]:
    # Keep this list UI-friendly and broadly applicable.
    return [
        {
            "title": "Breastfeeding: Recommendations and Benefits (Article)",
            "description": "Guidance on breastfeeding, frequency, common challenges, and when to seek help.",
            "category": "nutrition",
            "content_type": "article",
            "age_group": "0-6_months",
            "author": "World Health Organization",
            "source": "WHO",
            "reading_time": 12,
            "is_featured": True,
            "url": "https://www.who.int/health-topics/breastfeeding",
        },
        {
            "title": "Complementary Feeding: 6–23 Months (Article)",
            "description": "How to introduce solid foods safely, build balanced meals, and continue breastfeeding.",
            "category": "nutrition",
            "content_type": "article",
            "age_group": "6-12_months",
            "author": "UNICEF",
            "source": "UNICEF",
            "reading_time": 10,
            "url": "https://www.unicef.org/nutrition/child-feeding",
        },
        {
            "title": "Child Development: Milestones Overview (Article)",
            "description": "What to expect at different ages and when to talk to a pediatrician about delays.",
            "category": "development",
            "content_type": "article",
            "age_group": "all_ages",
            "author": "CDC",
            "source": "CDC",
            "reading_time": 9,
            "is_featured": True,
            "url": "https://www.cdc.gov/ncbddd/actearly/milestones/index.html",
        },
        {
            "title": "Handwashing Steps for Kids (Video)",
            "description": "Short video-style routine for teaching effective handwashing in a fun way.",
            "category": "health",
            "content_type": "video",
            "age_group": "all_ages",
            "author": "Public Health",
            "source": "Health Education",
            "reading_time": 4,
            "url": "https://www.cdc.gov/handwashing/",
        },
        {
            "title": "Safe Sleep for Babies (Article)",
            "description": "Back-to-sleep, crib safety, and reducing risk during sleep for infants.",
            "category": "sleep",
            "content_type": "article",
            "age_group": "0-6_months",
            "author": "American Academy of Pediatrics",
            "source": "AAP",
            "reading_time": 8,
            "is_featured": True,
            "url": "https://www.healthychildren.org/English/ages-stages/baby/sleep/Pages/default.aspx",
        },
        {
            "title": "Bedtime Routine Builder (PDF)",
            "description": "Printable routine planner to improve sleep consistency (checklist + tracker).",
            "category": "sleep",
            "content_type": "book",
            "age_group": "all_ages",
            "author": "Smart Child Care",
            "source": "Sleep Toolkit",
            "reading_time": 5,
            "url": "https://example.com/bedtime-routine-builder.pdf",
        },
        {
            "title": "Vaccines for Your Children (Article)",
            "description": "Why vaccines matter, how schedules work, and common parent questions answered.",
            "category": "health",
            "content_type": "article",
            "age_group": "all_ages",
            "author": "CDC",
            "source": "CDC",
            "reading_time": 11,
            "url": "https://www.cdc.gov/vaccines/parents/index.html",
        },
        {
            "title": "Fever in Children: Home Care & Red Flags (Article)",
            "description": "Parent-friendly fever guidance: hydration, comfort care, and when to seek urgent help.",
            "category": "health",
            "content_type": "article",
            "age_group": "all_ages",
            "author": "Pediatric Care Team",
            "source": "Smart Child Care",
            "reading_time": 10,
            "url": "https://example.com/fever-when-to-worry",
        },
        {
            "title": "CPR Basics for Parents (Video)",
            "description": "Intro overview for caregivers: emergency response basics and CPR fundamentals.",
            "category": "safety",
            "content_type": "video",
            "age_group": "all_ages",
            "author": "First Aid Trainers",
            "source": "Safety Education",
            "reading_time": 12,
            "is_featured": True,
            "url": "https://example.com/cpr-basics-video",
        },
        {
            "title": "Home Childproofing Checklist (PDF)",
            "description": "Printable room-by-room checklist: kitchen, bathroom, living areas, balcony, and more.",
            "category": "safety",
            "content_type": "book",
            "age_group": "all_ages",
            "author": "Smart Child Care",
            "source": "Safety Checklist",
            "reading_time": 9,
            "url": "https://example.com/childproofing-checklist.pdf",
        },
        {
            "title": "Positive Parenting: Everyday Scripts (Article)",
            "description": "Practical phrases for boundaries, transitions, and big emotions to reduce conflict.",
            "category": "parenting",
            "content_type": "article",
            "age_group": "all_ages",
            "author": "Parenting Experts Network",
            "source": "Parenting Support",
            "reading_time": 12,
            "is_featured": True,
            "url": "https://example.com/positive-parenting-scripts",
        },
        {
            "title": "Early Learning Play Ideas (Article)",
            "description": "Simple activities that build language, numbers, and attention using household items.",
            "category": "education",
            "content_type": "article",
            "age_group": "2-3_years",
            "author": "Early Childhood Education Association",
            "source": "Early Learning",
            "reading_time": 9,
            "url": "https://example.com/learning-activities",
        },
        {
            "title": "Mindful Breathing for Kids (Video)",
            "description": "Short guided breathing exercise to help kids calm down and manage stress.",
            "category": "mental_health",
            "content_type": "video",
            "age_group": "4-5_years",
            "author": "Child Wellness Coaches",
            "source": "Mental Wellness",
            "reading_time": 5,
            "url": "https://example.com/mindful-breathing-video",
        },
    ]


def upsert_sample_resources(*, reset: bool = False) -> tuple[int, int]:
    """
    Returns (created_count, updated_count).
    Uses (title, category) as the stable identity key.
    """
    if reset:
        EducationalResource.objects.all().delete()

    created_count = 0
    updated_count = 0
    for resource_data in get_sample_resources():
        title = resource_data["title"]
        category = resource_data["category"]
        defaults = dict(resource_data)
        defaults.pop("title", None)
        defaults.pop("category", None)

        _, created = EducationalResource.objects.update_or_create(
            title=title,
            category=category,
            defaults=defaults,
        )
        if created:
            created_count += 1
        else:
            updated_count += 1

    return created_count, updated_count

