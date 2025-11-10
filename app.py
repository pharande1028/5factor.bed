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
from dynamic_messaging import notify_caregivers_dynamic
from sms_messaging import send_patient_sms_alert
from unlimited_sms import notify_all_caregivers
# from instant_sms import send_instant_sms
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

@app.route('/hospital/login')
def hospital_login():
    return render_template('hospital_login.html')

@app.route('/api/hospital/login', methods=['POST'])
def hospital_login_api():
    data = request.json
    required_fields = ['hospitalId', 'licenseNumber']
    
    for field in required_fields:
        if not data.get(field):
            return jsonify({"status": "error", "message": f"Missing required field: {field}"}), 400
    
    try:
        hospital = Hospital.query.filter_by(
            hospital_id=data.get('hospitalId'),
            license_number=data.get('licenseNumber')
        ).first()
        
        if not hospital:
            return jsonify({"status": "error", "message": "Invalid hospital credentials. Please check your Hospital ID and License Number."}), 401
        
        # Set hospital data in session
        registration_data['hospital'] = {
            'hospitalName': hospital.hospital_name,
            'hospitalId': hospital.hospital_id,
            'hospitalPasskey': hospital.hospital_passkey,
            'email': hospital.email,
            'adminName': hospital.administrator_name,
            'licenseNumber': hospital.license_number,
            'primaryPhone': hospital.phone
        }
        
        return jsonify({
            "status": "success",
            "message": f"Welcome back, {hospital.hospital_name}! You can now register staff, patients, and caregivers.",
            "hospitalName": hospital.hospital_name
        })
        
    except Exception as e:
        print(f"[ERROR] Hospital login failed: {str(e)}")
        return jsonify({"status": "error", "message": "Login failed. Please try again."}), 500

@app.route('/staff')
def staff_registration():
    return render_template('staff.html')

@app.route('/patient')
def patient_registration():
    return render_template('patient.html')

@app.route('/caregiver')
def caregiver_registration():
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

@app.route('/sms_test')
def sms_test():
    return render_template('sms_test.html')

@app.route('/api/get_caregivers')
def get_caregivers():
    try:
        caregivers = Caregiver.query.filter_by(is_active=True).all()
        caregivers_data = []
        for caregiver in caregivers:
            caregivers_data.append({
                'fullName': caregiver.full_name,
                'primaryPhone': caregiver.primary_phone,
                'email': caregiver.email,
                'contactMethod': caregiver.contact_method
            })
        return jsonify({'caregivers': caregivers_data})
    except Exception as e:
        return jsonify({'caregivers': [], 'error': str(e)})

@app.route('/send_auth')
def send_auth_page():
    return send_from_directory('.', 'send_auth_email.html')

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
            # Hospital already exists, log them in instead
            registration_data['hospital'] = {
                'hospitalName': existing_hospital.hospital_name,
                'hospitalId': existing_hospital.hospital_id,
                'hospitalPasskey': existing_hospital.hospital_passkey,
                'email': existing_hospital.email,
                'adminName': existing_hospital.administrator_name,
                'licenseNumber': existing_hospital.license_number,
                'primaryPhone': existing_hospital.phone
            }
            return jsonify({
                "status": "success", 
                "message": "Hospital login successful",
                "hospitalPasskey": existing_hospital.hospital_passkey,
                "emailStatus": "Existing hospital logged in",
                "note": f"Welcome back! You can now register staff, patients, and caregivers."
            })
        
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
        print(f"[ERROR] Hospital registration failed: {str(e)}")
        print(f"[ERROR] Data received: {data}")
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
        
        # If no hospital in memory, check database
        if not hospital_id:
            hospitals = Hospital.query.all()
            if not hospitals:
                return jsonify({"status": "error", "message": "No hospitals found. Please register a hospital first."}), 400
            
            hospital = hospitals[0]
            hospital_id = hospital.hospital_id
            hospital_data = {
                'hospitalName': hospital.hospital_name,
                'hospitalId': hospital.hospital_id,
                'hospitalPasskey': hospital.hospital_passkey,
                'email': hospital.email,
                'adminName': hospital.administrator_name,
                'licenseNumber': hospital.license_number,
                'primaryPhone': hospital.phone
            }
            registration_data['hospital'] = hospital_data
        
        existing_staff = Staff.query.filter_by(staff_id=data.get('employeeId'), hospital_id=hospital_id).first()
        if existing_staff:
            return jsonify({"status": "error", "message": f"Employee ID {data.get('employeeId')} already exists"}), 400
        
        new_staff = Staff(
            full_name=data.get('fullName'),
            staff_id=data.get('employeeId'),
            role=data.get('role'),
            department=data.get('department'),
            shift_schedule=data.get('shift'),
            phone=data.get('phoneNumber'),
            email=data.get('email'),
            hospital_id=hospital_id
        )
        
        db.session.add(new_staff)
        db.session.commit()
        
        registration_data['staff'].append(data)
        
        email_sent = email_service.send_staff_registration_basic(data, hospital_data.get('hospitalName'), hospital_id)
        email_status = "Registration report sent to your email" if email_sent else "Email sending failed"
        
        return jsonify({
            "status": "success", 
            "message": "Staff member registered successfully",
            "emailStatus": email_status
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"[ERROR] Staff registration failed: {str(e)}")
        print(f"[ERROR] Data received: {data}")
        return jsonify({"status": "error", "message": f"Registration failed: {str(e)}"}), 500

@app.route('/api/register/patient', methods=['POST'])
def register_patient():
    data = request.json
    print(f"[DEBUG] Patient registration data: {data}")
    
    try:
        # First check in-memory data, then check database
        hospital_data = registration_data.get('hospital', {})
        hospital_id = hospital_data.get('hospitalId')
        
        # If no hospital in memory, check if any hospital exists in database
        if not hospital_id:
            hospitals = Hospital.query.all()
            if not hospitals:
                return jsonify({"status": "error", "message": "No hospitals found. Please register a hospital first."}), 400
            
            # Use the first hospital found (or you could ask user to specify)
            hospital = hospitals[0]
            hospital_id = hospital.hospital_id
            hospital_data = {
                'hospitalName': hospital.hospital_name,
                'hospitalId': hospital.hospital_id,
                'hospitalPasskey': hospital.hospital_passkey,
                'email': hospital.email,
                'adminName': hospital.administrator_name,
                'licenseNumber': hospital.license_number,
                'primaryPhone': hospital.phone
            }
            registration_data['hospital'] = hospital_data
        
        # Get patient data with flexible field names
        patient_name = data.get('fullName') or data.get('patientName') or data.get('name')
        patient_id = data.get('patientId') or data.get('id')
        room_number = data.get('roomNumber') or data.get('room')
        bed_number = data.get('bedNumber') or data.get('bed')
        admission_date = data.get('admissionDate') or data.get('admission')
        condition = data.get('primaryCondition') or data.get('medicalCondition') or data.get('condition')
        
        # Basic validation
        if not patient_name:
            return jsonify({"status": "error", "message": "Patient name is required"}), 400
        if not patient_id:
            return jsonify({"status": "error", "message": "Patient ID is required"}), 400
        if not room_number:
            return jsonify({"status": "error", "message": "Room number is required"}), 400
        if not bed_number:
            return jsonify({"status": "error", "message": "Bed number is required"}), 400
        if not condition:
            return jsonify({"status": "error", "message": "Medical condition is required"}), 400
        
        # Check if patient already exists
        existing_patient = Patient.query.filter_by(patient_id=patient_id, hospital_id=hospital_id).first()
        if existing_patient:
            return jsonify({"status": "error", "message": f"Patient ID {patient_id} already exists"}), 400
        
        # Create new patient
        new_patient = Patient(
            full_name=patient_name,
            patient_id=patient_id,
            gender=data.get('gender', 'Not specified'),
            room_number=str(room_number),
            bed_number=str(bed_number),
            admission_date=datetime.strptime(admission_date, '%Y-%m-%d').date() if admission_date else datetime.now().date(),
            primary_condition=condition,
            department=data.get('department', 'ICU'),
            care_level=data.get('careLevel', 'standard'),
            hospital_id=hospital_id
        )
        
        db.session.add(new_patient)
        db.session.commit()
        
        # Store in registration data
        patient_data = {
            'patientName': patient_name,
            'patientId': patient_id,
            'roomNumber': room_number,
            'bedNumber': bed_number,
            'medicalCondition': condition,
            'gender': data.get('gender', 'Not specified'),
            'admissionDate': admission_date or datetime.now().strftime('%Y-%m-%d')
        }
        registration_data['patients'].append(patient_data)
        
        # Send email to hospital admin
        email_sent = email_service.send_patient_registration(patient_data, hospital_data.get('hospitalName'))
        # Also try to send to hospital email from database if different
        if hospital_data.get('email'):
            try:
                email_service._send_email(hospital_data.get('email'), 
                    f"Patient Registration - {patient_name}", 
                    f"Patient {patient_name} (ID: {patient_id}) has been registered in Room {room_number}, Bed {bed_number}")
            except:
                pass
        
        # Send 5-factor authentication to all staff immediately after patient registration
        staff_data = registration_data.get('staff', [])
        if staff_data:
            # Get unique room numbers from all patients
            all_patients = registration_data.get('patients', [])
            room_numbers = list(set([p.get('roomNumber') for p in all_patients if p.get('roomNumber')]))
            
            # Send complete authentication to all staff
            auth_emails_sent = 0
            for staff in staff_data:
                auth_sent = email_service.send_complete_authentication(
                    staff, 
                    hospital_data.get('hospitalName'), 
                    hospital_data.get('hospitalId'),
                    hospital_data,
                    room_numbers
                )
                if auth_sent:
                    auth_emails_sent += 1
        
        email_status = f"Registration report sent to hospital email. 5-factor authentication sent to {auth_emails_sent if staff_data else 0} staff members" if email_sent else "Email sending failed"
        
        return jsonify({
            "status": "success", 
            "message": "Patient registered successfully",
            "emailStatus": email_status
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"[ERROR] Patient registration failed: {str(e)}")
        print(f"[ERROR] Data received: {data}")
        return jsonify({"status": "error", "message": f"Registration failed: {str(e)}"}), 500

@app.route('/api/register/caregiver', methods=['POST'])
def register_caregiver():
    data = request.json
    print(f"[DEBUG] Caregiver registration data: {data}")
    
    # Core required fields only
    required_fields = ['fullName', 'relationship', 'primaryPhone', 'email', 'contactMethod']
    
    for field in required_fields:
        if not data.get(field):
            return jsonify({"status": "error", "message": f"Missing required field: {field}"}), 400
    
    try:
        hospital_data = registration_data.get('hospital', {})
        hospital_id = hospital_data.get('hospitalId')
        
        # If no hospital in memory, check database
        if not hospital_id:
            hospitals = Hospital.query.all()
            if not hospitals:
                return jsonify({"status": "error", "message": "No hospitals found. Please register a hospital first."}), 400
            
            hospital = hospitals[0]
            hospital_id = hospital.hospital_id
            hospital_data = {
                'hospitalName': hospital.hospital_name,
                'hospitalId': hospital.hospital_id,
                'hospitalPasskey': hospital.hospital_passkey,
                'email': hospital.email,
                'adminName': hospital.administrator_name,
                'licenseNumber': hospital.license_number,
                'primaryPhone': hospital.phone
            }
            registration_data['hospital'] = hospital_data
        
        # Generate unique caregiver ID
        existing_count = Caregiver.query.count()
        caregiver_id = f"CG{existing_count + 1:03d}"
        
        # Ensure uniqueness
        while Caregiver.query.filter_by(caregiver_id=caregiver_id).first():
            existing_count += 1
            caregiver_id = f"CG{existing_count + 1:03d}"
        
        new_caregiver = Caregiver(
            caregiver_id=caregiver_id,
            full_name=data.get('fullName'),
            relationship=data.get('relationship'),
            primary_phone=data.get('primaryPhone'),
            email=data.get('email'),
            access_level=data.get('accessLevel', 'notifications'),
            contact_method=data.get('contactMethod'),
            notifications_enabled=True,
            decision_making=data.get('decisionMaking', 'no'),
            availability=data.get('availability', '24-7')
        )
        
        db.session.add(new_caregiver)
        db.session.commit()
        
        # Store caregiver data with generated ID
        caregiver_data = data.copy()
        caregiver_data['caregiverId'] = caregiver_id
        registration_data['caregivers'].append(caregiver_data)
        
        email_sent = email_service.send_caregiver_registration(caregiver_data, hospital_data.get('hospitalName'))
        email_status = "Registration report sent to hospital email" if email_sent else "Email sending failed"
        
        return jsonify({
            "status": "success", 
            "message": f"Caregiver registered successfully with ID: {caregiver_id}",
            "caregiverId": caregiver_id,
            "emailStatus": email_status
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"[ERROR] Caregiver registration failed: {str(e)}")
        print(f"[ERROR] Data received: {data}")
        return jsonify({"status": "error", "message": f"Registration failed: {str(e)}"}), 500

@app.route('/api/modules/complete', methods=['POST'])
def complete_modules():
    """Module selection complete - authentication already sent after patient registration"""
    try:
        hospital_data = registration_data.get('hospital', {})
        staff_data = registration_data.get('staff', [])
        patients_data = registration_data.get('patients', [])
        
        if not hospital_data or not staff_data or not patients_data:
            return jsonify({"status": "error", "message": "Registration data incomplete"}), 400
        
        # Get unique room numbers from patients
        room_numbers = list(set([patient.get('roomNumber') for patient in patients_data]))
        
        return jsonify({
            "status": "success",
            "message": f"Module selection complete. 5-factor authentication was already sent to {len(staff_data)} staff members after patient registration.",
            "roomNumbers": room_numbers,
            "note": "Staff can now access ICU Dashboard with their credentials"
        })
        
    except Exception as e:
        return jsonify({"status": "error", "message": f"Module completion failed: {str(e)}"}), 500

@app.route('/api/icu/authenticate', methods=['POST'])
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
            staff_id=data.get('nurseId'),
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

@app.route('/api/icu/session')
def check_icu_session():
    """Check if user has an active ICU session"""
    try:
        session_id = request.cookies.get('icu_session_id')
        if not session_id:
            return jsonify({"status": "error", "message": "No active session"}), 401
        
        session = validate_icu_session(session_id)
        if not session:
            return jsonify({"status": "error", "message": "Invalid session"}), 401
        
        # Get hospital and staff details
        hospital = Hospital.query.filter_by(hospital_id=session.hospital_id).first()
        staff = Staff.query.filter_by(staff_id=session.nurse_id, hospital_id=session.hospital_id).first()
        
        return jsonify({
            "status": "success",
            "message": "Active session found",
            "session": {
                "hospitalId": session.hospital_id,
                "hospitalName": hospital.hospital_name if hospital else "Unknown Hospital",
                "nurseId": session.nurse_id,
                "nurseName": staff.full_name if staff else "Unknown Nurse",
                "roomNumber": session.room_number
            }
        })
        
    except Exception as e:
        return jsonify({"status": "error", "message": f"Session check failed: {str(e)}"}), 500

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
                'patientName': patient.full_name,
                'gender': patient.gender,
                'bedNumber': patient.bed_number,
                'medicalCondition': patient.primary_condition,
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

@app.route('/api/get_patients')
def get_patients():
    try:
        # Check if user has an active ICU session
        session_id = request.cookies.get('icu_session_id')
        if session_id:
            session = validate_icu_session(session_id)
            if session:
                # Only show patients from the nurse's authorized room
                patients = Patient.query.filter_by(
                    hospital_id=session.hospital_id,
                    room_number=session.room_number
                ).all()
            else:
                # Invalid session, show no patients
                return jsonify({'patients': []})
        else:
            # No session, show all patients (for general access)
            patients = Patient.query.all()
        
        patients_data = []
        for patient in patients:
            patients_data.append({
                'fullName': patient.full_name,
                'patientId': patient.patient_id,
                'bedNumber': patient.bed_number,
                'roomNumber': patient.room_number,
                'primaryCondition': patient.primary_condition,
                'gender': patient.gender,
                'admissionDate': patient.admission_date.strftime('%Y-%m-%d') if patient.admission_date else None,
                'department': patient.department,
                'careLevel': patient.care_level
            })
        return jsonify({'patients': patients_data})
    except Exception as e:
        print(f"[ERROR] Failed to get patients: {str(e)}")
        return jsonify({'patients': [], 'error': str(e)})

@app.route('/start_monitoring', methods=['POST'])
def start_monitoring():
    try:
        data = request.json
        patient_name = data.get('patientName', 'Unknown Patient')
        bed_number = data.get('bedNumber', 'Unknown Bed')
        features = data.get('features', [])
        
        # Store patient info globally
        global patient_info
        patient_info['name'] = patient_name
        patient_info['bed_number'] = bed_number
        
        return jsonify({
            'status': 'success',
            'message': f'Monitoring started for {patient_name}',
            'features': features
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to start monitoring: {str(e)}'
        }), 500

@app.route('/get_selected_button')
def get_selected_button():
    global selected_button, detected_button
    button_names = {
        1: "Call Nurse",
        2: "Water",
        3: "Food", 
        4: "Bathroom",
        5: "Emergency"
    }
    
    current_button = selected_button or detected_button
    return jsonify({
        'button': current_button,
        'text': button_names.get(current_button, 'None') if current_button else 'None',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/set_button', methods=['POST'])
def set_button():
    global selected_button, latest_request
    try:
        data = request.json
        button = data.get('button')
        
        if button and 1 <= button <= 5:
            selected_button = button
            
            # Get actual patient data from database
            patients = Patient.query.all()
            current_patient = patients[0] if patients else None
            
            patient_request = PatientRequest(
                patient_id=current_patient.patient_id if current_patient else 'Unknown',
                request_type=button,
                request_method='gesture',
                request_message=f"Patient {current_patient.full_name if current_patient else 'Unknown'} requested: {['', 'Call Nurse', 'Water', 'Food', 'Bathroom', 'Emergency'][button]}",
                room_number=current_patient.room_number if current_patient else 'Unknown',
                urgency_level='critical' if button == 5 else 'normal'
            )
            
            try:
                db.session.add(patient_request)
                db.session.commit()
            except:
                pass  # Continue even if database save fails
            
            latest_request = {
                'type': button,
                'message': f"Patient requested: {['', 'Call Nurse', 'Water', 'Food', 'Bathroom', 'Emergency'][button]}",
                'timestamp': datetime.now().isoformat()
            }
            
            # Send UNLIMITED SMS to all registered caregiver phone numbers
            try:
                patient_id = current_patient.patient_id if current_patient else 'Unknown'
                # Unlimited SMS using multiple methods
                notify_all_caregivers(patient_id, button)
            except Exception as e:
                print(f"[ERROR] SMS notification failed: {str(e)}")
                # Fallback to single SMS
                try:
                    send_patient_sms_alert(patient_id, button)
                except:
                    pass
            
            return jsonify({'status': 'success', 'button': button})
        else:
            return jsonify({'status': 'error', 'message': 'Invalid button'}), 400
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/send_complete_auth', methods=['POST'])
def send_complete_auth_manual():
    """Manually send complete 5-factor authentication to all staff"""
    try:
        # Get hospital data from database if not in memory
        hospital_data = registration_data.get('hospital', {})
        if not hospital_data:
            hospitals = Hospital.query.all()
            if hospitals:
                hospital = hospitals[0]
                hospital_data = {
                    'hospitalName': hospital.hospital_name,
                    'hospitalId': hospital.hospital_id,
                    'hospitalPasskey': hospital.hospital_passkey,
                    'email': hospital.email,
                    'adminName': hospital.administrator_name,
                    'licenseNumber': hospital.license_number,
                    'primaryPhone': hospital.phone
                }
        
        # Get staff data from database
        staff_list = Staff.query.all()
        staff_data = []
        for staff in staff_list:
            staff_data.append({
                'fullName': staff.full_name,
                'employeeId': staff.staff_id,
                'email': staff.email,
                'role': staff.role,
                'department': staff.department
            })
        
        # Get patients data from database
        patients_list = Patient.query.all()
        patients_data = []
        room_numbers = set()
        for patient in patients_list:
            patients_data.append({
                'patientName': patient.full_name,
                'roomNumber': patient.room_number
            })
            room_numbers.add(patient.room_number)
        
        room_numbers = list(room_numbers)
        
        if not hospital_data or not staff_data:
            return jsonify({"status": "error", "message": "Hospital or staff data not found"}), 400
        
        # Send complete authentication to all staff
        emails_sent = 0
        for staff in staff_data:
            email_sent = email_service.send_complete_authentication(
                staff, 
                hospital_data.get('hospitalName'), 
                hospital_data.get('hospitalId'),
                hospital_data,
                room_numbers
            )
            if email_sent:
                emails_sent += 1
        
        return jsonify({
            "status": "success",
            "message": f"Complete 5-factor authentication sent to {emails_sent} staff members",
            "staffCount": len(staff_data),
            "roomNumbers": room_numbers,
            "hospitalName": hospital_data.get('hospitalName')
        })
        
    except Exception as e:
        print(f"[ERROR] Failed to send complete auth: {str(e)}")
        return jsonify({"status": "error", "message": f"Failed to send authentication: {str(e)}"}), 500

@app.route('/voice_command', methods=['POST'])
def voice_command():
    global selected_button
    try:
        data = request.json
        command = data.get('command', '').lower()
        
        # Simple voice command mapping
        voice_map = {
            'nurse': 1, 'help': 1, 'call': 1,
            'water': 2, 'drink': 2, 'thirsty': 2,
            'food': 3, 'eat': 3, 'hungry': 3,
            'bathroom': 4, 'toilet': 4, 'restroom': 4,
            'emergency': 5, 'urgent': 5, 'help me': 5
        }
        
        for keyword, button in voice_map.items():
            if keyword in command:
                selected_button = button
                return jsonify({
                    'status': 'success',
                    'button': button,
                    'message': f"Voice command detected: {command}"
                })
        
        return jsonify({
            'status': 'info',
            'message': f"Command not recognized: {command}"
        })
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/patient/details/<patient_id>')
def get_patient_details(patient_id):
    try:
        session_id = request.cookies.get('icu_session_id')
        if session_id:
            session = validate_icu_session(session_id)
            if not session:
                return jsonify({"status": "error", "message": "Invalid session"}), 401
            patient = Patient.query.filter_by(
                patient_id=patient_id,
                hospital_id=session.hospital_id,
                room_number=session.room_number
            ).first()
        else:
            patient = Patient.query.filter_by(patient_id=patient_id).first()
        
        if not patient:
            return jsonify({"status": "error", "message": "Patient not found"}), 404
        
        patient_data = {
            'full_name': patient.full_name,
            'patient_id': patient.patient_id,
            'gender': patient.gender,
            'room_number': patient.room_number,
            'bed_number': patient.bed_number,
            'admission_date': patient.admission_date.strftime('%Y-%m-%d') if patient.admission_date else None,
            'primary_condition': patient.primary_condition,
            'department': patient.department,
            'care_level': patient.care_level
        }
        
        return jsonify({"status": "success", "patient": patient_data})
        
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/icu/logout', methods=['POST'])
def icu_logout():
    try:
        session_id = request.cookies.get('icu_session_id')
        if session_id:
            session = ICUSession.query.filter_by(session_id=session_id).first()
            if session:
                db.session.delete(session)
                db.session.commit()
        
        response = jsonify({"status": "success", "message": "Logged out successfully"})
        response.set_cookie('icu_session_id', '', expires=0)
        return response
        
    except Exception as e:
        response = jsonify({"status": "success", "message": "Logged out"})
        response.set_cookie('icu_session_id', '', expires=0)
        return response

@app.route('/api/remove_patient', methods=['POST'])
def remove_patient():
    try:
        data = request.json
        patient_id = data.get('patient_id')
        
        if not patient_id:
            return jsonify({"status": "error", "message": "Patient ID is required"}), 400
        
        # Check if user has an active ICU session
        session_id = request.cookies.get('icu_session_id')
        if session_id:
            session = validate_icu_session(session_id)
            if not session:
                return jsonify({"status": "error", "message": "Invalid session"}), 401
            
            # Only allow removal of patients from the nurse's authorized room
            patient = Patient.query.filter_by(
                patient_id=patient_id,
                hospital_id=session.hospital_id,
                room_number=session.room_number
            ).first()
        else:
            # No session, allow general access (for testing)
            patient = Patient.query.filter_by(patient_id=patient_id).first()
        
        if not patient:
            return jsonify({"status": "error", "message": "Patient not found or access denied"}), 404
        
        # Remove patient from database
        db.session.delete(patient)
        db.session.commit()
        
        return jsonify({
            "status": "success",
            "message": f"Patient {patient.full_name} has been removed from monitoring"
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"[ERROR] Failed to remove patient: {str(e)}")
        return jsonify({"status": "error", "message": f"Failed to remove patient: {str(e)}"}), 500

@app.route('/api/test_sms', methods=['POST'])
def test_sms():
    """Test SMS functionality"""
    try:
        data = request.json
        phone = data.get('phone', '+919604226339')
        message = data.get('message', 'Test SMS from BedsideBot - System working!')
        
        # Direct SMS test using email-to-SMS
        import smtplib
        from email.mime.text import MIMEText
        
        try:
            # Clean phone number
            clean_phone = phone.replace('+', '').replace('-', '').replace(' ', '')
            
            # Try Indian carriers
            gateways = ['@airtelap.com', '@jiomsg.com', '@vimsg.com']
            
            for gateway in gateways:
                try:
                    to_email = clean_phone + gateway
                    
                    msg = MIMEText(message[:160])
                    msg['From'] = 'rahulspharande28@gmail.com'
                    msg['To'] = to_email
                    msg['Subject'] = ''
                    
                    server = smtplib.SMTP('smtp.gmail.com', 587)
                    server.starttls()
                    server.login('rahulspharande28@gmail.com', 'cmol wjnx hugt rwyx')
                    server.send_message(msg)
                    server.quit()
                    
                    return jsonify({
                        "status": "success",
                        "message": f"Email sent to {phone} via {gateway} (may take 1-5 minutes to receive)"
                    })
                except Exception as e:
                    print(f"Gateway {gateway} failed: {str(e)}")
                    continue
            
            # Try free SMS API as backup
            try:
                import requests
                api_url = "https://www.fast2sms.com/dev/bulkV2"
                payload = {
                    "authorization": "demo",
                    "sender_id": "FSTSMS", 
                    "message": message[:160],
                    "language": "english",
                    "route": "q",
                    "numbers": clean_phone
                }
                response = requests.post(api_url, data=payload, timeout=10)
                if response.status_code == 200:
                    return jsonify({
                        "status": "success",
                        "message": f"SMS sent to {phone} via Fast2SMS API"
                    })
            except:
                pass
            
            # Generate WhatsApp link as backup
            whatsapp_url = f"https://wa.me/{clean_phone}?text={message.replace(' ', '%20')}"
            return jsonify({
                "status": "success",
                "message": f"WhatsApp link for instant delivery: {whatsapp_url}",
                "whatsapp_url": whatsapp_url
            })
            
        except Exception as e:
            return jsonify({
                "status": "error",
                "message": f"SMS sending failed: {str(e)}"
            }), 500
            
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"SMS test failed: {str(e)}"
        }), 500

@app.route('/api/get_latest_request')
def get_latest_request():
    """Get latest patient request for ICU dashboard notifications"""
    global latest_request
    try:
        if latest_request:
            # Get patient info for the request
            patients = Patient.query.all()
            current_patient = patients[0] if patients else None
            
            if current_patient:
                request_data = {
                    'request': {
                        'patientName': current_patient.full_name,
                        'bedNumber': current_patient.bed_number,
                        'roomNumber': current_patient.room_number,
                        'requestType': latest_request['type'],
                        'message': latest_request['message'],
                        'timestamp': latest_request['timestamp']
                    }
                }
                # Clear the request after sending
                latest_request = None
                return jsonify(request_data)
        
        return jsonify({'request': None})
    except Exception as e:
        return jsonify({'request': None, 'error': str(e)})

@app.route('/api/simulate_request', methods=['POST'])
def simulate_request():
    """Simulate a patient request for testing"""
    try:
        data = request.json
        request_type = data.get('requestType', 5)  # Default to emergency
        
        # Get a patient for testing
        patients = Patient.query.all()
        if not patients:
            return jsonify({"status": "error", "message": "No patients registered"}), 400
        
        patient = patients[0]
        
        # Create patient request in database
        patient_request = PatientRequest(
            patient_id=patient.patient_id,
            request_type=request_type,
            request_method='manual_test',
            request_message=f"Test request from {patient.full_name}",
            room_number=patient.room_number,
            urgency_level='critical' if request_type == 5 else 'normal'
        )
        
        try:
            db.session.add(patient_request)
            db.session.commit()
        except:
            pass
        
        # Set global latest_request for ICU dashboard
        global latest_request
        latest_request = {
            'type': request_type,
            'message': f"Patient {patient.full_name} needs assistance",
            'timestamp': datetime.now().isoformat()
        }
        
        # Send SMS notifications
        try:
            notify_all_caregivers(patient.patient_id, request_type)
        except Exception as e:
            print(f"SMS notification failed: {str(e)}")
        
        return jsonify({
            "status": "success",
            "message": f"Request simulated for {patient.full_name}",
            "requestType": request_type
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Simulation failed: {str(e)}"
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)