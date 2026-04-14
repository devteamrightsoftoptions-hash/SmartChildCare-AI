import csv
import re
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.utils import timezone
from utils.nutrition_ai import get_personalized_nutrition_profile

DATASET_RDA_PATH = Path(settings.BASE_DIR).parent.parent / 'dataset' / 'india_child_nutrition_rda_0_5_years.csv'

WEEKDAY_TITLES = [
    'Day 1 · Monday',
    'Day 2 · Tuesday',
    'Day 3 · Wednesday',
    'Day 4 · Thursday',
    'Day 5 · Friday',
    'Day 6 · Saturday',
    'Day 7 · Sunday'
]

CONDITION_HINTS = {
    'anemia': 'Pair iron-rich dals with vitamin C to boost absorption.',
    'eczema': 'Keep spices low and hydrate with coconut water for calm skin.',
    'asthma': 'Choose omega-rich seeds and gentle flavors for steady airways.',
    'diabetes': 'Favor slow-digesting grains and skip added sugars.',
    'obesity': 'Portion-control with vegetables-first plates and lean proteins.',
    'diarrhea': 'Blend in soft khichdi, broths, and electrolytes for gentle recovery.',
    'digestive': 'Soothing soups and well-cooked grains keep the tummy happy.',
    'allergy': 'Substitute safely and keep meals predictable for sensitive systems.',
    'autism': 'Offer consistent, sensory-friendly textures and predictable meals.'
}

AGE_GROUP_MEAL_LIBRARY = {
    'Infant_0_6': {
        'overviews': [
            'Gentle feeds keep the {energy} kcal and {protein}g protein goal comfortable for early infancy.',
            'Frequent little boluses of breast/formula sustain the {calcium}mg calcium and {fat}g fat targets.',
            'Hydration with milk/formula and cuddles after each feed supports digestion and comfort.'
        ],
        'meals': [
            ('Breakfast', [
                'Breast milk or formula (6–7 oz) with vitamin D drops.',
                'Formula fortified with a teaspoon of rice cereal for mild {iron} mg iron support.',
                'Cuddly breast feed paired with mashed banana for natural sweetness.',
                'Formula mixed with sweet potato puree to keep {calcium} mg calcium steady.'
            ]),
            ('Snack', [
                'Mini breast/formula feed (3–4 oz) to balance the {energy} kcal total.',
                'Warm formula with a pinch of ground flaxseed for {fat}g healthy fats.',
                'Breast milk with steamed pear puree for tender vitamin C.',
                'Formula and gentle apple mash to soothe the tummy.'
            ]),
            ('Lunch', [
                'Pureed carrot & dal water blended with formula for softness.',
                'Mashed avocado stirred into rice cereal for {protein}g protein and {fat}g fat.',
                'Lentil khichdi puree enriched with ghee plus a dash of cumin.',
                'Pumpkin & bottle gourd puree mixed with rice cereal for {zinc} mg zinc.'
            ]),
            ('Evening', [
                'Gentle breast feed followed by a teaspoon of coconut yogurt (if dairy is safe).',
                'Formula warmed with a hint of cardamom and grated dates.',
                'Tiny feed after tummy play to keep hydration close to {water} ml.',
                'Breast milk or formula with mashed banana for a soft wrap-up.'
            ]),
            ('Dinner', [
                'Soft rice cereal with dal water and ghee to finish the day.',
                'Moong dal & spinach puree with formula for iron and calcium.',
                'Mashed banana-pea blend with a splash of formula for steady energy.',
                'Creamy oatmeal with pumpkin and cinnamon to settle the night.'
            ])
        ]
    },
    'Infant_7_12': {
        'overviews': [
            'Introduce gentle solids while breastfeeding/formula still anchors the {energy} kcal + {protein}g protein goal.',
            'Purees, soft grains, and mild dals supply {calcium}mg calcium and {vitamin_c} mg vitamin C.',
            'A mix of spoon-feeds and playful textures keeps {fat}g healthy fat and hydration steady.'
        ],
        'meals': [
            ('Breakfast', [
                'Mini idlis with coconut chutney powder and ½ cup milk or formula.',
                'Oats porridge with mashed apple and a drizzle of ghee.',
                'Ragi malt with banana and sesame powder for {calcium} mg calcium.',
                'Semolina upma with peas and a splash of milk.'
            ]),
            ('Snack', [
                'Steamed carrot puree stripes with a touch of ghee.',
                'Mashed papaya and yogurt combo (if dairy is safe).',
                'Sprouted moong dal with millet cheela bites and coriander.',
                'Cucumber sticks paired with mashed avocado dip.'
            ]),
            ('Lunch', [
                'Soft khichdi (rice + moong dal) with cooked carrots, tempered with ghee.',
                'Mashed idli sandwich spread with dal and spinach.',
                'Rice, dal, bottle gourd mash, and little raita.',
                'Mixed dal khichdi with peas and roasted cumin.'
            ]),
            ('Evening', [
                'Warm vegetable broth with tiny millet dumplings.',
                'Roasted makhana tossed with curry leaves and sesame.',
                'Apple slices with peanut (or seed) butter for vitamin E.',
                'Smooth coconut yogurt lassi with mashed banana.'
            ]),
            ('Dinner', [
                'Moong dal soup with soft chapati and tender veggies.',
                'Vegetable pulao with cucumber raita and a dash of lemon.',
                'Lentil pancakes (cheela) with tomato chutney.',
                'Mild vegetable stew with semolina dumplings and ghee.'
            ])
        ]
    },
    'Toddler_1_3': {
        'overviews': [
            'Colorful whole grains plus the {energy} kcal target fuel playful toddlers while staying close to {protein}g protein.',
            'Balanced combinations of dals, millets, and dairy meet the {calcium}mg calcium and {iron} mg iron needs.',
            'Daily textures rotate between soft and slightly crisp to keep {zinc} mg zinc and hydration on track.'
        ],
        'meals': [
            ('Breakfast', [
                'Vegetable oats upma with peas and coconut chutney.',
                'Multigrain pancakes with honeyed banana and a glass of milk.',
                'Ragi idli with seed chutney and coriander.',
                'Moong dal cheela stuffed with paneer shreds.'
            ]),
            ('Snack', [
                'Papaya smoothie with chia seeds and coconut yogurt.',
                'Steamed sweet potato cubes drizzled with ghee and cumin.',
                'Roasted chickpeas mixed with sunflower seeds.',
                'Carrot-cucumber sticks with hummus or mixed seed butter.'
            ]),
            ('Lunch', [
                'Bajra khichdi with mixed vegetables and a teaspoon of ghee.',
                'Mild chicken or tofu curry with brown rice and raita.',
                'Luau-style dal with soft chapati and spinach sabzi.',
                'Rajma masala, rice, cucumber salad, and spiced curd.'
            ]),
            ('Evening', [
                'Millet chilla with beetroot chutney.',
                'Fruit bowl (guava, papaya, banana) topped with pumpkin seeds.',
                'Turmeric milk with oats if bedtime is close.',
                'Baked vegetable samosa with a yogurt dip.'
            ]),
            ('Dinner', [
                'Mixed dal tadka with rice, greens, and lime wedge.',
                'Vegetable pulao, paneer cubes, and sliced cucumber.',
                'Khichdi with moong + masoor + spinach, drizzled with ghee.',
                'Whole-wheat wraps stuffed with paneer mash and peas.'
            ])
        ]
    },
    'Preschool_4_5': {
        'overviews': [
            'Power the {energy} kcal target with balanced plates that stay close to {protein}g protein and child-sized portions.',
            'Whole grains, legumes, and dairy deliver the {calcium}mg calcium and {vitamin_a} mcg vitamin A kids need.',
            'Pair iron-rich foods with vitamin C and keep added sugar light while staying hydrated.'
        ],
        'meals': [
            ('Breakfast', [
                'Daliya cooked with milk, a little jaggery, and seed powder.',
                'Vegetable poha with a small bowl of curd.',
                'Mini dosa with tomato chutney and sprouted moong.',
                'Upma cooked with grated veggies and mild seasoning.'
            ]),
            ('Snack', [
                'Orange slices with roasted chana for vitamin C.',
                'Plain yogurt with fruit and flaxseed.',
                'Roasted makhana with a few seeds.',
                'Baked sweet potato wedges with mint dip.'
            ]),
            ('Lunch', [
                'Rice with dal, soft paneer curry, vegetables, and curd.',
                'Mixed dal fry, rice, bhindi sabzi, and curd.',
                'Hara bhara kebab with millet roti and dal.',
                'Moong masoor khichdi with broccoli and cucumber raita.'
            ]),
            ('Evening', [
                'Trail mix (pumpkin seeds, roasted chana, rice puffs).',
                'Carrot-coriander soup with toasted bread squares.',
                'Besan chilla with mint chutney.',
                'Banana + seed butter sandwich on millet bread.'
            ]),
            ('Dinner', [
                'Vegetable stew with millet balls and curd if tolerated.',
                'Soft idli with sambar loaded with vegetables.',
                'Quinoa pulao with paneer and peas.',
                'Chapati with dal palak and cucumber sticks.'
            ])
        ]
    },
    'default': {
        'overviews': [
            'Balanced plates aim for the {energy} kcal RDA while staying close to {protein}g protein and adequate calcium.',
            'Whole grains, lentils, and vegetables provide {fat}g healthy fats plus fiber for sustained energy.',
            'Hydration, fruits, and fermented dairy complete the week while keeping added sugar modest.'
        ],
        'meals': [
            ('Breakfast', [
                'Daliya porridge with milk, a little jaggery, and seed powder.',
                'Millet and banana pancakes with curd.',
                'Vegetable upma with peas and coconut.',
                'Multigrain toast with tofu scramble.'
            ]),
            ('Snack', [
                'Fruit chaat with citrus and roasted chana.',
                'Papaya smoothie with coconut yogurt.',
                'Roasted makhana tossed with curry leaves.',
                'Cheese cubes with whole-grain crackers.'
            ]),
            ('Lunch', [
                'Rice with dal, vegetables, paneer curry, and curd.',
                'Khichdi with mixed dal, spinach, and a little ghee.',
                'Chapati with dal palak, cucumber, and carrot salad.',
                'Rajma curry with rice, papad, and lime.'
            ]),
            ('Evening', [
                'Warm vegetable soup with millet dumplings.',
                'Sprout salad with lemon and olive oil.',
                'Besan chilla with pepper and coriander.',
                'Hummus with carrot-cucumber sticks.'
            ]),
            ('Dinner', [
                'Masoor dal with rice, sautéed greens, and pickled lemon.',
                'Mixed vegetables with tofu and whole-grain chapati.',
                'Methi paratha with curd and coriander chutney.',
                'Khichdi with ghee, yoghurt, and roasted cumin.'
            ])
        ]
    }
}


def _get_rda_targets(age_months, gender):
    if not DATASET_RDA_PATH.exists():
        return None
    try:
        with DATASET_RDA_PATH.open(newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            gender_lower = gender.lower()
            for row in reader:
                if row.get('gender', '').lower() != gender_lower:
                    continue
                age_range = row.get('age_range_months', '')
                if '-' not in age_range:
                    continue
                try:
                    lower, upper = [int(p) for p in age_range.split('-')]
                except ValueError:
                    continue
                if lower <= age_months <= upper:
                    return row
    except (OSError, csv.Error):
        return None
    return None


def _build_allergy_replacements(allergy_value):
    replacements = {}
    if not allergy_value:
        return replacements
    tokens = [tok.strip().lower() for tok in re.split(r'[,;]', allergy_value) if tok.strip()]
    has_dairy = any(any(term in tok for term in ('milk', 'dairy', 'casein')) for tok in tokens)
    has_nuts = any('nut' in tok or 'almond' in tok or 'peanut' in tok for tok in tokens)
    has_egg = any('egg' in tok for tok in tokens)
    if has_dairy:
        replacements.update({
            'milk': 'fortified plant milk (soy/coconut)',
            'curd': 'coconut yogurt',
            'yogurt': 'coconut yogurt',
            'paneer': 'firm tofu'
        })
    if has_nuts:
        replacements.update({
            'peanuts': 'roasted sunflower seeds',
            'peanut': 'roasted sunflower seeds',
            'nuts': 'seed mix (pumpkin/sunflower)'
        })
    if has_egg:
        replacements.update({
            'egg': 'soft dal cubes',
            'eggs': 'mung dal dumplings'
        })
    return replacements


def _apply_allergy_substitutions(text, replacements):
    if not replacements:
        return text
    safe_text = text
    for search, replacement in replacements.items():
        pattern = re.compile(rf'(?i)\b{re.escape(search)}\b')
        safe_text = pattern.sub(replacement, safe_text)
    return safe_text


def _sanitize_special_focus(values):
    focus = []
    seen = set()
    for value in values:
        candidate = (value or '').strip()
        if not candidate:
            continue
        normalized = candidate.lower()
        if 'autism' in normalized:
            candidate = 'neurodevelopmental guidance'
            normalized = candidate.lower()
        if normalized in seen:
            continue
        seen.add(normalized)
        focus.append(candidate)
    return focus


def _get_child_measurements(child):
    latest_record = child.growthrecord_set.order_by('-record_date').first()
    weight_kg = float(child.current_weight) if getattr(child, 'current_weight', None) else (float(latest_record.weight) if latest_record else 0.0)
    height_cm = float(child.current_height) if getattr(child, 'current_height', None) else (float(latest_record.height) if latest_record else 0.0)
    return weight_kg, height_cm


def _apply_condition_hint(text, condition_lower):
    if not condition_lower:
        return text
    hints = []
    for keyword, hint in CONDITION_HINTS.items():
        if keyword in condition_lower:
            hints.append(hint)
    if not hints:
        return text
    unique_hints = []
    for hint in hints:
        if hint not in unique_hints:
            unique_hints.append(hint)
    return f"{text} ({' '.join(unique_hints)})"


def _build_age_sensitive_plan(age_group, targets, replacements, focus_tokens, condition_lower):
    library = AGE_GROUP_MEAL_LIBRARY.get(age_group, AGE_GROUP_MEAL_LIBRARY['default'])
    plan = []
    for idx, day_label in enumerate(WEEKDAY_TITLES):
        context = {**targets, 'day_label': day_label, 'day_index': idx + 1}
        overview_template = library['overviews'][idx % len(library['overviews'])]
        overview = overview_template.format_map(context)
        if focus_tokens:
            overview = f"{overview} Focus: {' · '.join(focus_tokens)}."
        day_meals = []
        for meal_label, descriptions in library['meals']:
            desc_template = descriptions[idx % len(descriptions)]
            desc = desc_template.format_map(context)
            desc = _apply_condition_hint(desc, condition_lower)
            desc = _apply_allergy_substitutions(desc, replacements)
            day_meals.append({
                'label': meal_label,
                'description': desc
            })
        plan.append({
            'day_label': day_label,
            'overview': overview,
            'meals': day_meals
        })
    return plan


def generate_weekly_plan(child, age_months, gender, allergy, condition):
    rda_targets = _get_rda_targets(age_months, gender)
    replacements = _build_allergy_replacements(allergy)
    condition_lower = (condition or '').strip().lower()
    weight_kg, height_cm = _get_child_measurements(child)
    growth_profile = get_personalized_nutrition_profile(age_months, weight_kg, height_cm, gender, condition)
    special_focus_inputs = []
    if child.disabilities and child.disabilities.strip().lower() not in ('', 'none', 'healthy'):
        special_focus_inputs.append(child.disabilities)
    if condition and condition_lower not in ('normal', 'none', 'healthy', ''):
        special_focus_inputs.append(condition)
    if growth_profile.get('profile_label') and growth_profile.get('profile_label') != 'Balanced Growth':
        special_focus_inputs.append(growth_profile.get('profile_label'))
    focus_tokens = _sanitize_special_focus(special_focus_inputs)

    age_group_key = 'default'
    target_context = {
        'energy': 0,
        'protein': 0,
        'fat': 0,
        'calcium': 0,
        'iron': 0,
        'zinc': 0,
        'vitamin_a': 0,
        'vitamin_c': 0,
        'vitamin_d': 0,
        'iodine': 0,
        'water': 0,
        'age_stage': 'General',
        'gender_label': gender.lower(),
        'age_months': age_months,
        'growth_profile': growth_profile.get('profile_label', 'Balanced Growth')
    }

    if rda_targets:
        age_group_key = rda_targets.get('age_group', 'default')
        energy = int(growth_profile.get('daily_energy_target') or float(rda_targets.get('energy_kcal', 0)))
        protein = int(growth_profile.get('daily_protein_target') or float(rda_targets.get('protein_g', 0)))
        fat = int(float(rda_targets.get('fat_g', 0)))
        calcium = int(float(rda_targets.get('calcium_mg', 0)))
        iron = int(float(rda_targets.get('iron_mg', 0)))
        zinc = int(float(rda_targets.get('zinc_mg', 0)))
        vitamin_a = int(float(rda_targets.get('vitamin_a_mcg', 0)))
        vitamin_c = int(float(rda_targets.get('vitamin_c_mg', 0)))
        vitamin_d = int(float(rda_targets.get('vitamin_d_IU', 0)))
        iodine = int(float(rda_targets.get('iodine_mcg', 0)))
        water = int(float(rda_targets.get('water_ml', 0)))
        age_stage_label = age_group_key.replace('_', ' ').replace('  ', ' ').title()
        target_context.update({
            'energy': energy,
            'protein': protein,
            'fat': fat,
            'calcium': calcium,
            'iron': iron,
            'zinc': zinc,
            'vitamin_a': vitamin_a,
            'vitamin_c': vitamin_c,
            'vitamin_d': vitamin_d,
            'iodine': iodine,
            'water': water,
            'age_stage': age_stage_label
        })
    else:
        target_context.update({
            'energy': int(growth_profile.get('daily_energy_target', 0)),
            'protein': int(growth_profile.get('daily_protein_target', 0))
        })

    plan = _build_age_sensitive_plan(age_group_key, target_context, replacements, focus_tokens, condition_lower)
    allergy_text = allergy if allergy not in ('', 'None', None) else 'no allergy restrictions'
    summary = f"Weekly plan uses age guidance plus the current measurements ({weight_kg:.1f} kg, {height_cm:.1f} cm) for a {age_months}-month-old {gender.lower()} child with {allergy_text}."
    if growth_profile.get('measurement_note'):
        summary = f"{summary} {growth_profile.get('measurement_note')}"
    if focus_tokens:
        summary = f"{summary} Focus: {' · '.join(focus_tokens)}."
    else:
        summary = f"{summary} Focus: routine growth monitoring."
    return plan, summary


def calendar_entries_from_plan(plan, start_date=None):
    start_date = start_date or timezone.now().date()
    entries = []
    for idx, entry in enumerate(plan):
        entry_date = start_date + timedelta(days=idx)
        entries.append({
            'date': entry_date.isoformat(),
            'day_label': entry['day_label'],
            'overview': entry['overview'],
            'meals': entry['meals']
        })
    return entries


def fetch_calendar_meal_plan(child, age_months, gender, allergy, condition):
    plan, summary = generate_weekly_plan(child, age_months, gender, allergy, condition)
    entries = calendar_entries_from_plan(plan)
    return entries, summary
