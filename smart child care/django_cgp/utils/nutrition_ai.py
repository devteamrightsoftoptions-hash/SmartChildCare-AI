import pickle
import re
import sys
import traceback
from pathlib import Path

import numpy as np


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "ml-models" / "nutrition"
PLAN_FIELD_ORDER = ("Breakfast", "Snack", "Lunch", "Evening", "Dinner", "Calories", "Protein", "Recommendation")


def _register_numpy_pickle_aliases():
    """
    Older pickle files may reference numpy internals via `numpy._core.*`.
    Newer/runtime environments may only expose `numpy.core.*`.
    """
    core_module = getattr(np, "core", None)
    if core_module is None:
        return

    sys.modules.setdefault("numpy._core", core_module)

    for submodule_name in ("multiarray", "numeric", "umath", "_multiarray_umath"):
        alias_name = f"numpy._core.{submodule_name}"
        target_module = getattr(core_module, submodule_name, None)
        if target_module is not None:
            sys.modules.setdefault(alias_name, target_module)


def _safe_pickle_load(file_obj):
    _register_numpy_pickle_aliases()
    return pickle.load(file_obj)


def _normalize_text(value):
    return str(value or "").strip().lower()


def _contains_any(text, keywords):
    normalized = _normalize_text(text)
    return any(keyword in normalized for keyword in keywords)


def _compose_diet_plan(fields):
    plan_parts = []
    for field_name in PLAN_FIELD_ORDER:
        value = str(fields.get(field_name, "") or "").strip()
        if value:
            plan_parts.append(f"{field_name}: {value}")
    return " | ".join(plan_parts)


def _extract_plan_fields(plan_text):
    extracted = {}
    normalized_text = str(plan_text or "")
    for field_name in PLAN_FIELD_ORDER:
        pattern = rf"{field_name}\s*:\s*([^|]+)"
        match = re.search(pattern, normalized_text, re.IGNORECASE)
        if match:
            extracted[field_name] = match.group(1).strip()
    return extracted


def _parse_numeric_value(value):
    match = re.search(r"(\d+(?:\.\d+)?)", str(value or ""))
    return float(match.group(1)) if match else None


def _safe_float(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def _calculate_bmi(height_cm, weight_kg):
    height_cm = _safe_float(height_cm)
    weight_kg = _safe_float(weight_kg)
    if height_cm <= 0 or weight_kg <= 0:
        return 0.0
    height_m = height_cm / 100
    if height_m <= 0:
        return 0.0
    return round(weight_kg / (height_m * height_m), 2)


def _calculate_z_score(observed, median, sd):
    observed = _safe_float(observed)
    median = _safe_float(median)
    sd = _safe_float(sd)
    if sd <= 0:
        return None
    return round((observed - median) / sd, 2)


def _get_who_reference_row(age_months, gender):
    try:
        from growth_tracker.models import WHOReference
    except Exception:
        return None

    gender_value = str(gender or "").strip().lower()
    if not gender_value:
        return None

    exact_row = WHOReference.objects.filter(gender=gender_value, age_months=age_months).first()
    if exact_row:
        return exact_row

    closest_row = WHOReference.objects.filter(gender=gender_value, age_months__lte=age_months).order_by('-age_months').first()
    if closest_row:
        return closest_row

    return WHOReference.objects.filter(gender=gender_value).order_by('age_months').first()


def _get_age_only_targets(age_months, health_condition=""):
    age_months = int(float(age_months or 0))
    condition_text = _normalize_text(health_condition)

    if age_months <= 6:
        calories = 650
        protein = 12
    elif age_months <= 12:
        calories = 850
        protein = 15
    elif age_months <= 36:
        calories = 1100
        protein = 17
    else:
        calories = 1280
        protein = 19

    if _contains_any(condition_text, ["underweight", "low weight", "malnutrition"]):
        calories += 100
        protein += 1
    elif _contains_any(condition_text, ["overweight", "obesity"]):
        calories -= 80

    return calories, protein


def get_personalized_nutrition_profile(age_months, weight_kg, height_cm, gender, health_condition=""):
    age_months = int(float(age_months or 0))
    weight_kg = _safe_float(weight_kg)
    height_cm = _safe_float(height_cm)
    base_calories, base_protein = _get_age_only_targets(age_months, health_condition)

    profile = {
        "daily_energy_target": base_calories,
        "daily_protein_target": base_protein,
        "current_bmi": _calculate_bmi(height_cm, weight_kg),
        "profile_label": "Balanced Growth",
        "measurement_note": "Meals follow age-based guidance with the latest available growth measurements.",
        "meal_portion_mode": "balanced",
        "height_z_score": None,
        "weight_z_score": None,
        "bmi_z_score": None,
        "height_status": "measurement_pending",
        "weight_status": "measurement_pending",
        "bmi_status": "measurement_pending",
    }

    if height_cm <= 0 or weight_kg <= 0:
        return profile

    who_row = _get_who_reference_row(age_months, gender)
    height_z = None
    weight_z = None
    bmi_z = None

    if who_row:
        height_z = _calculate_z_score(height_cm, getattr(who_row, "median_height", 0), getattr(who_row, "sd_height", 0))
        weight_z = _calculate_z_score(weight_kg, getattr(who_row, "median_weight", 0), getattr(who_row, "sd_weight", 0))
        if getattr(who_row, "median_bmi", None) is not None and getattr(who_row, "sd_bmi", None) is not None:
            bmi_z = _calculate_z_score(profile["current_bmi"], who_row.median_bmi, who_row.sd_bmi)

    profile["height_z_score"] = height_z
    profile["weight_z_score"] = weight_z
    profile["bmi_z_score"] = bmi_z

    if bmi_z is not None:
        if bmi_z <= -1.0:
            profile["bmi_status"] = "lean"
        elif bmi_z >= 1.0:
            profile["bmi_status"] = "high_bmi"
        else:
            profile["bmi_status"] = "balanced_bmi"
    else:
        bmi_value = profile["current_bmi"]
        if bmi_value and bmi_value < 14.2:
            profile["bmi_status"] = "lean"
        elif bmi_value and bmi_value > 17.2:
            profile["bmi_status"] = "high_bmi"
        else:
            profile["bmi_status"] = "balanced_bmi"

    if height_z is not None:
        if height_z <= -1.0:
            profile["height_status"] = "below_height_curve"
        elif height_z >= 1.0:
            profile["height_status"] = "above_height_curve"
        else:
            profile["height_status"] = "on_height_curve"

    if weight_z is not None:
        if weight_z <= -1.0:
            profile["weight_status"] = "below_weight_curve"
        elif weight_z >= 1.0:
            profile["weight_status"] = "above_weight_curve"
        else:
            profile["weight_status"] = "on_weight_curve"

    if profile["bmi_status"] == "lean" or profile["weight_status"] == "below_weight_curve":
        profile["daily_energy_target"] = base_calories + 120
        profile["daily_protein_target"] = base_protein + 2
        profile["profile_label"] = "Catch-Up Growth Support"
        profile["measurement_note"] = "Current weight-height pattern suggests slightly denser meals and one richer snack to support catch-up growth."
        profile["meal_portion_mode"] = "higher_energy"
    elif profile["bmi_status"] == "high_bmi" or profile["weight_status"] == "above_weight_curve":
        profile["daily_energy_target"] = max(base_calories - 90, 900)
        profile["daily_protein_target"] = base_protein
        profile["profile_label"] = "Portion-Smart Balance"
        profile["measurement_note"] = "Current weight-height pattern suggests lighter added fats and sugars while keeping protein and vegetables steady."
        profile["meal_portion_mode"] = "lighter_energy"
    elif profile["height_status"] == "below_height_curve":
        profile["daily_energy_target"] = base_calories + 40
        profile["daily_protein_target"] = base_protein + 1
        profile["profile_label"] = "Linear Growth Support"
        profile["measurement_note"] = "Current height trend suggests steady protein, calcium, and iron support without overly large portions."
        profile["meal_portion_mode"] = "linear_growth"

    return profile


def _get_daily_targets(age_months, health_condition="", weight_kg=0, height_cm=0, gender=""):
    profile = get_personalized_nutrition_profile(age_months, weight_kg, height_cm, gender, health_condition)
    return profile["daily_energy_target"], profile["daily_protein_target"]


def _build_recommendation_text(age_months, allergy_text, condition_text, growth_profile=None):
    recommendations = []
    growth_profile = growth_profile or {}
    profile_label = growth_profile.get("profile_label", "")

    if profile_label == "Catch-Up Growth Support":
        recommendations.append("Current weight-height pattern needs slightly denser meals with steady protein, calcium, and one richer snack.")
    elif profile_label == "Portion-Smart Balance":
        recommendations.append("Current weight-height pattern needs vegetables-first plates with lighter added fats and careful snack portions.")
    elif profile_label == "Linear Growth Support":
        recommendations.append("Current weight-height pattern needs regular protein, dairy or calcium alternatives, and iron-rich foods for steady height support.")

    if _contains_any(condition_text, ["anemia", "low hemoglobin", "iron"]):
        recommendations.append("Pair dal, ragi, spinach, or lean chicken with lemon, orange, or guava for better iron absorption.")
        recommendations.append("Keep milk and curd about 1 to 2 hours away from iron-rich meals when possible.")
    elif int(float(age_months or 0)) >= 12:
        recommendations.append("Include 1 teaspoon of flaxseed or mixed seed powder daily for healthy fats and omega-3 support.")
        recommendations.append("Keep at least 1/2 cup vegetables at lunch and dinner for fiber and micronutrient coverage.")
        recommendations.append("Aim for about 1 to 1.2 liters of total fluids across the day.")

    if _contains_any(condition_text, ["underweight", "low weight", "malnutrition"]):
        recommendations.append("Add one extra healthy snack like banana, curd, avocado, or roasted makhana between meals.")
    elif _contains_any(condition_text, ["overweight", "obesity"]):
        recommendations.append("Keep added sugar and extra ghee light, and encourage daily active play.")
    elif _contains_any(condition_text, ["diabetes", "high sugar"]):
        recommendations.append("Avoid sweetened drinks and keep jaggery, honey, and desserts very small.")

    if _contains_any(allergy_text, ["milk", "dairy", "lactose"]):
        recommendations.append("Use fortified soy or other dairy-free calcium options if milk products are not tolerated.")

    if _contains_any(allergy_text, ["wheat", "gluten"]):
        recommendations.append("Choose rice, ragi, jowar, or bajra instead of wheat-based meals.")

    if _contains_any(allergy_text, ["egg"]):
        recommendations.append("Use dal, paneer, tofu, or chicken as the main protein instead of eggs.")

    if not recommendations:
        if int(float(age_months or 0)) <= 12:
            recommendations.append("Offer small, frequent feeds and introduce one new food at a time.")
        else:
            recommendations.append("Keep meals balanced with grains, protein, vegetables, fruit, and enough water.")

    return " ".join(recommendations[:4])


def _build_balanced_diet_plan(age_months, weight_kg, height_cm, gender, allergy_type, health_condition):
    age_months = int(float(age_months or 0))
    allergy_text = _normalize_text(allergy_type)
    condition_text = _normalize_text(health_condition)
    growth_profile = get_personalized_nutrition_profile(age_months, weight_kg, height_cm, gender, health_condition)
    calories = growth_profile["daily_energy_target"]
    protein = growth_profile["daily_protein_target"]
    meal_portion_mode = growth_profile.get("meal_portion_mode", "balanced")

    if age_months <= 6:
        fields = {
            "Breakfast": "Breast milk or formula feed with vitamin D support if prescribed",
            "Lunch": "Breast milk or formula with soft rice cereal or mashed banana if solids have started",
            "Dinner": "Breast milk or formula with moong dal water or vegetable puree as advised",
        }
    elif age_months <= 12:
        fields = {
            "Breakfast": "Ragi or oats porridge with mashed banana",
            "Snack": "Fruit puree or curd if tolerated",
            "Lunch": "Soft khichdi with moong dal, vegetables, and a little ghee",
            "Dinner": "Idli or soft rice with dal and mashed seasonal vegetables",
        }
    elif age_months <= 36:
        fields = {
            "Breakfast": "Vegetable upma or oats porridge with curd",
            "Snack": "Banana or papaya with roasted chana powder",
            "Lunch": "Rice with dal, mixed vegetable sabzi, and curd",
            "Dinner": "Soft chapati with paneer or dal and a vegetable side",
        }
    else:
        fields = {
            "Breakfast": "3/4 cup daliya cooked in milk with 1 tsp jaggery and 1 tsp seed powder",
            "Snack": "1 small orange with roasted makhana",
            "Lunch": "1/2 cup cooked rice with 1/2 cup dal, 40 g soft paneer curry, 1/2 cup cooked vegetables, 1/4 cup curd, and 1 tsp ghee",
            "Dinner": "2 small idlis with 1/2 cup dal-rich sambar and 1/2 cup vegetable side",
        }

    if meal_portion_mode == "higher_energy" and age_months >= 36:
        fields["Breakfast"] = "3/4 cup daliya cooked in milk with 1 tsp jaggery, 1 tsp seed powder, and a few banana slices"
        fields["Snack"] = "1/2 banana with roasted makhana and curd"
        fields["Lunch"] = "1/2 cup cooked rice with 1/2 cup dal, 45 g soft paneer or chicken, 1/2 cup cooked vegetables, 1/4 cup curd, and 1 tsp ghee"
        fields["Dinner"] = "2 small idlis with 3/4 cup dal-rich sambar and 1/2 cup vegetable side"
    elif meal_portion_mode == "lighter_energy" and age_months >= 36:
        fields["Breakfast"] = "3/4 cup vegetable daliya cooked in milk with 1 tsp seed powder"
        fields["Snack"] = "1 small guava with roasted chana"
        fields["Lunch"] = "1/2 cup cooked rice with 1/2 cup dal, 35 g paneer or chicken, 1/2 cup cooked vegetables, and 1/4 cup curd"
        fields["Dinner"] = "2 small idlis with 1/2 cup vegetable-rich sambar and 1/2 cup vegetable side"
    elif meal_portion_mode == "linear_growth" and age_months >= 36:
        fields["Breakfast"] = "3/4 cup ragi porridge cooked in milk with 1 tsp jaggery and 1 tsp seed powder"
        fields["Snack"] = "1 small orange with roasted chana"
        fields["Lunch"] = "1/2 cup cooked rice with 1/2 cup dal palak, 40 g paneer, 1/2 cup cooked vegetables, 1/4 cup curd, and 1 tsp ghee"
        fields["Dinner"] = "2 small idlis with 1/2 cup dal-rich sambar and 1/2 cup vegetable side"

    if _contains_any(condition_text, ["anemia", "low hemoglobin", "iron"]):
        fields["Breakfast"] = "3/4 cup ragi porridge with milk, 1 tsp jaggery, and 1 tsp seed powder"
        fields["Snack"] = "1 small guava with roasted chana"
        fields["Lunch"] = "1/2 cup cooked rice with 1/2 cup dal palak, 40 g soft paneer cubes, 1/2 cup cooked vegetables, lemon, and 1 tsp ghee"
        fields["Dinner"] = "2 small idlis with 1/2 cup dal-rich sambar and 1/2 cup vegetable side"

    if _contains_any(condition_text, ["underweight", "low weight", "malnutrition"]):
        if "Snack" in fields:
            fields["Snack"] = "1/2 banana with curd and roasted makhana"
        fields["Breakfast"] = fields["Breakfast"] + " plus a few banana slices if appetite allows"

    if _contains_any(condition_text, ["overweight", "obesity", "diabetes", "high sugar"]):
        fields["Breakfast"] = fields["Breakfast"].replace(" with 1 tsp jaggery and 1 tsp seed powder", " with 1 tsp seed powder")
        if "Snack" in fields:
            fields["Snack"] = "Guava slices with roasted makhana and water"

    if _contains_any(allergy_text, ["milk", "dairy", "lactose"]):
        for key in list(fields.keys()):
            fields[key] = (
                fields[key]
                .replace("milk", "fortified soy milk")
                .replace("curd", "coconut yogurt")
                .replace("paneer", "tofu")
            )

    if _contains_any(allergy_text, ["egg"]):
        for key in list(fields.keys()):
            fields[key] = fields[key].replace("egg or ", "").replace("eggs", "tofu or dal")

    if _contains_any(allergy_text, ["wheat", "gluten"]):
        for key in list(fields.keys()):
            fields[key] = (
                fields[key]
                .replace("Daliya", "Ragi")
                .replace("daliya", "ragi")
                .replace("chapati", "jowar roti")
            )

    if _contains_any(allergy_text, ["nut", "peanut", "almond", "cashew"]):
        for key in list(fields.keys()):
            fields[key] = fields[key].replace("and seed powder", "and roasted seed powder")
            fields[key] = fields[key].replace("roasted chana powder", "roasted chana")

    fields["Calories"] = f"{calories} kcal"
    fields["Protein"] = f"{protein}g"
    fields["Recommendation"] = _build_recommendation_text(age_months, allergy_text, condition_text, growth_profile)
    return _compose_diet_plan(fields)


def _prediction_needs_fallback(plan_text, age_months, weight_kg, height_cm, gender, allergy_type, health_condition):
    fields = _extract_plan_fields(plan_text)
    if not fields.get("Breakfast") or not fields.get("Lunch") or not fields.get("Dinner"):
        return True

    target_calories, target_protein = _get_daily_targets(age_months, health_condition, weight_kg, height_cm, gender)
    calories = _parse_numeric_value(fields.get("Calories"))
    protein = _parse_numeric_value(fields.get("Protein"))
    allergy_text = _normalize_text(allergy_type)
    condition_text = _normalize_text(health_condition)

    if calories is not None and abs(calories - target_calories) > 180:
        return True
    if protein is not None and (protein < max(8, target_protein - 4) or protein > target_protein + 5):
        return True

    breakfast_text = fields.get("Breakfast", "")
    lunch_text = fields.get("Lunch", "")
    all_text = " ".join(fields.values())

    if int(float(age_months or 0)) >= 36:
        if _contains_any(breakfast_text, ["jaggery", "honey"]) and _contains_any(breakfast_text, ["ghee"]):
            return True
        if _contains_any(lunch_text, ["biryani"]):
            return True
        if any(" or " in meal_text for meal_text in [fields.get("Breakfast", "").lower(), fields.get("Snack", "").lower(), fields.get("Lunch", "").lower(), fields.get("Dinner", "").lower()]):
            return True

    if _contains_any(allergy_text, ["egg"]) and _contains_any(all_text, ["egg"]):
        return True
    if _contains_any(allergy_text, ["milk", "dairy", "lactose"]) and _contains_any(all_text, ["milk", "curd", "paneer"]):
        return True
    if _contains_any(condition_text, ["diabetes", "high sugar"]) and _contains_any(all_text, ["jaggery", "honey", "sugar"]):
        return True

    return False


def _build_fallback_diet_plan(age_months, weight_kg, height_cm, gender, allergy_type, health_condition):
    return _build_balanced_diet_plan(age_months, weight_kg, height_cm, gender, allergy_type, health_condition)


def _normalize_predicted_plan(plan_text, age_months, weight_kg, height_cm, gender, allergy_type, health_condition):
    balanced_plan = _build_balanced_diet_plan(age_months, weight_kg, height_cm, gender, allergy_type, health_condition)
    if _prediction_needs_fallback(plan_text, age_months, weight_kg, height_cm, gender, allergy_type, health_condition):
        return balanced_plan

    fields = _extract_plan_fields(plan_text)
    fallback_fields = _extract_plan_fields(balanced_plan)
    target_calories, target_protein = _get_daily_targets(age_months, health_condition, weight_kg, height_cm, gender)

    for meal_name in ("Breakfast", "Snack", "Lunch", "Evening", "Dinner"):
        if not fields.get(meal_name):
            fields[meal_name] = fallback_fields.get(meal_name, "")

    fields["Calories"] = f"{target_calories} kcal"
    fields["Protein"] = f"{target_protein}g"
    if not fields.get("Recommendation"):
        fields["Recommendation"] = fallback_fields.get("Recommendation", "")

    return _compose_diet_plan(fields)


def load_nutrition_components():
    try:
        with open(MODEL_DIR / "nutrition_model.pkl", "rb") as f:
            model = _safe_pickle_load(f)
        with open(MODEL_DIR / "encoders.pkl", "rb") as f:
            encoders = _safe_pickle_load(f)
        with open(MODEL_DIR / "scaler.pkl", "rb") as f:
            scaler = _safe_pickle_load(f)
        with open(MODEL_DIR / "features.pkl", "rb") as f:
            features = _safe_pickle_load(f)
        return model, encoders, scaler, features
    except Exception as e:
        print(f"Error loading nutrition model components: {e}")
        if "numpy._core" not in str(e):
            traceback.print_exc()
        return None, None, None, None


def predict_diet(age_months, weight_kg, height_cm, gender, allergy_type, health_condition):
    fallback_diet = _build_fallback_diet_plan(age_months, weight_kg, height_cm, gender, allergy_type, health_condition)
    model, encoders, scaler, features = load_nutrition_components()
    if model is None or encoders is None or scaler is None or features is None:
        return fallback_diet

    try:
        feature_values = {
            "age_months": float(age_months),
            "weight_kg": float(weight_kg),
            "height_cm": float(height_cm or 0),
            "gender": str(gender),
            "allergy_type": str(allergy_type),
            "health_condition": str(health_condition),
        }

        input_data = []
        for feature in features:
            if feature in {"age_months", "weight_kg", "height_cm"}:
                input_data.append(feature_values[feature])
            elif feature in encoders:
                encoder = encoders[feature]
                value = feature_values.get(feature, "")
                if value not in encoder.classes_:
                    print(f"Warning: {value} not in encoder classes for {feature}")
                    value = encoder.classes_[0]
                input_data.append(encoder.transform([value])[0])

        input_array = np.array([input_data])
        input_scaled = scaler.transform(input_array)
        prediction_encoded = model.predict(input_scaled)
        diet_plan = encoders["diet_plan"].inverse_transform(prediction_encoded)
        return _normalize_predicted_plan(
            diet_plan[0],
            age_months,
            weight_kg,
            height_cm,
            gender,
            allergy_type,
            health_condition,
        )
    except Exception as e:
        print(f"Error generating nutrition prediction: {e}")
        traceback.print_exc()
        return fallback_diet
