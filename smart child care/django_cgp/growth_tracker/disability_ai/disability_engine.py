def _normalize_text(value):
    if value is None:
        return ""
    return str(value).strip().lower()


def _detect_condition(condition_text):
    """
    Best-effort mapping from free-text profile fields (disabilities/medical_conditions)
    into a known condition key for rule-based recommendations.
    """
    text = _normalize_text(condition_text)
    if not text or text in {"none", "na", "n/a", "nil"}:
        return "none"

    # Common synonyms / substrings (free-text safe)
    if "autism" in text or "asd" in text or "autistic" in text:
        return "autism"
    if "cerebral palsy" in text or "cp" in text:
        return "cerebral_palsy"
    if "down syndrome" in text or "downs syndrome" in text or "trisomy 21" in text:
        return "down_syndrome"
    if "hearing" in text or "deaf" in text or "hard of hearing" in text:
        return "hearing_impairment"
    if "vision" in text or "visual" in text or "blind" in text or "low vision" in text:
        return "visual_impairment"

    return "other"


def disability_care(age, condition, symptoms=None, therapy_status=None):
    """
    Rule-based disability care recommendations.

    Parameters are intentionally flexible so we can pass real profile text from the UI
    without requiring a trained dataset.
    """
    age_months = 0
    try:
        age_months = int(float(age))
    except Exception:
        age_months = 0

    key = _detect_condition(condition)
    symptoms_text = _normalize_text(symptoms)
    therapy_text = _normalize_text(therapy_status)

    recommendations = {
        "condition_key": key,
        "therapy": "Consult a pediatric specialist and early intervention team",
        "activities": "Monitor developmental milestones and engage in general sensory play",
        "parent_guidance": "Schedule a comprehensive medical evaluation and document behavior and progress",
        "medical_alert": "Seek urgent care if seizures, breathing difficulty, severe dehydration, or sudden regression occurs.",
    }

    if key == "autism":
        recommendations.update({
            "therapy": "Speech therapy and behavioral therapy (ABA); occupational therapy for sensory needs",
            "activities": "Short structured social play, communication games, sensory-friendly routines",
            "parent_guidance": "Use predictable routines, visual schedules, and positive reinforcement; reduce screen time",
            "medical_alert": "Urgent review if loss of language/social skills, self-injury, or sleep/feeding issues worsen.",
        })
    elif key == "cerebral_palsy":
        recommendations.update({
            "therapy": "Physical therapy + occupational therapy; speech/swallow therapy if feeding is difficult",
            "activities": "Gentle strengthening, stretching, balance work, and adaptive play daily",
            "parent_guidance": "Focus on positioning, safe mobility, and consistent home exercises; track pain/spasms",
            "medical_alert": "Urgent review if aspiration/choking, uncontrolled spasticity pain, or sudden weakness develops.",
        })
    elif key == "down_syndrome":
        recommendations.update({
            "therapy": "Speech therapy + developmental therapy; physio for motor skills",
            "activities": "Fine-motor games, early language stimulation, interactive play with repetition",
            "parent_guidance": "Keep regular hearing/vision checks and developmental follow-ups; encourage social learning",
            "medical_alert": "Urgent review for poor feeding, blue spells, repeated chest infections, or low activity.",
        })
    elif key == "hearing_impairment":
        recommendations.update({
            "therapy": "Audiology support + speech therapy; consider early amplification (hearing aids/implants)",
            "activities": "Sign/gesture learning, face-to-face interaction, sound recognition games as advised",
            "parent_guidance": "Use visual cues, reduce background noise, and follow audiology appointments closely",
            "medical_alert": "Urgent review for sudden hearing loss, ear discharge with fever, or severe ear pain.",
        })
    elif key == "visual_impairment":
        recommendations.update({
            "therapy": "Vision rehab/orientation & mobility training; early intervention vision stimulation",
            "activities": "Tactile play, auditory games, high-contrast objects, and safe exploration",
            "parent_guidance": "Describe the environment, keep layouts consistent, and ensure home safety",
            "medical_alert": "Urgent review for sudden vision change, eye pain, or white pupil reflection.",
        })

    # Small, age-aware nudges (0-5 years)
    if 0 <= age_months <= 12:
        recommendations["parent_guidance"] += " Prioritize feeding, sleep routines, and early stimulation in short sessions."
    elif 13 <= age_months <= 36:
        recommendations["parent_guidance"] += " Use play-based learning and repeat skills daily for consistency."
    elif 37 <= age_months <= 60:
        recommendations["parent_guidance"] += " Support preschool readiness with communication, self-care, and social skills."

    # If parent typed clear red-flag symptoms, strengthen alert text.
    if any(flag in symptoms_text for flag in ["seizure", "convulsion", "not breathing", "turning blue", "unresponsive"]):
        recommendations["medical_alert"] = "Emergency: seek immediate medical care for seizure/blue spells/unresponsiveness."

    # If therapy already ongoing, reinforce adherence.
    if therapy_text and therapy_text not in {"none", "no", "not started"}:
        recommendations["parent_guidance"] += " Continue therapy consistently and share progress with your therapist monthly."

    return recommendations
