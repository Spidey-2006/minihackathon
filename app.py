from flask import Flask, render_template, request, redirect, url_for, send_file
from pymongo import MongoClient
import io
from reportlab.pdfgen import canvas

app = Flask(__name__)

# MongoDB connection
client = MongoClient("mongodb+srv://Sanjay:Spidey123@sanjay.fo3ojnp.mongodb.net/?retryWrites=true&w=majority&appName=sanjay")
db = client["clinic_system"]
patients_collection = db["patients"]
appointments_collection = db["appointments"]

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = request.form["role"]
        if role == "doctor":
            return redirect(url_for("doctor_dashboard"))
        else:
            return redirect(url_for("patient_dashboard"))
    return render_template("login.html")

@app.route("/doctor", methods=["GET", "POST"])
def doctor_dashboard():
    if request.method == "POST":
        name = request.form["patient_name"]
        history = request.form["history"]
        prescription = request.form["prescription"]
        patients_collection.insert_one({
            "name": name,
            "history": history,
            "prescription": prescription
        })
    patients = list(patients_collection.find())
    return render_template("doctor.html", patients=patients)

@app.route("/patient", methods=["GET", "POST"])
def patient_dashboard():
    if request.method == "POST":
        name = request.form["patient_name"]
        date = request.form["date"]
        appointments_collection.insert_one({"name": name, "date": date})
    appointments = list(appointments_collection.find())
    return render_template("patient.html", appointments=appointments)

@app.route("/download/<name>")
def download_prescription(name):
    patient = patients_collection.find_one({"name": name})
    if not patient:
        return "No prescription found."
    pdf_buffer = io.BytesIO()
    c = canvas.Canvas(pdf_buffer)
    c.drawString(100, 750, f"Prescription for {patient['name']}")
    c.drawString(100, 700, f"History: {patient['history']}")
    c.drawString(100, 650, f"Prescription: {patient['prescription']}")
    c.save()
    pdf_buffer.seek(0)
    return send_file(pdf_buffer, as_attachment=True, download_name=f"{name}_prescription.pdf")

if __name__ == "__main__":
    app.run(debug=True)
