from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import joblib
import os

app = Flask(__name__)
CORS(app)  # This allows your HTML file to talk to this Python script

# Helper to map text selections to numbers for the ML model
def map_inputs(data):
    mapping = {
        "ecg": {"Normal": 0, "Abnormal": 1},
        "stress": {"No Angina": 0, "Angina": 1},
        "thal": {"Normal": 1, "Fixed Defect": 2, "Reversible Defect": 3},
        "vessels": {"0 Vessels": 0, "1 Vessels": 1, "2 Vessels": 2, "3 Vessels": 3}
    }
    return {
        'Age(years)': int(data['age']),
        'Weight(kg)': int(data['weight']),
        'Systolic(mmHg)': int(data['systolic']),
        'Diastolic(mmHg)': int(data['diastolic']),
        'Cholesterol(mgdl)': int(data['cholesterol']),
        'Fasting Blood Sugar(mg/dl)': int(data['sugar']),
        'ECG result': mapping['ecg'].get(data['ecg'], 0),
        'Exercise Stress Test': mapping['stress'].get(data['stress'], 0),
        'Thalassemia': mapping['thal'].get(data['thal'], 1),
        'Major Vessels (Fluoroscopy)': mapping['vessels'].get(data['vessels'], 0)
    }

@app.route('/predict', methods=['POST'])
def predict():
    try:
        raw_data = request.get_json()
        
        # 1. Process and Clean Data
        processed_data = map_inputs(raw_data)
        input_df = pd.DataFrame([processed_data])
        
        # 2. Load Model (Ensure you have run your training script first!)
        if not os.path.exists('heart_model.pkl'):
            return jsonify({'error': 'Model file not found. Please train the model first.'}), 500
            
        model = joblib.load('heart_model.pkl')
        
        # 3. Predict
        prediction = model.predict(input_df)[0]
        probability = model.predict_proba(input_df)[0][1]
        
        return jsonify({
            'success': True,
            'risk': "High" if prediction == 1 else "Low",
            'score': round(float(probability) * 100, 2)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)