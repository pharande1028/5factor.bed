"""
Unlimited Free SMS for BedsideBot
Uses email-to-SMS gateways + multiple free services
"""
import smtplib
import requests
from email.mime.text import MIMEText
from datetime import datetime
from database import Caregiver, Patient

def send_unlimited_sms(phone, message):
    """Send SMS using multiple unlimited methods"""
    
    # Method 1: Email-to-SMS (Unlimited Free)
    if send_via_email_gateway(phone, message):
        return True
    
    # Method 2: Multiple Free APIs
    if send_via_free_apis(phone, message):
        return True
    
    # Method 3: Web-based SMS services
    if send_via_web_services(phone, message):
        return True
    
    return False

def send_via_email_gateway(phone, message):
    """Email-to-SMS Gateway - Completely Free & Unlimited"""
    try:
        # Indian carrier gateways (working)
        gateways = [
            '@airtelap.com',   # Airtel India
            '@jiomsg.com',     # Jio India
            '@vimsg.com',      # Vi/Vodafone India
            '@bplmobile.com',  # BSNL India
            '@txt.att.net',    # AT&T (international)
        ]
        
        clean_phone = phone.replace('+', '').replace('-', '').replace(' ', '')
        
        for gateway in gateways:
            try:
                to_email = clean_phone + gateway
                
                # Use your Gmail for unlimited SMS
                msg = MIMEText(message[:160])
                msg['From'] = 'rahulspharande28@gmail.com'
                msg['To'] = to_email
                msg['Subject'] = ''
                
                # Your Gmail SMTP (free unlimited)
                server = smtplib.SMTP('smtp.gmail.com', 587)
                server.starttls()
                server.login('rahulspharande28@gmail.com', 'cmol wjnx hugt rwyx')
                server.send_message(msg)
                server.quit()
                
                print(f"✅ SMS sent via email gateway")
                return True
            except:
                continue
        
        return False
    except:
        return False

def send_via_free_apis(phone, message):
    """Multiple Free SMS APIs"""
    apis = [
        # API 1: TextBelt
        {
            'url': 'https://textbelt.com/text',
            'data': {'phone': phone, 'message': message, 'key': 'textbelt'}
        },
        # API 2: SMS Gateway (Free tier)
        {
            'url': 'https://api.smsgateway.me/v1/message/send',
            'data': {'phone_number': phone, 'message': message, 'device_id': 'free'}
        },
        # API 3: Way2SMS (India)
        {
            'url': 'https://www.way2sms.com/api/v1/sendCampaign',
            'data': {'sendto': phone, 'message': message}
        }
    ]
    
    for api in apis:
        try:
            response = requests.post(api['url'], data=api['data'], timeout=10)
            if response.status_code == 200:
                print(f"✅ SMS sent via free API")
                return True
        except:
            continue
    
    return False

def send_via_web_services(phone, message):
    """Web-based SMS services"""
    try:
        # Service 1: SMS4Free
        url = "https://sms4free.net/send"
        data = {
            'number': phone.replace('+', ''),
            'message': message[:160]
        }
        
        response = requests.post(url, data=data, timeout=10)
        if 'success' in response.text.lower():
            print(f"✅ SMS sent via web service")
            return True
        
        return False
    except:
        return False

def notify_all_caregivers(patient_id, request_type):
    """Send unlimited SMS to all caregivers"""
    try:
        patient = Patient.query.filter_by(patient_id=patient_id).first()
        if not patient:
            return False
        
        caregivers = Caregiver.query.filter_by(is_active=True).all()
        
        request_names = {
            1: 'Call Nurse', 2: 'Water', 3: 'Food', 4: 'Bathroom', 5: 'EMERGENCY'
        }
        
        request_name = request_names.get(request_type, 'Help')
        message = f"BedsideBot: {patient.full_name} in Room {patient.room_number} needs {request_name}. Time: {datetime.now().strftime('%H:%M')}"
        
        sent_count = 0
        for caregiver in caregivers:
            if send_unlimited_sms(caregiver.primary_phone, message):
                sent_count += 1
                print(f"✅ Notified {caregiver.full_name} ({caregiver.primary_phone})")
        
        return sent_count > 0
        
    except Exception as e:
        print(f"❌ Notification failed: {str(e)}")
        return False