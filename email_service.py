import smtplib
import os
from email.mime.text import MIMEText as MimeText
from email.mime.multipart import MIMEMultipart as MimeMultipart
from datetime import datetime

class EmailService:
    def __init__(self):
        self.service_type = os.environ.get('EMAIL_SERVICE', 'smtp').lower()
        self.smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.environ.get('SMTP_PORT', '587'))
        self.email_user = os.environ.get('EMAIL_USER', 'your-email@gmail.com')
        self.email_password = os.environ.get('EMAIL_PASSWORD', 'your-app-password')
        self.mailjet_api_key = os.environ.get('MAILJET_API_KEY', '')
        self.mailjet_secret_key = os.environ.get('MAILJET_SECRET_KEY', '')
        self.mailjet_from_email = os.environ.get('MAILJET_FROM_EMAIL', 'noreply@bedsidebot.com')
        self.mailjet_from_name = os.environ.get('MAILJET_FROM_NAME', 'BedsideBot Healthcare')
        
    def send_hospital_credentials(self, hospital_data):
        try:
            subject = "🏥 BedsideBot - Hospital Registration Complete | Full Report & Access Credentials"
            html_body = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; }}
                    .container {{ max-width: 700px; margin: 0 auto; background: white; }}
                    .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }}
                    .logo {{ width: 80px; height: 80px; background: white; border-radius: 50%; margin: 0 auto 15px; display: flex; align-items: center; justify-content: center; font-size: 32px; }}
                    .content {{ padding: 30px; }}
                    .section {{ background: #f8f9ff; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #667eea; }}
                    .detail-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin: 15px 0; }}
                    .detail-item {{ background: white; padding: 15px; border-radius: 6px; border: 1px solid #e2e8f0; }}
                    .detail-label {{ font-weight: bold; color: #4a5568; font-size: 12px; text-transform: uppercase; margin-bottom: 5px; }}
                    .detail-value {{ color: #2d3748; font-size: 14px; }}
                    .credentials {{ background: linear-gradient(135deg, #38a169 0%, #2f855a 100%); color: white; padding: 25px; border-radius: 8px; margin: 25px 0; }}
                    .cred-item {{ background: rgba(255,255,255,0.1); padding: 12px; border-radius: 6px; margin: 10px 0; }}
                    .appreciation {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 25px; border-radius: 8px; margin: 25px 0; text-align: center; }}
                    .footer {{ background: #f7fafc; padding: 25px; text-align: center; color: #718096; border-top: 1px solid #e2e8f0; }}
                    .btn {{ display: inline-block; background: #667eea; color: white; padding: 12px 25px; text-decoration: none; border-radius: 6px; margin: 10px 5px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="logo">🏥</div>
                        <h1 style="margin: 0; font-size: 32px; font-style: italic;">BedsideBot</h1>
                        <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 16px;">Advanced Healthcare Management System</p>
                        <h2 style="margin: 20px 0 0 0; font-weight: normal;">Hospital Registration Complete</h2>
                    </div>
                    
                    <div class="appreciation">
                        <h2 style="margin: 0 0 15px 0;">🙏 Thank You for Choosing BedsideBot!</h2>
                        <p style="margin: 0; font-size: 16px; opacity: 0.95;">We're honored that you've trusted BedsideBot to enhance your hospital's patient care. Your commitment to innovation in healthcare inspires us to deliver the best technology solutions.</p>
                    </div>
                    
                    <div class="content">
                        <h2 style="color: #667eea; margin-bottom: 10px;">🎉 Registration Successful!</h2>
                        <p>Dear <strong>{hospital_data.get('adminName', 'Administrator')}</strong>,</p>
                        <p>Your hospital <strong>{hospital_data.get('hospitalName')}</strong> has been successfully registered with BedsideBot Healthcare System.</p>
                        
                        <div class="section">
                            <h3 style="margin-top: 0; color: #4a5568;">📋 Complete Hospital Registration Details</h3>
                            <div class="detail-grid">
                                <div class="detail-item">
                                    <div class="detail-label">Hospital Name</div>
                                    <div class="detail-value">{hospital_data.get('hospitalName', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Hospital ID</div>
                                    <div class="detail-value">{hospital_data.get('hospitalId', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Administrator</div>
                                    <div class="detail-value">{hospital_data.get('adminName', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">License Number</div>
                                    <div class="detail-value">{hospital_data.get('licenseNumber', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Email Address</div>
                                    <div class="detail-value">{hospital_data.get('email', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Phone Number</div>
                                    <div class="detail-value">{hospital_data.get('primaryPhone', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Full Address</div>
                                    <div class="detail-value">{hospital_data.get('fullAddress', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">City, State, ZIP</div>
                                    <div class="detail-value">{hospital_data.get('city', 'N/A')}, {hospital_data.get('state', 'N/A')} {hospital_data.get('zipCode', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Total Beds</div>
                                    <div class="detail-value">{hospital_data.get('totalBeds', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">ICU Beds</div>
                                    <div class="detail-value">{hospital_data.get('icuBeds', 'N/A')}</div>
                                </div>
                            </div>
                        </div>
                        
                        <div class="credentials">
                            <h3 style="margin-top: 0; color: white;">🔐 ICU Dashboard Access Credentials</h3>
                            <div class="cred-item">
                                <strong>Hospital ID:</strong> {hospital_data.get('hospitalId')}
                            </div>
                            <div class="cred-item">
                                <strong>Hospital Passkey:</strong> {hospital_data.get('hospitalPasskey')}
                            </div>
                            <div class="cred-item">
                                <strong>License Number:</strong> {hospital_data.get('licenseNumber')}
                            </div>
                        </div>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="http://localhost:8080/icu_access" class="btn">🏥 Access ICU Dashboard</a>
                            <a href="http://localhost:8080/staff" class="btn">👩⚕️ Register Staff</a>
                        </div>
                    </div>
                    
                    <div class="footer">
                        <p><strong>BedsideBot Healthcare System</strong></p>
                        <p>Advanced Patient Care Technology | Secure • Reliable • Innovative</p>
                        <p>Registration completed on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                    </div>
                </div>
            </body>
            </html>
            """
            return self._send_email(hospital_data.get('email'), subject, html_body)
        except Exception as e:
            print(f"[ERROR] Failed to send hospital credentials email: {str(e)}")
            return False
    
    def send_staff_registration_basic(self, staff_data, hospital_name, hospital_id):
        try:
            subject = "👩⚕️ BedsideBot - Staff Registration Complete | Basic Report"
            html_body = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; }}
                    .container {{ max-width: 700px; margin: 0 auto; background: white; }}
                    .header {{ background: linear-gradient(135deg, #38a169 0%, #2f855a 100%); color: white; padding: 30px; text-align: center; }}
                    .logo {{ width: 80px; height: 80px; background: white; border-radius: 50%; margin: 0 auto 15px; display: flex; align-items: center; justify-content: center; font-size: 32px; }}
                    .content {{ padding: 30px; }}
                    .section {{ background: #f0fff4; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #38a169; }}
                    .detail-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin: 15px 0; }}
                    .detail-item {{ background: white; padding: 15px; border-radius: 6px; border: 1px solid #e2e8f0; }}
                    .detail-label {{ font-weight: bold; color: #4a5568; font-size: 12px; text-transform: uppercase; margin-bottom: 5px; }}
                    .detail-value {{ color: #2d3748; font-size: 14px; }}
                    .appreciation {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 25px; border-radius: 8px; margin: 25px 0; text-align: center; }}
                    .info {{ background: #e6f3ff; border: 1px solid #3182ce; padding: 20px; border-radius: 8px; margin: 20px 0; }}
                    .footer {{ background: #f7fafc; padding: 25px; text-align: center; color: #718096; border-top: 1px solid #e2e8f0; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="logo">👩⚕️</div>
                        <h1 style="margin: 0; font-size: 32px; font-style: italic;">BedsideBot</h1>
                        <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 16px;">Advanced Healthcare Management System</p>
                        <h2 style="margin: 20px 0 0 0; font-weight: normal;">Staff Registration Complete</h2>
                    </div>
                    
                    <div class="appreciation">
                        <h2 style="margin: 0 0 15px 0;">🙏 Thank You for Joining BedsideBot!</h2>
                        <p style="margin: 0; font-size: 16px; opacity: 0.95;">Welcome to the BedsideBot family! Your dedication to patient care combined with our technology will create exceptional healthcare experiences.</p>
                    </div>
                    
                    <div class="content">
                        <h2 style="color: #38a169; margin-bottom: 10px;">🎉 Registration Successful!</h2>
                        <p>Dear <strong>{staff_data.get('fullName')}</strong>,</p>
                        <p>You have been successfully registered as a medical staff member at <strong>{hospital_name}</strong>.</p>
                        
                        <div class="section">
                            <h3 style="margin-top: 0; color: #4a5568;">📋 Your Registration Details</h3>
                            <div class="detail-grid">
                                <div class="detail-item">
                                    <div class="detail-label">Full Name</div>
                                    <div class="detail-value">{staff_data.get('fullName', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Employee ID</div>
                                    <div class="detail-value">{staff_data.get('employeeId', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Role/Position</div>
                                    <div class="detail-value">{staff_data.get('role', 'N/A').title()}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Department</div>
                                    <div class="detail-value">{staff_data.get('department', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Work Shift</div>
                                    <div class="detail-value">{staff_data.get('shift', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Phone Number</div>
                                    <div class="detail-value">{staff_data.get('phoneNumber', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Email Address</div>
                                    <div class="detail-value">{staff_data.get('email', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Experience</div>
                                    <div class="detail-value">{staff_data.get('experience', 'N/A')} years</div>
                                </div>
                            </div>
                        </div>
                        
                        <div class="info">
                            <h4 style="margin-top: 0; color: #3182ce;">📧 Complete ICU Access Credentials Coming Soon!</h4>
                            <p>After all patients are registered and modules are selected, you will receive another email with your complete 5-factor authentication credentials for ICU Dashboard access.</p>
                            <p><strong>What you'll receive:</strong></p>
                            <ul>
                                <li>Hospital ID and Passkey</li>
                                <li>License Number</li>
                                <li>Your Staff ID</li>
                                <li>Available Room Numbers</li>
                            </ul>
                        </div>
                    </div>
                    
                    <div class="footer">
                        <p><strong>BedsideBot Healthcare System</strong></p>
                        <p>Advanced Patient Care Technology | Secure • Reliable • Innovative</p>
                        <p>Staff registration completed on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                    </div>
                </div>
            </body>
            </html>
            """
            return self._send_email(staff_data.get('email'), subject, html_body)
        except Exception as e:
            print(f"[ERROR] Failed to send staff registration email: {str(e)}")
            return False

    def send_complete_authentication(self, staff_data, hospital_name, hospital_id, hospital_data, room_numbers):
        try:
            subject = "🔐 BedsideBot - Complete 5-Factor ICU Authentication | Ready to Access"
            rooms_list = ", ".join(room_numbers) if room_numbers else "Contact Admin"
            
            html_body = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; }}
                    .container {{ max-width: 700px; margin: 0 auto; background: white; }}
                    .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }}
                    .logo {{ width: 80px; height: 80px; background: white; border-radius: 50%; margin: 0 auto 15px; display: flex; align-items: center; justify-content: center; font-size: 32px; }}
                    .content {{ padding: 30px; }}
                    .credentials {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 25px; border-radius: 8px; margin: 25px 0; }}
                    .cred-item {{ background: rgba(255,255,255,0.1); padding: 12px; border-radius: 6px; margin: 10px 0; }}
                    .info {{ background: #e6f3ff; border: 1px solid #3182ce; padding: 20px; border-radius: 8px; margin: 20px 0; }}
                    .footer {{ background: #f7fafc; padding: 25px; text-align: center; color: #718096; border-top: 1px solid #e2e8f0; }}
                    .btn {{ display: inline-block; background: #667eea; color: white; padding: 12px 25px; text-decoration: none; border-radius: 6px; margin: 10px 5px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="logo">🔐</div>
                        <h1 style="margin: 0; font-size: 32px; font-style: italic;">BedsideBot</h1>
                        <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 16px;">Advanced Healthcare Management System</p>
                        <h2 style="margin: 20px 0 0 0; font-weight: normal;">Complete ICU Authentication Ready</h2>
                    </div>
                    
                    <div class="content">
                        <h2 style="color: #667eea; margin-bottom: 10px;">🎉 Your ICU Dashboard Access is Ready!</h2>
                        <p>Dear <strong>{staff_data.get('fullName')}</strong>,</p>
                        <p>All registrations are complete! Here are your complete 5-factor authentication credentials for ICU Dashboard access.</p>
                        
                        <div class="credentials">
                            <h3 style="margin-top: 0; color: white;">🔐 Complete 5-Factor ICU Dashboard Authentication</h3>
                            <p style="margin-bottom: 20px; opacity: 0.9;">Use ALL these credentials to access the ICU Dashboard:</p>
                            <div class="cred-item">
                                <strong>1. Hospital ID:</strong> {hospital_id}
                            </div>
                            <div class="cred-item">
                                <strong>2. Hospital Passkey:</strong> {hospital_data.get('hospitalPasskey', 'Contact Admin')}
                            </div>
                            <div class="cred-item">
                                <strong>3. License Number:</strong> {hospital_data.get('licenseNumber', 'Contact Admin')}
                            </div>
                            <div class="cred-item">
                                <strong>4. Your Staff ID (Nurse ID):</strong> {staff_data.get('employeeId')}
                            </div>
                            <div class="cred-item">
                                <strong>5. Available Room Numbers:</strong> {rooms_list}
                            </div>
                            <div style="background: rgba(255,255,255,0.2); padding: 15px; border-radius: 6px; margin: 15px 0;">
                                <strong>🔒 Security Note:</strong> All 5 credentials are required for access. You can only view patients in the room number you specify during login.
                            </div>
                        </div>
                        
                        <div class="info">
                            <h4 style="margin-top: 0; color: #3182ce;">📋 Step-by-Step ICU Dashboard Login</h4>
                            <ol style="margin: 10px 0;">
                                <li>Go to: <a href="http://localhost:8080/icu_access">ICU Dashboard Login</a></li>
                                <li>Enter <strong>Hospital ID:</strong> {hospital_id}</li>
                                <li>Enter <strong>Hospital Passkey:</strong> {hospital_data.get('hospitalPasskey', 'Contact Admin')}</li>
                                <li>Enter <strong>License Number:</strong> {hospital_data.get('licenseNumber', 'Contact Admin')}</li>
                                <li>Enter <strong>Your Staff ID:</strong> {staff_data.get('employeeId')}</li>
                                <li>Enter <strong>Room Number:</strong> Choose from: {rooms_list}</li>
                                <li>Click Login to access your room-specific dashboard</li>
                            </ol>
                        </div>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="http://localhost:8080/icu_access" class="btn">🏥 Access ICU Dashboard</a>
                        </div>
                    </div>
                    
                    <div class="footer">
                        <p><strong>BedsideBot Healthcare System</strong></p>
                        <p>Advanced Patient Care Technology | Secure • Reliable • Innovative</p>
                        <p>Complete authentication sent on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                    </div>
                </div>
            </body>
            </html>
            """
            return self._send_email(staff_data.get('email'), subject, html_body)
        except Exception as e:
            print(f"[ERROR] Failed to send complete authentication email: {str(e)}")
            return False

    def send_patient_registration(self, patient_data, hospital_name):
        try:
            subject = "🏥 BedsideBot - Patient Registration Complete | Full Report"
            html_body = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; }}
                    .container {{ max-width: 700px; margin: 0 auto; background: white; }}
                    .header {{ background: linear-gradient(135deg, #3182ce 0%, #2c5282 100%); color: white; padding: 30px; text-align: center; }}
                    .logo {{ width: 80px; height: 80px; background: white; border-radius: 50%; margin: 0 auto 15px; display: flex; align-items: center; justify-content: center; font-size: 32px; }}
                    .content {{ padding: 30px; }}
                    .section {{ background: #ebf8ff; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #3182ce; }}
                    .detail-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin: 15px 0; }}
                    .detail-item {{ background: white; padding: 15px; border-radius: 6px; border: 1px solid #e2e8f0; }}
                    .detail-label {{ font-weight: bold; color: #4a5568; font-size: 12px; text-transform: uppercase; margin-bottom: 5px; }}
                    .detail-value {{ color: #2d3748; font-size: 14px; }}
                    .footer {{ background: #f7fafc; padding: 25px; text-align: center; color: #718096; border-top: 1px solid #e2e8f0; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="logo">🏥</div>
                        <h1 style="margin: 0; font-size: 32px; font-style: italic;">BedsideBot</h1>
                        <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 16px;">Advanced Healthcare Management System</p>
                        <h2 style="margin: 20px 0 0 0; font-weight: normal;">Patient Registration Complete</h2>
                    </div>
                    
                    <div class="content">
                        <h2 style="color: #3182ce; margin-bottom: 10px;">🎉 Patient Registration Successful!</h2>
                        <p>Patient <strong>{patient_data.get('patientName')}</strong> has been successfully registered at <strong>{hospital_name}</strong>.</p>
                        
                        <div class="section">
                            <h3 style="margin-top: 0; color: #4a5568;">📋 Patient Registration Details</h3>
                            <div class="detail-grid">
                                <div class="detail-item">
                                    <div class="detail-label">Patient Name</div>
                                    <div class="detail-value">{patient_data.get('patientName', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Patient ID</div>
                                    <div class="detail-value">{patient_data.get('patientId', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Age</div>
                                    <div class="detail-value">{patient_data.get('age', 'N/A')} years</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Gender</div>
                                    <div class="detail-value">{patient_data.get('gender', 'N/A').title()}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Room Number</div>
                                    <div class="detail-value">{patient_data.get('roomNumber', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Bed Number</div>
                                    <div class="detail-value">{patient_data.get('bedNumber', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Admission Date</div>
                                    <div class="detail-value">{patient_data.get('admissionDate', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Medical Condition</div>
                                    <div class="detail-value">{patient_data.get('medicalCondition', 'N/A')}</div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="footer">
                        <p><strong>BedsideBot Healthcare System</strong></p>
                        <p>Advanced Patient Care Technology | Secure • Reliable • Innovative</p>
                        <p>Patient registration completed on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                    </div>
                </div>
            </body>
            </html>
            """
            return self._send_email(patient_data.get('email', ''), subject, html_body)
        except Exception as e:
            print(f"[ERROR] Failed to send patient registration email: {str(e)}")
            return False

    def send_caregiver_registration(self, caregiver_data, hospital_name):
        try:
            subject = "👨👩👧👦 BedsideBot - Caregiver Registration Complete | Full Report"
            html_body = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; }}
                    .container {{ max-width: 700px; margin: 0 auto; background: white; }}
                    .header {{ background: linear-gradient(135deg, #ed8936 0%, #dd6b20 100%); color: white; padding: 30px; text-align: center; }}
                    .logo {{ width: 80px; height: 80px; background: white; border-radius: 50%; margin: 0 auto 15px; display: flex; align-items: center; justify-content: center; font-size: 32px; }}
                    .content {{ padding: 30px; }}
                    .section {{ background: #fffaf0; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #ed8936; }}
                    .detail-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin: 15px 0; }}
                    .detail-item {{ background: white; padding: 15px; border-radius: 6px; border: 1px solid #e2e8f0; }}
                    .detail-label {{ font-weight: bold; color: #4a5568; font-size: 12px; text-transform: uppercase; margin-bottom: 5px; }}
                    .detail-value {{ color: #2d3748; font-size: 14px; }}
                    .footer {{ background: #f7fafc; padding: 25px; text-align: center; color: #718096; border-top: 1px solid #e2e8f0; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <div class="logo">👨👩👧👦</div>
                        <h1 style="margin: 0; font-size: 32px; font-style: italic;">BedsideBot</h1>
                        <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 16px;">Advanced Healthcare Management System</p>
                        <h2 style="margin: 20px 0 0 0; font-weight: normal;">Caregiver Registration Complete</h2>
                    </div>
                    
                    <div class="content">
                        <h2 style="color: #ed8936; margin-bottom: 10px;">🎉 Caregiver Registration Successful!</h2>
                        <p>Dear <strong>{caregiver_data.get('fullName')}</strong>,</p>
                        <p>You have been successfully registered as a caregiver at <strong>{hospital_name}</strong>.</p>
                        
                        <div class="section">
                            <h3 style="margin-top: 0; color: #4a5568;">📋 Caregiver Registration Details</h3>
                            <div class="detail-grid">
                                <div class="detail-item">
                                    <div class="detail-label">Caregiver Name</div>
                                    <div class="detail-value">{caregiver_data.get('fullName', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Relationship</div>
                                    <div class="detail-value">{caregiver_data.get('relationship', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Primary Phone</div>
                                    <div class="detail-value">{caregiver_data.get('primaryPhone', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Email Address</div>
                                    <div class="detail-value">{caregiver_data.get('email', 'N/A')}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Contact Method</div>
                                    <div class="detail-value">{caregiver_data.get('contactMethod', 'N/A').title()}</div>
                                </div>
                                <div class="detail-item">
                                    <div class="detail-label">Emergency Contact</div>
                                    <div class="detail-value">{'Yes' if caregiver_data.get('emergencyContact') else 'No'}</div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="footer">
                        <p><strong>BedsideBot Healthcare System</strong></p>
                        <p>Advanced Patient Care Technology | Secure • Reliable • Innovative</p>
                        <p>Caregiver registration completed on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                    </div>
                </div>
            </body>
            </html>
            """
            return self._send_email(caregiver_data.get('email'), subject, html_body)
        except Exception as e:
            print(f"[ERROR] Failed to send caregiver registration email: {str(e)}")
            return False
    
    def _send_email(self, to_email, subject, html_body):
        if self.service_type == 'mailjet':
            return self._send_mailjet_email(to_email, subject, html_body)
        else:
            return self._send_smtp_email(to_email, subject, html_body)
    
    def _send_smtp_email(self, to_email, subject, html_body):
        try:
            # Use working Gmail credentials directly
            gmail_user = "rahulspharande28@gmail.com"
            gmail_password = "cmol wjnx hugt rwyx"
            
            msg = MimeMultipart('alternative')
            msg['From'] = gmail_user
            msg['To'] = to_email
            msg['Subject'] = subject
            html_part = MimeText(html_body, 'html')
            msg.attach(html_part)
            
            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()
                server.login(gmail_user, gmail_password)
                server.send_message(msg)
            
            print(f"[SUCCESS] SMTP Email sent to {to_email}")
            return True
        except Exception as e:
            print(f"[ERROR] SMTP Failed to send email to {to_email}: {str(e)}")
            return False
    
    def _send_mailjet_email(self, to_email, subject, html_body):
        try:
            import requests
            url = 'https://api.mailjet.com/v3.1/send'
            data = {
                'Messages': [{
                    'From': {
                        'Email': self.mailjet_from_email,
                        'Name': self.mailjet_from_name
                    },
                    'To': [{'Email': to_email}],
                    'Subject': subject,
                    'HTMLPart': html_body
                }]
            }
            
            response = requests.post(url, auth=(self.mailjet_api_key, self.mailjet_secret_key), json=data)
            
            if response.status_code == 200:
                print(f"[SUCCESS] Mailjet Email sent to {to_email}")
                return True
            else:
                print(f"[ERROR] Mailjet API error: {response.status_code} - {response.text}")
                return False
        except ImportError:
            print("[ERROR] 'requests' library not installed. Install with: pip install requests")
            return False
        except Exception as e:
            print(f"[ERROR] Mailjet Failed to send email to {to_email}: {str(e)}")
            return False

email_service = EmailService()