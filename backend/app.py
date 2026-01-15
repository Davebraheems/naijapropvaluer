
from flask import Flask, request, jsonify, render_template
import joblib
import pandas as pd
import os
import datetime
import json

from flask import send_file

app = Flask(__name__, template_folder='../templates')

# Load the trained model
model = joblib.load('backend/model.pkl')

@app.route('/')
def home():
    return  render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json

        # Use lga or area as "town"
        town_value = data.get('lga') or data.get('area') or ''

        # Prepare the input in the same format used for training
        input_data = {
            'title': data.get('title', ''),
            'town': town_value,
            'state': data.get('state', ''),
            'bedrooms': data.get('bedrooms', 0),
            'bathrooms': data.get('bathrooms', 0),
            'toilets': data.get('toilets', 0),
            'parking_space': data.get('parking_space', 0)
        }

        # Convert to DataFrame
        prediction_input = pd.DataFrame([input_data])

        # Predict
        predicted_price = model.predict(prediction_input)[0]

        return jsonify({
            'estimated_price': round(float(predicted_price), 2),
            'status': 'success'
        })

    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 400


# --- save route ---
@app.route("/save", methods=["POST"])
def save_valuation():
    data = request.get_json()
    try:
        df = pd.DataFrame([data])
        df["timestamp"] = datetime.datetime.now()

        # Append to valuations.csv
        file_name = "valuations.csv"
        try:
            existing = pd.read_csv(file_name)
            df = pd.concat([existing, df], ignore_index=True)
        except FileNotFoundError:
            pass  # First time -> file doesn’t exist yet

        df.to_csv(file_name, index=False)
        return jsonify({"message": "Valuation saved successfully!"})
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    
@app.route("/valuations", methods=["GET"])
def get_valuations():
    try:
        df = pd.read_csv("valuations.csv")
        # Optional: format columns nicely
        df = df.fillna("")
        return df.to_json(orient="records")
    except FileNotFoundError:
        return jsonify({"error": "No saved valuations yet."}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/download", methods=["GET"])
def download_valuations():
    try:
        return send_file("valuations.csv", as_attachment=True)
    except FileNotFoundError:
        return jsonify({"error": "No saved valuations yet."}), 404
    

SETTINGS_FILE = "settings.json"

@app.route("/settings")
def settings_page():
    return render_template("settings.html")

@app.route("/load_settings", methods=["GET"])
def load_settings():
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as f:
                data = json.load(f)
        else:
            # default settings
            data = {
                "email_notifications": True,
                "market_reports": True,
                "price_alerts": False,
                "default_state": "Lagos",
                "currency_format": "NGN"
            }
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/save_settings", methods=["POST"])
def save_settings():
    try:
        data = request.get_json()
        with open(SETTINGS_FILE, "w") as f:
            json.dump(data, f, indent=4)
        return jsonify({"message": "Settings saved successfully!"})
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    




if __name__ == '__main__':
    app.run(debug=True)
