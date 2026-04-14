from datetime import date


def calculate_age_years_months(dob: date, on_date: date):
    years = on_date.year - dob.year
    months = on_date.month - dob.month
    days = on_date.day - dob.day
    if days < 0:
        months -= 1
    if months < 0:
        years -= 1
        months += 12
    return years, months


def get_child_for_user(child_id, user):
    """
    Get a child object, allowing superusers to access any child.
    """
    from django.shortcuts import get_object_or_404
    from .models import Child
    if user.is_superuser:
        return get_object_or_404(Child, id=child_id)
    return get_object_or_404(Child, id=child_id, user=user)


def get_age_in_months(dob: date, on_date: date):
    years = on_date.year - dob.year
    months = on_date.month - dob.month
    if on_date.day < dob.day:
        months -= 1
    return years * 12 + months


def validate_height_weight_by_age(age_months: int, height_cm: float, weight_kg: float):
    groups = [
        ((0,6),(45,75,2,10)),
        ((7,12),(60,80,5,12)),
        ((13,24),(70,95,7,14)),
        ((25,60),(85,110,10,20)),
        ((61,120),(105,140,18,35)),
        ((121,180),(130,175,30,70)),
        ((181,10000),(130,210,30,200))
    ]
    for (amin, amax), (min_h, max_h, min_w, max_w) in groups:
        if amin <= age_months <= amax:
            if not (min_h <= height_cm <= max_h):
                return False, f"Height {height_cm} cm unusual for age."
            if not (min_w <= weight_kg <= max_w):
                return False, f"Weight {weight_kg} kg unusual for age."
            return True, "OK"
    return True, "OK"


# WHO Standards data
WHO_STANDARDS = {
    'male': {
        'height': {0: 45, 6: 65, 12: 75, 24: 90, 36: 100, 48: 110, 60: 120},
        'weight': {0: 2.5, 6: 7.5, 12: 10, 24: 12, 36: 15, 48: 18, 60: 20}
    },
    'female': {
        'height': {0: 44, 6: 64, 12: 74, 24: 89, 36: 99, 48: 109, 60: 119},
        'weight': {0: 2.4, 6: 7, 12: 9.5, 24: 11.5, 36: 14, 48: 17, 60: 19.5}
    }
}


# Milestone age groups and default questions
AGE_GROUPS = [
    (0, 6, '0-6_months'),
    (7, 12, '6-12_months'),
    (13, 24, '1-2_years'),
    (25, 36, '2-3_years'),
    (37, 48, '3-4_years'),
    (49, 60, '4-5_years')
]

DEFAULT_QUESTIONS = {
    '0-6_months': [
        "Lifts head while on tummy",
        "Follows moving objects with eyes",
        "Smiles in response to faces",
        "Coos or gurgles",
        "Brings hands to mouth",
        "Holds head steady when supported",
        "Opens hands to grasp objects",
        "Turns toward sounds",
        "Shows interest in faces",
        "Cries differently for needs",
        "Makes vowel sounds",
        "Recognizes parent's voice",
        "Responds to visual stimuli",
        "Moves arms and legs actively",
        "Follows objects with eyes horizontally"
    ],
    '6-12_months': [
        "Sits without support",
        "Crawls or scoots",
        "Pulls to stand",
        "Babbles with different sounds",
        "Responds to name",
        "Shows object permanence",
        "Picks up small objects with thumb and finger",
        "Imitates gestures",
        "Points to objects",
        "Understands simple words",
        "Waves goodbye",
        "Uses simple gestures",
        "Explores surroundings",
        "Stands with support",
        "May take first steps"
    ],
    '1-2_years': [
        "Walks independently",
        "Says simple words",
        "Points to objects when named",
        "Imitates actions",
        "Begins to show defiance",
        "Runs short distances",
        "Climbs onto furniture",
        "Uses 2-word sentences",
        "Follows simple instructions",
        "Shows interest in other children",
        "Feeds self with spoon",
        "Shows increasing independence",
        "Stacks blocks",
        "Recognizes familiar pictures",
        "Begins pretend play"
    ],
    '2-3_years': [
        "Runs and climbs well",
        "Speaks in short sentences",
        "Follows two-step instructions",
        "Begins toilet training",
        "Shows imagination in play",
        "Jumps with both feet",
        "Kicks a ball",
        "Builds simple towers",
        "Understands simple concepts of size and shape",
        "Shows affection for peers",
        "Uses plurals and past tense",
        "Can dress with assistance",
        "Draws simple lines and circles",
        "Identifies common objects in pictures",
        "Names familiar people and objects"
    ],
    '3-4_years': [
        "Draws simple shapes",
        "Counts to 10",
        "Understands same/different",
        "Plays cooperatively",
        "Uses sentences of 4+ words",
        "Hops on one foot",
        "Can copy a cross or square",
        "Names some colors",
        "Understands concepts of time",
        "Follows three-step instructions",
        "Uses pronouns correctly",
        "Shows curiosity and asks questions",
        "Pretend play with roles",
        "Can wash hands independently",
        "Can use scissors"
    ],
    '4-5_years': [
        "Writes some letters",
        "Knows colors and shapes",
        "Understands time concepts",
        "Can dress/undress independently",
        "Can tell a simple story",
        "Counts to 20 or higher",
        "Copies a triangle",
        "Can button clothes",
        "Can draw a person with 2-4 body parts",
        "Recognizes some numbers and letters",
        "Can use fork and spoon properly",
        "Understands opposites",
        "Follows rules in games",
        "Can retell a story in sequence",
        "Shows empathy for others"
    ]
}
