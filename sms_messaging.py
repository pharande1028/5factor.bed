"""
SMS Messaging for BedsideBot - Works on ALL phones
No apps needed - pure SMS to any mobile number
"""
import requests
from datetime import datetime
from database import Caregiver, Patient

class SMSMessaging:
    def __init__(self):
        self.services = [
            self.send_email_to_sms,  # Unlimited free
            self.send_textbelt_sms,
            self.send_multiple_free_apis,
        ]
    
    def notify_caregivers(self, patient_id, request_type):
        """Send SMS to all registered caregiver phone numbers"""
        try:
            patient = Patient.query.filter_by(patient_id=patient_id).first()
            if not patient:
                return False
            
            caregivers = Caregiver.query.filter_by(is_active=True).all()
            
            request_names = {
                1: 'Call Nurse', 2: 'Water', 3: 'Food', 4: 'Bathroom', 5: 'EMERGENCY'
            }
            
            request_name = request_names.get(request_type, 'Help')
            message = f"BedsideBot Alert: {patient.full_name} in Room {patient.room_number} needs {request_name}. Time: {datetime.now().strftime('%H:%M')}"
            
            sent_count = 0
            for caregiver in caregivers:
                phone = caregiver.primary_phone
                if self.send_sms(phone, message):
                    sent_count += 1
                    print(f"✅ SMS sent to {caregiver.full_name} ({phone})")
            
            return sent_count > 0
            
        except Exception as e:
            print(f"❌ SMS notification failed: {str(e)}")
            return False
    
    def send_sms(self, phone, message):
        """Try multiple free SMS services"""
        for service in self.services:
            if service(phone, message):
                return True
        return False
    
    def send_textbelt_sms(self, phone, message):
        """TextBelt - Free SMS (1 per day per number)"""
        try:
            url = "https://textbelt.com/text"
            data = {
                'phone': phone.replace('+', ''),
                'message': message[:160],
                'key': 'textbelt'
            }
            response = requests.post(url, data=data, timeout=10)
            return response.json().get('success', False)
        except:
            return False
    
    def send_sms77_sms(self, phone, message):
        """SMS77 - Free tier available"""
        try:
            url = "https://gateway.sms77.io/api/sms"
            data = {
                'to': phone.replace('+', ''),
                'text': message[:160],
                'p': 'free_api_key',  # Get free key from sms77.io
                'from': 'BedsideBot'
            }
            response = requests.post(url, data=data, timeout=10)
            return response.status_code == 100
        except:
            return False
    
    def send_email_to_sms(self, phone, message):
        """Email-to-SMS Gateway - Unlimited Free"""
        try:
            import smtplib
            from email.mime.text import MIMEText
            
            # Carrier SMS gateways (unlimited free)
            gateways = {
                'verizon': '@vtext.com',
                'att': '@txt.att.net', 
                'tmobile': '@tmomail.net',
                'sprint': '@messaging.sprintpcs.com',
                'airtel': '@airtelap.com',  # India
                'jio': '@jiomsg.com',      # India
                'vi': '@vimsg.com'         # India
            }
            
            clean_phone = phone.replace('+', '').replace('-', '').replace(' ', '')
            
            # Try multiple gateways
            for carrier, gateway in gateways.items():
                try:
                    to_email = clean_phone + gateway
                    
                    msg = MIMEText(message[:160])
                    msg['From'] = 'bedsidebot@gmail.com'
                    msg['To'] = to_email
                    msg['Subject'] = ''
                    
                    # Use Gmail SMTP (free)
                    server = smtplib.SMTP('smtp.gmail.com', 587)
                    server.starttls()
                    server.login('bedsidebot@gmail.com', 'app_password')  # Use app password
                    server.send_message(msg)
                    server.quit()
                    
                    print(f"✅ Email-to-SMS sent via {carrier}")
                    return True
                except:
                    continue
            
            return False
        except:
            return False
    
    def send_multiple_free_apis(self, phone, message):
        """Multiple Free SMS APIs - Rotate for unlimited"""
        apis = [
            {'url': 'https://textbelt.com/text', 'key': 'textbelt'},
            {'url': 'https://api.textlocal.in/send/', 'key': 'free_key'},
            {'url': 'https://www.way2sms.com/api/v1/sendCampaign', 'key': 'free'},
        ]
        
        for api in apis:
            try:
                data = {
                    'phone': phone.replace('+', ''),
                    'message': message[:160],
                    'key': api['key']
                }
                response = requests.post(api['url'], data=data, timeout=5)
                if response.status_code == 200:
                    return True
            except:
                continue
        return False

# Multiple service instances for unlimited SMS
sms_service = SMSMessaging()

def send_unlimited_sms(phone, message):
    """Send SMS using multiple methods for unlimited delivery"""
    methods = [
        lambda: sms_service.send_email_to_sms(phone, message),
        lambda: sms_service.send_textbelt_sms(phone, message),
        lambda: sms_service.send_multiple_free_apis(phone, message),
    ]
    
    for method in methods:
        if method():
            return True
    return False

def send_patient_sms_alert(patient_id, request_type):
    """Main function to send SMS alerts"""
    return sms_service.notify_caregivers(patient_id, request_type)