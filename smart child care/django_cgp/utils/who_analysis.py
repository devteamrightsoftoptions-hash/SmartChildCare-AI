"""
WHO Growth Standards Analysis Utility
Automatic Z-Score calculation and health recommendations
"""

def calculate_z_score(observed, median, sd):
    """
    Calculate Z-score for growth parameters
    
    Args:
        observed: Measured value (height/weight)
        median: WHO reference median value
        sd: WHO reference standard deviation
    
    Returns:
        float: Z-score
    """
    if sd == 0:
        return 0
    return (observed - median) / sd

def height_category(z):
    """
    Determine height category based on Z-score
    
    Args:
        z: Z-score for height
    
    Returns:
        str: Category (STUNTED, TALL, NORMAL)
    """
    if z < -2:
        return "STUNTED"
    elif z > 2:
        return "TALL"
    else:
        return "NORMAL"

def weight_category(z):
    """
    Determine weight category based on Z-score
    
    Args:
        z: Z-score for weight
    
    Returns:
        str: Category (UNDERWEIGHT, OVERWEIGHT, NORMAL)
    """
    if z < -2:
        return "UNDERWEIGHT"
    elif z > 2:
        return "OVERWEIGHT"
    else:
        return "NORMAL"

# Simple category labels for UI display
CATEGORY_LABELS = {
    "STUNTED": "STUNTED",
    "TALL": "TALL", 
    "NORMAL": "NORMAL",
    "UNDERWEIGHT": "UNDERWEIGHT",
    "OVERWEIGHT": "OVERWEIGHT"
}

# Height recommendations by category
HEIGHT_RECOMMENDATIONS = {
    "NORMAL": [
        "Ensure daily protein intake.",
        "Maintain 10–13 hours sleep.",
        "Monitor growth every 3–6 months."
    ],
    "STUNTED": [
        "Improve protein and micronutrient intake.",
        "Ensure Vitamin D and calcium sources.",
        "Consult pediatrician for growth evaluation."
    ],
    "TALL": [
        "Maintain balanced diet.",
        "Monitor proportional growth.",
        "Consult doctor if developmental concerns exist."
    ]
}

# Weight recommendations by category
WEIGHT_RECOMMENDATIONS = {
    "NORMAL": [
        "Maintain balanced meals daily.",
        "Encourage 60 minutes active play.",
        "Track weight monthly."
    ],
    "UNDERWEIGHT": [
        "Provide energy-dense meals.",
        "Offer small frequent meals.",
        "Monitor weight monthly."
    ],
    "OVERWEIGHT": [
        "Avoid sugary drinks and snacks.",
        "Increase vegetables and fruits.",
        "Ensure daily physical activity."
    ]
}

def automatic_health_analysis(child_data, who_data):
    """
    Complete automatic health analysis with Z-scores and recommendations
    
    Args:
        child_data: dict with 'height' and 'weight'
        who_data: dict with WHO reference values
    
    Returns:
        dict: Complete analysis with z-scores, categories, and recommendations
    """
    # Calculate Z-scores
    height_z = calculate_z_score(
        child_data["height"],
        who_data["median_height"],
        who_data["sd_height"]
    )

    weight_z = calculate_z_score(
        child_data["weight"],
        who_data["median_weight"],
        who_data["sd_weight"]
    )

    # Determine categories
    h_category = height_category(height_z)
    w_category = weight_category(weight_z)

    return {
        "height_z_score": round(height_z, 2),
        "weight_z_score": round(weight_z, 2),
        "height_category": h_category,
        "weight_category": w_category,
        "height_category_label": CATEGORY_LABELS[h_category],
        "weight_category_label": CATEGORY_LABELS[w_category],
        "height_recommendation": HEIGHT_RECOMMENDATIONS[h_category][:3],
        "weight_recommendation": WEIGHT_RECOMMENDATIONS[w_category][:3]
    }

def get_ui_response_format(child_data, who_data):
    """
    Get analysis in UI-friendly format with two boxes
    
    Args:
        child_data: dict with 'height' and 'weight'
        who_data: dict with WHO reference values
    
    Returns:
        dict: UI-ready response with height and weight boxes
    """
    analysis = automatic_health_analysis(child_data, who_data)
    
    return {
        "height_box": {
            "category": analysis["height_category"],
            "category_label": analysis["height_category_label"],
            "z_score": analysis["height_z_score"],
            "points": analysis["height_recommendation"]
        },
        "weight_box": {
            "category": analysis["weight_category"],
            "category_label": analysis["weight_category_label"],
            "z_score": analysis["weight_z_score"],
            "points": analysis["weight_recommendation"]
        }
    }
