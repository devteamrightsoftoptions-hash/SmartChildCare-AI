"""
Simple Frontend API Updates - Replace Dummy Calls with ML
"""

import os
from pathlib import Path

def create_simple_js_integration():
    """Create simple JavaScript integration"""
    
    js_code = '''
// Smart ChildCare ML Integration
const ML_API = {
    endpoints: {
        predict: '/api/ml-predict/',
        status: '/api/ml-status/',
        info: '/api/ml-info/'
    },
    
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
    }
};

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
                    <strong>ML Model Status:</strong> Active<br>
                    <small>Type: ${status.model_type} | Accuracy: ${status.accuracy}%</small>
                </div>
            `;
        } else {
            statusElement.innerHTML = `
                <div class="alert alert-warning">
                    <strong>ML Model Status:</strong> Not Available<br>
                    <small>Please check model configuration</small>
                </div>
            `;
        }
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
    
    # Create static directories
    static_dir = Path("smart child care/django_cgp/static")
    static_dir.mkdir(parents=True, exist_ok=True)
    
    js_dir = static_dir / "js"
    js_dir.mkdir(exist_ok=True)
    
    css_dir = static_dir / "css"
    css_dir.mkdir(exist_ok=True)
    
    # Write JavaScript file
    js_file = js_dir / "ml-integration.js"
    with open(js_file, 'w') as f:
        f.write(js_code)
    
    print("✅ Created JavaScript ML integration file")
    
    return str(js_file)

def create_simple_css():
    """Create simple CSS for ML integration"""
    
    css_code = '''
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
    
    css_dir = Path("smart child care/django_cgp/static/css")
    css_dir.mkdir(parents=True, exist_ok=True)
    
    css_file = css_dir / "ml-integration.css"
    with open(css_file, 'w') as f:
        f.write(css_code)
    
    print("✅ Created CSS integration file")
    
    return str(css_file)

def create_simple_html_template():
    """Create simple HTML template"""
    
    html_template = '''
<!-- ML Integration Assessment Form -->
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
                        
                        <div class="form-group">
                            <button type="submit" class="btn btn-primary btn-lg">
                                Get ML Prediction
                            </button>
                            <button type="reset" class="btn btn-secondary btn-lg ml-2">
                                Reset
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
        <h4>ML Prediction Results</h4>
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
    
    html_file = templates_dir / "ml_assessment.html"
    with open(html_file, 'w') as f:
        f.write(html_template)
    
    print("✅ Created ML assessment template")
    
    return str(html_file)

def run_simple_frontend_updates():
    """Run simple frontend updates"""
    
    print("🚀 RUNNING FRONTEND API UPDATES")
    print("="*60)
    
    success = True
    
    # Create JavaScript integration
    js_file = create_simple_js_integration()
    
    # Create CSS styling
    css_file = create_simple_css()
    
    # Create HTML template
    html_file = create_simple_html_template()
    
    if success:
        print("\n✅ FRONTEND UPDATES COMPLETED!")
        print(f"✅ JavaScript: {js_file}")
        print(f"✅ CSS: {css_file}")
        print(f"✅ HTML: {html_file}")
        print("\n🎯 FRONTEND IS READY FOR ML INTEGRATION!")
        print("\n📋 HOW TO USE:")
        print("1. Include JS file: <script src='/static/js/ml-integration.js'></script>")
        print("2. Include CSS file: <link rel='stylesheet' href='/static/css/ml-integration.css'>")
        print("3. Use the ml_assessment.html template")
        print("4. Add ML model indicator to your pages")
        print("5. Test the integration")
    else:
        print("\n❌ FRONTEND UPDATES FAILED!")
    
    return success

if __name__ == "__main__":
    run_simple_frontend_updates()
