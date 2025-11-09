from flask import Flask, render_template, Response, request, jsonify, send_from_directory, redirect
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import time
import json
import os
from datetime import datetime, date
from dotenv import load_dotenv
from database import db, init_database, Hospital, Staff, Patient, PatientRequest, MonitoringSession, Caregiver, SystemAnalytics, ICUSession, get_patient_request_patterns, generate_hospital_passkey, create_icu_session, validate_icu_session
from analytics_routes import analytics_bp
from instant_notifications import notify_caregivers_instant as notify_caregivers
from email_service import email_service

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///bedsidebot.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
CORS(app, origins=['*'])

limiter = Limiter(key_func=get_remote_address, app=app, default_limits=["100 per hour"])
init_database(app)
app.register_blueprint(analytics_bp)

registration_data = {'hospital': {}, 'staff': [], 'patients': [], 'caregivers': []}
latest_request = None
selected_button = None
detected_button = None
previous_button = None
patient_info = {"name": "", "bed_number": ""}
active_features = set()

default_caregiver = {
    'fullName': 'Rahul Pharande',
    'primaryPhone': '+919604226339',
    'email': 'rahulspharande28@gmail.com',
    'contactMethod': 'both'
}

@app.route('/')
def landing():
    return render_template('landing.html')

@app.route('/hospital')
def hospital_registration():
    return render_template('hospital.html')

@app.route('/staff')
def staff_registration():
    hospital_data = registration_data.get('hospital')
    if not hospital_data or not hospital_data.get('hospitalName'):
        return redirect('/hospital')
    return render_template('staff.html')

@app.route('/patient')
def patient_registration():
    hospital_data = registration_data.get('hospital')
    staff_data = registration_data.get('staff')
    if not hospital_data or not hospital_data.get('hospitalName') or not staff_data or len(staff_data) == 0:
        return redirect('/hospital')
    return render_template('patient.html')

@app.route('/caregiver')
def caregiver_registration():
    hospital_data = registration_data.get('hospital')
    staff_data = registration_data.get('staff')
    patients_data = registration_data.get('patients')
    if (not hospital_data or not hospital_data.get('hospitalName') or 
        not staff_data or len(staff_data) == 0 or 
        not patients_data or len(patients_data) == 0):
        return redirect('/hospital')
    return render_template('caregiver.html')

@app.route('/modules')
def module_selection():
    return render_template('modules.html')

@app.route('/interface')
def patient_interface():
    return render_template('interface.html')

@app.route('/interface/<patient_id>')
def patient_interface_specific(patient_id):
    patient = Patient.query.filter_by(patient_id=patient_id).first()
    if patient:
        return render_template('interface.html', patient=patient.to_dict())
    return render_template('interface.html')

@app.route('/demo')
def demo():
    return render_template('demo.html')

@app.route('/icu_access')
def icu_access():
    return render_template('icu_access.html')

@app.route('/icu_dashboard')
def icu_dashboard():
    session_id = request.cookies.get('icu_session_id')
    if not session_id:
        return redirect('/icu_access')
    
    session = validate_icu_session(session_id)
    if not session:
        return redirect('/icu_access')
    
    return render_template('icu_dashboard.html', hospital_id=session.hospital_id, nurse_id=session.nurse_id, room_number=session.room_number)

@app.route('/analytics')
def analytics_dashboard():
    return render_template('analytics_dashboard.html')

@app.route('/test_notifications')
def test_notifications():
    return render_template('test_notifications.html')

@app.route('/static/<filename>')
def static_files(filename):
    return send_from_directory('static', filename)

@app.route('/health')
def health_check():
    return "OK", 200

@app.route('/favicon.ico')
def favicon():
    return '', 204

@app.route('/camera')
def camera_access():
    return render_template('camera.html')

@app.route('/video_feed')
def video_feed():
    return '''
    <html><body style="text-align: center; padding: 50px; font-family: Arial;">
    <h2>🎥 Camera Access Required</h2>
    <p>Please use the <a href="/camera">Camera Interface</a> for live video.</p>
    </body></html>
    '''

@app.route('/api/register/hospital', methods=['POST'])
def register_hospital():
    data = request.json
    required_fields = ['hospitalName', 'hospitalId', 'fullAddress', 'city', 'state', 'zipCode', 'primaryPhone', 'email', 'adminName', 'licenseNumber', 'totalBeds', 'icuBeds']
    
    for field in required_fields:
        if not data.get(field):
            return jsonify({"status": "error", "message": f"Missing required field: {field}"}), 400
    
    try:
        existing_hospital = Hospital.query.filter_by(hospital_id=data.get('hospitalId')).first()
        if existing_hospital:
            return jsonify({"status": "error", "message": f"Hospital ID {data.get('hospitalId')} already exists"}), 400
        
        hospital_passkey = generate_hospital_passkey(data.get('hospitalId'))
        
        new_hospital = Hospital(
            hospital_name=data.get('hospitalName'),
            hospital_id=data.get('hospitalId'),
            hospital_passkey=hospital_passkey,
            address=f"{data.get('fullAddress')}, {data.get('city')}, {data.get('state')} {data.get('zipCode')}",
            phone=data.get('primaryPhone'),
            email=data.get('email'),
            administrator_name=data.get('adminName'),
            license_number=data.get('licenseNumber'),
            total_beds=int(data.get('totalBeds', 0))
        )
        
        db.session.add(new_hospital)
        db.session.commit()
        
        data['hospitalPasskey'] = hospital_passkey
        registration_data['hospital'] = data
        
        email_sent = email_service.send_hospital_credentials(data)
        email_status = "Registration report sent to your email" if email_sent else "Email sending failed"
        
        return jsonify({
            "status": "success", 
            "message": "Hospital registered successfully",
            "hospitalPasskey": hospital_passkey,
            "emailStatus": email_status,
            "note": f"Your ICU Dashboard access passkey is: {hospital_passkey}. Please save this securely."
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Registration failed: {str(e)}"}), 500

@app.route('/api/register/staff', methods=['POST'])
def register_staff():
    data = request.json
    required_fields = ['fullName', 'employeeId', 'role', 'department', 'shift', 'phoneNumber', 'email', 'experience', 'startDate', 'employmentStatus', 'accessLevel', 'notifications']
    
    for field in required_fields:
        if not data.get(field):
            return jsonify({"status": "error", "message": f"Missing required field: {field}"}), 400
    
    try:
        hospital_data = registration_data.get('hospital', {})
        hospital_id = hospital_data.get('hospitalId')
        
        if not hospital_id:
            return jsonify({"status": "error", "message": "Hospital registration not found"}), 400
        
        existing_staff = Staff.query.filter_by(employee_id=data.get('employeeId'), hospital_id=hospital_id).first()
        if existing_staff:
            return jsonify({"status": "error", "message": f"Employee ID {data.get('employeeId')} already exists"}), 400
        
        new_staff = Staff(
            full_name=data.get('fullName'),
            employee_id=data.get('employeeId'),
            role=data.get('role'),
            department=data.get('department'),
            shift=data.get('shift'),
            phone=data.get('phoneNumber'),
            email=data.get('email'),
            experience_years=int(data.get('experience', 0)),
            start_date=datetime.strptime(data.get('startDate'), '%Y-%m-%d').date(),
            employment_status=data.get('employmentStatus'),
            access_level=data.get('accessLevel'),
            notifications_enabled=data.get('notifications') == 'enabled',
            hospital_id=hospital_id
        )
        
        db.session.add(new_staff)
        db.session.commit()
        
        registration_data['staff'].append(data)
        
        email_sent = email_service.send_staff_credentials(data, hospital_data.get('hospitalName'), hospital_id)
        email_status = "Registration report sent to your email" if email_sent else "Email sending failed"
        
        return jsonify({
            "status": "success", 
            "message": "Staff member registered successfully",
            "emailStatus": email_status
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Registration failed: {str(e)}"}), 500

@app.route('/api/register/patient', methods=['POST'])
def register_patient():
    data = request.json
    required_fields = ['patientName', 'patientId', 'age', 'gender', 'roomNumber', 'bedNumber', 'admissionDate', 'medicalCondition']
    
    for field in required_fields:
        if not data.get(field):
            return jsonify({"status": "error", "message": f"Missing required field: {field}"}), 400
    
    try:
        hospital_data = registration_data.get('hospital', {})
        hospital_id = hospital_data.get('hospitalId')
        
        if not hospital_id:
            return jsonify({"status": "error", "message": "Hospital registration not found"}), 400
        
        existing_patient = Patient.query.filter_by(patient_id=data.get('patientId'), hospital_id=hospital_id).first()
        if existing_patient:
            return jsonify({"status": "error", "message": f"Patient ID {data.get('patientId')} already exists"}), 400
        
        new_patient = Patient(
            patient_name=data.get('patientName'),
            patient_id=data.get('patientId'),
            age=int(data.get('age')),
            gender=data.get('gender'),
            room_number=data.get('roomNumber'),
            bed_number=data.get('bedNumber'),
            admission_date=datetime.strptime(data.get('admissionDate'), '%Y-%m-%d').date(),
            medical_condition=data.get('medicalCondition'),
            hospital_id=hospital_id
        )
        
        db.session.add(new_patient)
        db.session.commit()
        
        registration_data['patients'].append(data)
        
        email_sent = email_service.send_patient_registration(data, hospital_data.get('hospitalName'), hospital_data.get('email'))
        email_status = "Registration report sent to hospital email" if email_sent else "Email sending failed"
        
        return jsonify({
            "status": "success", 
            "message": "Patient registered successfully",
            "emailStatus": email_status
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Registration failed: {str(e)}"}), 500

@app.route('/api/register/caregiver', methods=['POST'])
def register_caregiver():
    data = request.json
    required_fields = ['fullName', 'relationship', 'primaryPhone', 'email', 'contactMethod']
    
    for field in required_fields:
        if not data.get(field):
            return jsonify({"status": "error", "message": f"Missing required field: {field}"}), 400
    
    try:
        hospital_data = registration_data.get('hospital', {})
        hospital_id = hospital_data.get('hospitalId')
        
        if not hospital_id:
            return jsonify({"status": "error", "message": "Hospital registration not found"}), 400
        
        new_caregiver = Caregiver(
            full_name=data.get('fullName'),
            relationship=data.get('relationship'),
            phone=data.get('primaryPhone'),
            email=data.get('email'),
            contact_method=data.get('contactMethod'),
            emergency_contact=data.get('emergencyContact', False),
            hospital_id=hospital_id
        )
        
        db.session.add(new_caregiver)
        db.session.commit()
        
        registration_data['caregivers'].append(data)
        
        email_sent = email_service.send_caregiver_registration(data, hospital_data.get('hospitalName'), hospital_data.get('email'))
        email_status = "Registration report sent to hospital email" if email_sent else "Email sending failed"
        
        return jsonify({
            "status": "success", 
            "message": "Caregiver registered successfully",
            "emailStatus": email_status
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": f"Registration failed: {str(e)}"}), 500

@app.route('/api/icu/login', methods=['POST'])
def icu_login():
    data = request.json
    required_fields = ['hospitalId', 'hospitalPasskey', 'licenseNumber', 'nurseId', 'roomNumber']
    
    for field in required_fields:
        if not data.get(field):
            return jsonify({"status": "error", "message": f"Missing required field: {field}"}), 400
    
    try:
        hospital = Hospital.query.filter_by(
            hospital_id=data.get('hospitalId'),
            hospital_passkey=data.get('hospitalPasskey'),
            license_number=data.get('licenseNumber')
        ).first()
        
        if not hospital:
            return jsonify({"status": "error", "message": "Invalid hospital credentials"}), 401
        
        staff = Staff.query.filter_by(
            employee_id=data.get('nurseId'),
            hospital_id=data.get('hospitalId')
        ).first()
        
        if not staff:
            return jsonify({"status": "error", "message": "Invalid nurse ID"}), 401
        
        session_id = create_icu_session(
            hospital_id=data.get('hospitalId'),
            nurse_id=data.get('nurseId'),
            room_number=data.get('roomNumber')
        )
        
        response = jsonify({
            "status": "success",
            "message": "Login successful",
            "sessionId": session_id,
            "hospitalName": hospital.hospital_name,
            "nurseName": staff.full_name,
            "roomNumber": data.get('roomNumber')
        })
        
        response.set_cookie('icu_session_id', session_id, max_age=3600*8)
        return response
        
    except Exception as e:
        return jsonify({"status": "error", "message": f"Login failed: {str(e)}"}), 500

@app.route('/api/icu/patients/<room_number>')
def get_room_patients(room_number):
    session_id = request.cookies.get('icu_session_id')
    if not session_id:
        return jsonify({"status": "error", "message": "No active session"}), 401
    
    session = validate_icu_session(session_id)
    if not session or session.room_number != room_number:
        return jsonify({"status": "error", "message": "Invalid session or room access"}), 401
    
    try:
        patients = Patient.query.filter_by(
            hospital_id=session.hospital_id,
            room_number=room_number
        ).all()
        
        patients_data = []
        for patient in patients:
            patients_data.append({
                'patientId': patient.patient_id,
                'patientName': patient.patient_name,
                'age': patient.age,
                'gender': patient.gender,
                'bedNumber': patient.bed_number,
                'medicalCondition': patient.medical_condition,
                'admissionDate': patient.admission_date.strftime('%Y-%m-%d') if patient.admission_date else None
            })
        
        return jsonify({
            "status": "success",
            "patients": patients_data,
            "roomNumber": room_number,
            "totalPatients": len(patients_data)
        })
        
    except Exception as e:
        return jsonify({"status": "error", "message": f"Failed to fetch patients: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)