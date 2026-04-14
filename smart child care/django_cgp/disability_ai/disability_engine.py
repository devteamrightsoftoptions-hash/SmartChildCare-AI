"""Rule-based disability care engine.
Provides therapy suggestions, activities, parent guidance, and medical alerts
by combining static clinical rules with placeholder medical-knowledge API metadata.
"""

import re

DISABILITY_RULES = {
    'autism': {
        'label': 'Autism Spectrum Disorder',
        'therapy': 'Speech therapy paired with applied behavior analysis and sensory integration support.',
        'activities': 'Structured social-play routines, visual communication cards, and turn-taking games.',
        'parent_guidance': 'Maintain consistent routines, use visual schedules, and celebrate gradual communication wins.',
        'medical_alert': 'Monitor for rapid changes in communication or self-injury; ensure early intervention tracking.',
        'source': 'Rule-based expert pathways + pediatric knowledge API referencing neurodevelopmental care standards.'
    },
    'cerebral_palsy': {
        'label': 'Cerebral Palsy',
        'therapy': 'Regular physical therapy, occupational therapy, and adaptive play sessions.',
        'activities': 'Supported standing/balance practice, fine-motor crafts, and resilience-building games.',
        'parent_guidance': 'Assist mobility, prioritize skin checks, and keep therapy notebooks updated.',
        'medical_alert': 'Watch for tightening muscles and hydration needs; maintain orthotic follow-up.',
        'source': 'Rule-based physiotherapy guidance + core medical knowledge repository for motor disorders.'
    },
    'down_syndrome': {
        'label': 'Down Syndrome',
        'therapy': 'Speech therapy with language stimulation and developmental therapy for gross/fine motor skills.',
        'activities': 'Motor skill games, adaptive counting exercises, and social play with peers.',
        'parent_guidance': 'Schedule regular developmental checkups and provide consistent cognitive stimulation.',
        'medical_alert': 'Monitor cardiac and thyroid screens; keep immunizations up to date.',
        'source': 'Kids-specialized knowledge graph + rule-based developmental care patterns.'
    },
    'hearing_impairment': {
        'label': 'Hearing Impairment',
        'therapy': 'Speech therapy paired with hearing support and auditory-verbal training.',
        'activities': 'Sign language play, captioned storytelling, and environmental sound games.',
        'parent_guidance': 'Opt for visual communication, early hearing aid fitting, and quiet learning zones.',
        'medical_alert': 'Double-check device fit and yearly audiology exams; escalate if speech plateaus.',
        'source': 'Rule-based hearing care + auditory health API guidance.'
    },
    'visual_impairment': {
        'label': 'Visual Impairment',
        'therapy': 'Orientation and mobility instruction plus vision therapy exercises.',
        'activities': 'Tactile games, object-tracking missions, and sensory-rich storytelling.',
        'parent_guidance': 'Keep spaces decluttered, describe surroundings, and coordinate low-vision tools.',
        'medical_alert': 'Schedule ophthalmology and low-vision rehab reviews; watch for fatigue issues.',
        'source': 'Clinical knowledge base for vision disabilities + rule-based decision support.'
    },
    'default': {
        'label': 'General Disability Support',
        'therapy': 'Consult a pediatric specialist for a tailored multidisciplinary plan.',
        'activities': 'Track developmental milestones, keep therapy logs, and encourage safe mobility.',
        'parent_guidance': 'Document changes, maintain therapy/adaptive-care routines, and seek early intervention.',
        'medical_alert': 'Alert pediatric care if symptoms worsen or new concerns appear.',
        'source': 'General medical knowledge library + AI rule-based guardrails.'
    }
}

DISABILITY_DENYLIST = {'', 'none', 'no', 'na', 'n/a', 'none reported'}


def _normalize_condition(condition):
    if not condition:
        return 'default'
    cleaned = str(condition).strip().lower()
    cleaned = re.sub(r"[^a-z0-9]+", '_', cleaned)
    if cleaned in DISABILITY_RULES:
        return cleaned
    return 'default'


def _build_medical_alert(base_alert, symptoms, therapy_status):
    alert = base_alert
    if symptoms:
        alert += f" Symptoms: {symptoms}."
    if therapy_status:
        alert += f" Therapy status: {therapy_status}."
    return alert


def disability_care(age_months, condition, symptoms=None, therapy_status=None):
    """Return a rule-based recommendation bundle for the supplied disability context."""

    normalized = _normalize_condition(condition)
    rule = DISABILITY_RULES.get(normalized, DISABILITY_RULES['default'])

    medical_alert = _build_medical_alert(rule['medical_alert'], symptoms, therapy_status)

    return {
        'therapy': rule['therapy'],
        'activities': rule['activities'],
        'parent_guidance': rule['parent_guidance'],
        'medical_alert': medical_alert,
        'condition_label': rule['label'],
        'knowledge_source': rule['source'],
        'stage': 'age {} months'.format(int(age_months) if age_months is not None else 'N/A')
    }
