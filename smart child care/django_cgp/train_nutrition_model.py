import pickle
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.neighbors import KNeighborsClassifier

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent
DATASET_PATH = PROJECT_ROOT / "dataset" / "SmartChildCare_Nutrition_Dataset.xlsx"
MODEL_DIR = BASE_DIR / "ml-models" / "nutrition"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_excel(DATASET_PATH)

# Combine meals and other info into a single diet plan recommendation
df['diet_plan'] = "Breakfast: " + df['meal_breakfast'].astype(str) + \
                  " | Lunch: " + df['meal_lunch'].astype(str) + \
                  " | Dinner: " + df['meal_dinner'].astype(str) + \
                  " | Calories: " + df['calories_intake'].astype(str) + \
                  " kcal | Protein: " + df['protein_g'].astype(str) + \
                  "g | Recommendation: " + df['recommendation'].astype(str)

# Features to use
features = ['age_months', 'weight_kg', 'allergy_type', 'health_condition', 'gender']
target = 'diet_plan'

# Handle missing values
df = df.dropna(subset=features + [target])

# Encode categorical columns
encoders = {}
for col in ['allergy_type', 'health_condition', 'gender']:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col].astype(str))
    encoders[col] = le

# Target encoder
le_diet = LabelEncoder()
df['diet_plan_encoded'] = le_diet.fit_transform(df['diet_plan'])
encoders['diet_plan'] = le_diet

# Features and Target
X = df[features]
y = df['diet_plan_encoded']

# Scale features for KNN
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.1, random_state=42)

# Train model - KNN is good for "finding similar cases"
model = KNeighborsClassifier(n_neighbors=3)
model.fit(X_train, y_train)

# Save model
with open(MODEL_DIR / "nutrition_model.pkl", "wb") as f:
    pickle.dump(model, f)

# Save encoders
with open(MODEL_DIR / "encoders.pkl", "wb") as f:
    pickle.dump(encoders, f)

# Save scaler
with open(MODEL_DIR / "scaler.pkl", "wb") as f:
    pickle.dump(scaler, f)

# Save feature list
with open(MODEL_DIR / "features.pkl", "wb") as f:
    pickle.dump(features, f)

print(f"Nutrition AI Model Trained Successfully using KNN. Model saved in {MODEL_DIR}")
print(f"Accuracy on test set: {model.score(X_test, y_test):.2f}")
