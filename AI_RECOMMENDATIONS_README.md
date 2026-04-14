# AI-Powered Health Recommendations System

## Overview

The Smart ChildCare system now includes AI-powered health recommendations that provide personalized, detailed advice based on your child's growth data using Hugging Face's advanced language models.

## Features

### 🤖 AI-Generated Recommendations
- **Personalized Advice**: Tailored recommendations based on child's age, gender, height, weight, and WHO growth standards
- **Evidence-Based**: AI model provides clinically-appropriate recommendations
- **Age-Specific**: Recommendations adapt to child's developmental stage (0-5 years)
- **Dynamic Content**: Each analysis generates unique, contextual recommendations

### 🔄 Smart Fallback System
- **Automatic Fallback**: If AI service is unavailable, system uses enhanced hardcoded recommendations
- **Seamless Experience**: Users always receive recommendations regardless of AI availability
- **Visual Indicators**: Clear labels showing whether recommendations are AI-generated or fallback

### 📊 WHO Standards Integration
- **Z-Score Calculations**: Precise growth assessment using WHO standards
- **Category Classification**: Normal, Stunted, Tall, Underweight, Overweight
- **Clinical Context**: AI considers Z-scores and growth percentiles for recommendations

## Setup Instructions

### 1. Configure Hugging Face API Token

#### Option A: Using Setup Script (Recommended)
```bash
python setup_ai_recommendations.py
```

#### Option B: Manual Configuration
1. Get your API token from https://huggingface.co/settings/tokens
2. Create/update `.env` file in project root:
```env
HUGGINGFACE_API_TOKEN=your_token_here
AI_RECOMMENDATIONS_ENABLED=True
```

### 2. Restart Django Server
```bash
python manage.py runserver
```

## Usage

### Access Health Analysis
1. Navigate to `/health-analysis/` in your Smart ChildCare application
2. Enter child's details:
   - Age in months (0-60)
   - Gender (Male/Female)
   - Height in cm
   - Weight in kg
3. Click "Analyze Health"

### Understanding Results

#### Height Analysis
- **Category**: NORMAL, STUNTED, or TALL
- **AI Badge**: 🤖 AI indicates AI-generated recommendations
- **Recommendations**: 3 specific, actionable points

#### Weight Analysis  
- **Category**: NORMAL, UNDERWEIGHT, or OVERWEIGHT
- **AI Badge**: 🤖 AI indicates AI-generated recommendations
- **Recommendations**: 3 specific, actionable points

## Example AI Recommendations

### For a Stunted 2-year-old boy:
1. **Increase protein-rich foods**: Include eggs, dairy, lean meats in daily meals for optimal growth
2. **Ensure adequate vitamin D**: Provide 15 minutes of sunlight exposure daily plus fortified foods
3. **Schedule pediatric evaluation**: Consult healthcare provider for comprehensive growth assessment

### For an Overweight 3-year-old girl:
1. **Replace sugary beverages**: Offer water and milk instead of juices and sodas to reduce calories
2. **Increase vegetable intake**: Aim for 5 servings of colorful vegetables daily for nutrients
3. **Encourage active play**: Ensure 60 minutes of physical activity through fun games and outdoor play

## Technical Details

### AI Model Configuration
- **Default Model**: mistralai/Mistral-7B-Instruct-v0.1
- **Customizable**: Can be changed via `HUGGINGFACE_MODEL_NAME` setting
- **Parameters**: Temperature 0.7, Top-p 0.9, Max tokens 500

### Prompt Engineering
The system uses specialized prompts that include:
- Child's complete growth profile
- WHO growth standards context
- Age-appropriate considerations
- Clinical guidelines for pediatric recommendations

### Error Handling
- **API Failures**: Automatic fallback to hardcoded recommendations
- **Invalid Responses**: Parsing with multiple fallback strategies
- **Network Issues**: Graceful degradation with user notification

## Configuration Options

### Django Settings (`settings.py`)
```python
# Hugging Face API Configuration
HUGGINGFACE_API_TOKEN = os.environ.get('HUGGINGFACE_API_TOKEN', 'your_token_here')
HUGGINGFACE_MODEL_NAME = os.environ.get('HUGGINGFACE_MODEL_NAME', 'mistralai/Mistral-7B-Instruct-v0.1')

# AI Recommendations Configuration
AI_RECOMMENDATIONS_ENABLED = True
AI_RECOMMENDATIONS_FALLBACK = True
```

### Environment Variables (`.env`)
```env
HUGGINGFACE_API_TOKEN=hf_your_token_here
HUGGINGFACE_MODEL_NAME=mistralai/Mistral-7B-Instruct-v0.1
AI_RECOMMENDATIONS_ENABLED=True
AI_RECOMMENDATIONS_FALLBACK=True
```

## Troubleshooting

### AI Not Working
1. **Check API Token**: Verify your Hugging Face token is valid and has proper permissions
2. **Network Connection**: Ensure internet connectivity for API calls
3. **Model Availability**: Some models may be unavailable; try changing the model name

### Recommendations Not Updating
1. **Restart Server**: Configuration changes require server restart
2. **Clear Cache**: Browser cache may need clearing
3. **Check Settings**: Verify `AI_RECOMMENDATIONS_ENABLED=True`

### Performance Issues
1. **API Timeouts**: AI calls may take 10-30 seconds
2. **Rate Limits**: Hugging Face has usage limits for free accounts
3. **Fallback Mode**: System automatically uses hardcoded recommendations if AI is slow

## File Structure

```
smart child care/django_cgp/growth_tracker/
├── ai_health_recommendations.py          # AI recommendation engine
├── views.py                             # Updated analyze_child view
└── templates/health_analysis.html       # Updated frontend

django_cgp/
├── settings.py                          # AI configuration settings

setup_ai_recommendations.py              # Setup and configuration script
AI_RECOMMENDATIONS_README.md             # This documentation
```

## Security Considerations

- **API Token Security**: Store tokens securely in environment variables
- **Data Privacy**: Child data is sent to Hugging Face API for processing
- **Fallback Safety**: System works even without AI connectivity

## Future Enhancements

- **Custom Models**: Train specialized pediatric models
- **Multi-language**: Support for recommendations in different languages
- **Integration**: Connect with electronic health records
- **Analytics**: Track recommendation effectiveness

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Django logs for error messages
3. Test with the setup script: `python setup_ai_recommendations.py`
4. Verify Hugging Face API status at https://status.huggingface.co

---

**Note**: This AI system is designed to assist, not replace, professional medical advice. Always consult healthcare providers for medical concerns.
