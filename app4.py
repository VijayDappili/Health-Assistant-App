from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
import requests
import urllib.parse

app = Flask(__name__)

#   MongoDB Connection  
# Replace username & password with your MongoDB Atlas credentials
username = urllib.parse.quote_plus("vijaydappili")
password = urllib.parse.quote_plus("Vijay@123")
cluster = f"mongodb+srv://{username}:{password}@cluster0.p4qxhvx.mongodb.net/?retryWrites=true&w=majority"

try:
    client = MongoClient(cluster, serverSelectionTimeoutMS=5000)
    db = client["health_app"]
    appointments = db["appointments"]
    print("✅ MongoDB connected successfully")
except Exception as e:
    print("❌ MongoDB connection failed:", e)

#   Disease Prediction Logic 
def predict_disease(symptoms):
    symptoms = symptoms.lower()
    if "fever" in symptoms and "cough" in symptoms:
        return "Flu"
    elif "fever" in symptoms and "rash" in symptoms:
        return "Measles"
    elif "stomach" in symptoms or "vomiting" in symptoms:
        return "Food Poisoning"
    elif "headache" in symptoms and "nausea" in symptoms:
        return "Migraine"
    elif "chest pain" in symptoms:
        return "Heart Disease"
    elif "joint pain" in symptoms:
        return "Arthritis"
    elif "fatigue" in symptoms and "weight loss" in symptoms:
        return "Diabetes"
    elif "shortness of breath" in symptoms:
        return "Asthma"
    elif "itching" in symptoms or "redness" in symptoms:
        return "Allergy"
    elif "burning" in symptoms and "urine" in symptoms:
        return "Urinary Tract Infection (UTI)"
    else:
        return "Unable to predict, please consult a doctor"

#   Find Hospitals using OpenStreetMap  
def find_nearby_hospitals(lat, lon, radius=5000):
    url = f"https://nominatim.openstreetmap.org/search?format=json&amenity=hospital&lat={lat}&lon={lon}&radius={radius}"
    headers = {"User-Agent": "Mozilla/5.0 (Health App)"}
    res = requests.get(url, headers=headers)
    if res.status_code == 200:
        data = res.json()
        return [{"name": h.get("display_name", "Unknown Hospital")} for h in data]
    return []

#   Routes  
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    symptoms = request.form.get('symptoms')
    location = request.form.get('location')
    disease = predict_disease(symptoms)

    # Get coordinates for the location
    geo_url = f"https://nominatim.openstreetmap.org/search?format=json&q={location}"
    geo_res = requests.get(geo_url, headers={"User-Agent": "Mozilla/5.0"})
    geo_data = geo_res.json()

    hospitals = []
    if geo_data:
        lat, lon = geo_data[0]["lat"], geo_data[0]["lon"]
        hospitals = find_nearby_hospitals(lat, lon)

    return render_template('result.html', disease=disease, hospitals=hospitals, location=location)

@app.route('/appointment')
def appointment():
    return render_template('appointment.html')

@app.route('/book_appointment', methods=['POST'])
def book_appointment():
    name = request.form.get("name")
    age = request.form.get("age")
    phone = request.form.get("phone")
    disease = request.form.get("disease")
    hospital = request.form.get("hospital")

    appointment = {
        "name": name,
        "age": age,
        "phone": phone,
        "disease": disease,
        "hospital": hospital
    }
    appointments.insert_one(appointment)
    return f"""
    <h2>✅ Appointment Booked Successfully!</h2>
    <p>Thank you {name}, your appointment for <b>{disease}</b> at <b>{hospital}</b> has been booked.</p>
    <a href="/">🔙 Back to Home</a>
    """

if __name__ == "__main__":
    app.run(debug=True)
