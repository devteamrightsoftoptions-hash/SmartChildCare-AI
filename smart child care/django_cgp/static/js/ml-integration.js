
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
