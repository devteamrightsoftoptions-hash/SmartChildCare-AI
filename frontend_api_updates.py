"""
Frontend API Updates - Replace Dummy Calls with ML
Complete frontend integration with real ML model
"""

import os
from pathlib import Path

def create_frontend_updates():
    """
    Create frontend API update files
    """
    print("🎨 CREATING FRONTEND API UPDATES")
    print("="*60)
    
    # Create JavaScript API integration file
    js_api_code = '''
/**
 * Smart ChildCare ML Integration - Frontend API
 * Replace dummy API calls with real ML model predictions
 */

// ML API Configuration
const ML_API = {
    endpoints: {
        predict: '/api/ml-predict/',
        status: '/api/ml-status/',
        info: '/api/ml-info/'
    },
    
    // Get CSRF token
    getCSRFToken: function() {
        const name = 'csrftoken';
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    },
    
    // Make ML prediction
    predictChildHealth: async function(childData) {
        try {
            showLoading(true);
            
            const response = await fetch(this.endpoints.predict, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCSRFToken()
                },
                body: JSON.stringify(childData)
            });
            
            const result = await response.json();
            
            if (result.success) {
                displayMLPrediction(result);
                hideLoading();
                return result;
            } else {
                throw new Error(result.error || 'Prediction failed');
            }
        } catch (error) {
            hideLoading();
            showPredictionError(error.message);
            throw error;
        }
    },
    
    // Check model status
    checkModelStatus: async function() {
        try {
            const response = await fetch(this.endpoints.status);
            const result = await response.json();
            
            if (result.success) {
                updateModelStatus(result.data);
            }
        } catch (error) {
            console.error('Model status check failed:', error);
        }
    },
    
    // Get model information
    getModelInfo: async function() {
        try {
            const response = await fetch(this.endpoints.info);
            const result = await response.json();
            
            if (result.success) {
                updateModelInfo(result.data);
            }
        } catch (error) {
            console.error('Model info check failed:', error);
        }
    }
};

// UI Functions
function showLoading(show) {
    const loadingElement = document.getElementById('ml-loading');
    if (loadingElement) {
        loadingElement.style.display = show ? 'block' : 'none';
    }
}

function hideLoading() {
    showLoading(false);
}

function showPredictionError(message) {
    const errorElement = document.getElementById('prediction-error');
    if (errorElement) {
        errorElement.innerHTML = `
            <div class="alert alert-danger">
                <strong>Prediction Error:</strong> ${message}
                <small>Please check your input data and try again.</small>
            </div>
        `;
        errorElement.style.display = 'block';
    }
}

function hidePredictionError() {
    const errorElement = document.getElementById('prediction-error');
    if (errorElement) {
        errorElement.style.display = 'none';
    }
}

function displayMLPrediction(result) {
    const prediction = result.data;
    
    // Update risk level
    const riskElement = document.getElementById('risk-level');
    if (riskElement) {
        riskElement.textContent = prediction.predicted_risk;
        riskElement.className = `risk-level ${prediction.predicted_risk.toLowerCase()}`;
    }
    
    // Update confidence
    const confidenceElement = document.getElementById('confidence');
    if (confidenceElement) {
        confidenceElement.textContent = prediction.confidence + '%';
    }
    
    // Update probabilities
    const probMedium = document.getElementById('prob-medium');
    const probHigh = document.getElementById('prob-high');
    if (probMedium) probMedium.textContent = prediction.probabilities.Medium + '%';
    if (probHigh) probHigh.textContent = prediction.probabilities.High + '%';
    
    // Update model info
    updateModelBadge(prediction.model_info);
    
    // Display recommendations
    displayRecommendations(prediction.recommendations);
    
    // Show ML results
    showMLResults();
}

function updateModelBadge(modelInfo) {
    const badgeElement = document.getElementById('ml-badge');
    if (badgeElement) {
        badgeElement.innerHTML = `
            <span class="badge badge-success">
                ML Model: ${modelInfo.type} (${modelInfo.accuracy}%)
            </span>
        `;
        badgeElement.style.display = 'block';
    }
}

function displayRecommendations(recommendations) {
    const recommendationsList = document.getElementById('recommendations');
    if (recommendationsList && recommendations) {
        recommendationsList.innerHTML = '';
        recommendations.forEach(rec => {
            const li = document.createElement('li');
            li.textContent = rec;
            li.className = 'list-group-item';
            recommendationsList.appendChild(li);
        });
    }
}

function showMLResults() {
    const resultsElement = document.getElementById('ml-results');
    if (resultsElement) {
        resultsElement.style.display = 'block';
    }
    
    // Hide dummy results
    const dummyResults = document.getElementById('dummy-results');
    if (dummyResults) {
        dummyResults.style.display = 'none';
    }
}

function updateModelStatus(status) {
    const statusElement = document.getElementById('model-status');
    if (statusElement) {
        if (status.model_loaded) {
            statusElement.innerHTML = `
                <div class="alert alert-success">
                    <strong>✅ ML Model Status:</strong> Active<br>
                    <small>Type: ${status.model_type} | Accuracy: ${status.accuracy}%</small>
                </div>
            `;
        } else {
            statusElement.innerHTML = `
                <div class="alert alert-warning">
                    <strong>⚠️ ML Model Status:</strong> Not Available<br>
                    <small>Please check model configuration</small>
                </div>
            `;
        }
    }
}

function updateModelInfo(info) {
    const infoElement = document.getElementById('model-info');
    if (infoElement) {
        infoElement.innerHTML = `
            <div class="card">
                <div class="card-header">
                    <h5>ML Model Information</h5>
                </div>
                <div class="card-body">
                    <p><strong>Model:</strong> ${info.model_name}</p>
                    <p><strong>Algorithm:</strong> ${info.algorithm}</p>
                    <p><strong>Accuracy:</strong> ${info.accuracy}</p>
                    <p><strong>Training Data:</strong> ${info.training_data}</p>
                    <p><strong>Features:</strong> ${info.features_count}</p>
                    <p><strong>Clinical Standards:</strong> ${info.clinical_standards}</p>
                </div>
            </div>
        `;
    }
}

// Form submission handler
function handleAssessmentForm(form) {
    event.preventDefault();
    
    // Get form data
    const formData = new FormData(form);
    const childData = {
        age_months: parseInt(formData.get('age_months')),
        gender: formData.get('gender'),
        height_cm: parseFloat(formData.get('height_cm')),
        weight_kg: parseFloat(formData.get('weight_kg')),
        energy_kcal_rda: parseFloat(formData.get('energy_kcal_rda')) || 1000,
        protein_g_rda: parseFloat(formData.get('protein_g_rda')) || 15,
        calcium_mg_rda: parseFloat(formData.get('calcium_mg_rda')) || 500,
        iron_mg_rda: parseFloat(formData.get('iron_mg_rda')) || 5,
        zinc_mg_rda: parseFloat(formData.get('zinc_mg_rda')) || 5,
        vitamin_a_mcg_rda: parseFloat(formData.get('vitamin_a_mcg_rda')) || 400,
        vitamin_c_mg_rda: parseFloat(formData.get('vitamin_c_mg_rda')) || 30,
        vitamin_d_IU_rda: parseFloat(formData.get('vitamin_d_IU_rda')) || 400,
        vaccination_compliance: parseFloat(formData.get('vaccination_compliance')) || 80
    };
    
    // Validate required fields
    if (!childData.age_months || !childData.gender) {
        showPredictionError('Age and gender are required fields');
        return;
    }
    
    // Make ML prediction
    ML_API.predictChildHealth(childData)
        .then(result => {
            console.log('ML Prediction successful:', result);
        })
        .catch(error => {
            console.error('ML Prediction failed:', error);
        });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Check model status on page load
    ML_API.checkModelStatus();
    
    // Get model info
    ML_API.getModelInfo();
    
    // Add form handler if assessment form exists
    const assessmentForm = document.getElementById('assessment-form');
    if (assessmentForm) {
        assessmentForm.addEventListener('submit', handleAssessmentForm);
    }
    
    // Add ML status check every 30 seconds
    setInterval(ML_API.checkModelStatus, 30000);
});

// Export for global access
window.ML_API = ML_API;
window.handleAssessmentForm = handleAssessmentForm;
'''
    
    js_file_path = Path("smart child care/django_cgp/static/js/ml-integration.js")
    js_file_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(js_file_path, 'w') as f:
        f.write(js_api_code)
    
    print("✅ Created JavaScript ML integration file")
    
    # Create CSS updates
    css_updates = '''
/* ML Integration CSS */
.ml-badge {
    background: linear-gradient(45deg, #007bff, #28a745);
    color: white;
    padding: 4px 8px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: bold;
    margin: 5px 0;
}

.risk-level {
    font-weight: bold;
    padding: 5px 10px;
    border-radius: 4px;
    margin: 10px 0;
}

.risk-level.high {
    background-color: #dc3545;
    color: white;
}

.risk-level.medium {
    background-color: #ffc107;
    color: #212529;
}

.risk-level.low {
    background-color: #28a745;
    color: white;
}

.ml-loading {
    display: none;
    text-align: center;
    padding: 20px;
}

.ml-loading::after {
    content: "";
    width: 20px;
    height: 20px;
    border: 2px solid #007bff;
    border-top: 2px solid transparent;
    border-radius: 50%;
    animation: spin 1s linear infinite;
    display: inline-block;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

.ml-results {
    background: #f8f9fa;
    border: 1px solid #dee2e6;
    border-radius: 8px;
    padding: 20px;
    margin: 20px 0;
}

.ml-status {
    margin: 20px 0;
}

.ml-info {
    margin: 20px 0;
}

.prediction-error {
    margin: 20px 0;
}

.recommendations {
    margin: 20px 0;
}

.recommendations li {
    margin-bottom: 10px;
    padding: 10px;
    background: #e9ecef;
    border-left: 4px solid #007bff;
}

.ml-model-indicator {
    position: fixed;
    top: 20px;
    right: 20px;
    background: #28a745;
    color: white;
    padding: 10px 15px;
    border-radius: 25px;
    font-size: 12px;
    font-weight: bold;
    z-index: 1000;
}

.ml-model-indicator.inactive {
    background: #ffc107;
    color: #212529;
}
'''
    
    css_file_path = Path("smart child care/django_cgp/static/css/ml-integration.css")
    css_file_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(css_file_path, 'w') as f:
        f.write(css_updates)
    
    print("✅ Created CSS integration file")
    
    return True

def create_html_template_updates():
    """
    Create HTML template updates
    """
    print("📝 CREATING HTML TEMPLATE UPDATES")
    
    # Assessment form template update
    assessment_form_update = '''
<!-- ML Integration - Assessment Form -->
<div class="container mt-4">
    <div class="row">
        <div class="col-md-8">
            <div class="card">
                <div class="card-header bg-primary text-white">
                    <h4 class="mb-0">Child Health Assessment</h4>
                    <small class="text-white">Powered by ML Model (95.5% Accuracy)</small>
                </div>
                <div class="card-body">
                    <form id="assessment-form">
                        <div class="row">
                            <div class="col-md-6">
                                <div class="form-group">
                                    <label for="age_months" class="form-label">Age (months) *</label>
                                    <input type="number" class="form-control" id="age_months" name="age_months" required min="0" max="60">
                                    <small class="form-text text-muted">Child's age in months (0-60)</small>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="form-group">
                                    <label for="gender" class="form-label">Gender *</label>
                                    <select class="form-control" id="gender" name="gender" required>
                                        <option value="">Select Gender</option>
                                        <option value="Male">Male</option>
                                        <option value="Female">Female</option>
                                    </select>
                                </div>
                            </div>
                        </div>
                        
                        <div class="row">
                            <div class="col-md-6">
                                <div class="form-group">
                                    <label for="height_cm" class="form-label">Height (cm)</label>
                                    <input type="number" class="form-control" id="height_cm" name="height_cm" step="0.1" min="30" max="150">
                                    <small class="form-text text-muted">Height in centimeters</small>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="form-group">
                                    <label for="weight_kg" class="form-label">Weight (kg)</label>
                                    <input type="number" class="form-control" id="weight_kg" name="weight_kg" step="0.1" min="1" max="50">
                                    <small class="form-text text-muted">Weight in kilograms</small>
                                </div>
                            </div>
                        </div>
                        
                        <div class="row">
                            <div class="col-md-6">
                                <div class="form-group">
                                    <label for="energy_kcal_rda" class="form-label">Energy Requirement (kcal)</label>
                                    <input type="number" class="form-control" id="energy_kcal_rda" name="energy_kcal_rda" step="1" min="0" max="3000">
                                    <small class="form-text text-muted">Daily energy requirement</small>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="form-group">
                                    <label for="protein_g_rda" class="form-label">Protein Requirement (g)</label>
                                    <input type="number" class="form-control" id="protein_g_rda" name="protein_g_rda" step="0.1" min="0" max="100">
                                    <small class="form-text text-muted">Daily protein requirement</small>
                                </div>
                            </div>
                        </div>
                        
                        <div class="row">
                            <div class="col-md-6">
                                <div class="form-group">
                                    <label for="vaccination_compliance" class="form-label">Vaccination Compliance (%)</label>
                                    <input type="number" class="form-control" id="vaccination_compliance" name="vaccination_compliance" step="1" min="0" max="100">
                                    <small class="form-text text-muted">Vaccination compliance percentage</small>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="form-group">
                                    <label for="calcium_mg_rda" class="form-label">Calcium Requirement (mg)</label>
                                    <input type="number" class="form-control" id="calcium_mg_rda" name="calcium_mg_rda" step="1" min="0" max="2000">
                                    <small class="form-text text-muted">Daily calcium requirement</small>
                                </div>
                            </div>
                        </div>
                        
                        <div class="form-group">
                            <button type="submit" class="btn btn-primary btn-lg">
                                <i class="fas fa-brain"></i> Get ML Prediction
                            </button>
                            <button type="reset" class="btn btn-secondary btn-lg ml-2">
                                <i class="fas fa-redo"></i> Reset
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
        
        <!-- ML Results -->
        <div class="col-md-4">
            <div class="card">
                <div class="card-header bg-info text-white">
                    <h5 class="mb-0">ML Model Status</h5>
                </div>
                <div class="card-body">
                    <div id="model-status">
                        <div class="text-center">
                            <div class="spinner-border text-primary" role="status">
                                <span class="sr-only">Loading...</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="card mt-3">
                <div class="card-header bg-success text-white">
                    <h5 class="mb-0">Model Information</h5>
                </div>
                <div class="card-body">
                    <div id="model-info">
                        <div class="text-center">
                            <div class="spinner-border text-success" role="status">
                                <span class="sr-only">Loading...</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Loading Indicator -->
    <div id="ml-loading" class="ml-loading">
        <div class="spinner-border text-primary" role="status">
            <span class="sr-only">Loading...</span>
        </div>
        <p class="mt-2">Analyzing with ML Model...</p>
    </div>
    
    <!-- Error Display -->
    <div id="prediction-error" class="prediction-error" style="display: none;"></div>
    
    <!-- Results Display -->
    <div id="ml-results" class="ml-results" style="display: none;">
        <h4><i class="fas fa-brain"></i> ML Prediction Results</h4>
        <div id="ml-badge"></div>
        
        <div class="row mt-3">
            <div class="col-md-6">
                <h5>Predicted Risk Level</h5>
                <div id="risk-level" class="risk-level">-</div>
            </div>
            <div class="col-md-6">
                <h5>Confidence</h5>
                <div id="confidence" class="lead">-</div>
            </div>
        </div>
        
        <div class="row mt-3">
            <div class="col-md-6">
                <h5>Probabilities</h5>
                <ul class="list-group">
                    <li class="list-group-item d-flex justify-content-between align-items-center">
                        <span>Medium Risk</span>
                        <strong id="prob-medium">-</strong>
                    </li>
                    <li class="list-group-item d-flex justify-content-between align-items-center">
                        <span>High Risk</span>
                        <strong id="prob-high">-</strong>
                    </li>
                </ul>
            </div>
            <div class="col-md-6">
                <h5>Recommendations</h5>
                <ul id="recommendations" class="recommendations">
                    <!-- Recommendations will be populated here -->
                </ul>
            </div>
        </div>
    </div>
</div>
'''
    
    templates_dir = Path("smart child care/django_cgp/templates")
    templates_dir.mkdir(parents=True, exist_ok=True)
    
    with open(templates_dir / "ml_assessment.html", 'w') as f:
        f.write(assessment_form_update)
    
    print("✅ Created ML assessment template")
    
    return True

def run_frontend_updates():
    """
    Run all frontend updates
    """
    print("🚀 RUNNING FRONTEND API UPDATES")
    print("="*60)
    
    success = True
    
    # Create JavaScript integration
    if not create_frontend_updates():
        success = False
    
    # Create HTML templates
    if not create_html_template_updates():
        success = False
    
    if success:
        print("\n✅ FRONTEND UPDATES COMPLETED!")
        print("✅ JavaScript ML integration created")
        print("✅ CSS styling created")
        print("✅ HTML templates updated")
        print("\n🎯 FRONTEND IS READY FOR ML INTEGRATION!")
        print("\n📋 NEXT STEPS:")
        print("1. Include JS file in your HTML templates")
        print("2. Include CSS file in your HTML templates")
        print("3. Update existing forms to use ML endpoints")
        print("4. Test the integration")
    else:
        print("\n❌ FRONTEND UPDATES FAILED!")
        print("Please check the error messages above")
    
    return success

if __name__ == "__main__":
    run_frontend_updates()
