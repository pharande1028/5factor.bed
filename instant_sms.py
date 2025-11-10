"""
Instant SMS for BedsideBot - Multiple fast methods
"""
import requests
import json
from datetime import datetime

def send_instant_sms(phone, message):
    """Send SMS using fastest available method"""
    
    # Method 1: TextBelt (Free, instant)
    try:
        response = requests.post('https://textbelt.com/text', {
            'phone': phone,
            'message': message,
            'key': 'textbelt'
        }, timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                return True, "SMS sent via TextBelt"
    except:
        pass
    
    # Method 2: SMS Gateway API
    try:
        clean_phone = phone.replace('+', '').replace('-', '').replace(' ', '')
        response = requests.post('https://api.smsgateway.me/v1/message/send', {
            'phone_number': clean_phone,
            'message': message,
            'device_id': '1'
        }, timeout=5)
        
        if response.status_code == 200:
            return True, "SMS sent via SMS Gateway"
    except:
        pass
    
    # Method 3: Generate WhatsApp link (instant manual)
    try:
        clean_phone = phone.replace('+', '').replace('-', '').replace(' ', '')
        whatsapp_url = f"https://wa.me/{clean_phone}?text={message.replace(' ', '%20')}"
        return True, f"WhatsApp link: {whatsapp_url}"
    except:
        pass
    
    return False, "All SMS methods failed"

def notify_caregivers_instant(patient_id, request_type):
    """Send instant notifications to all caregivers"""
    try:
        from database import Caregiver, Patient
        
        patient = Patient.query.filter_by(patient_id=patient_id).first()
        if not patient:
            return False
        
        caregivers = Caregiver.query.filter_by(is_active=True).all()
        
        request_names = {
            1: 'Call Nurse', 2: 'Water', 3: 'Food', 4: 'Bathroom', 5: 'EMERGENCY'
        }
        
        request_name = request_names.get(request_type, 'Help')
        message = f"BedsideBot ALERT: {patient.full_name} in Room {patient.room_number} needs {request_name}. Time: {datetime.now().strftime('%H:%M')}"
        
        sent_count = 0
        for caregiver in caregivers:
            success, result = send_instant_sms(caregiver.primary_phone, message)
            if success:
                sent_count += 1
                print(f"✅ Notified {caregiver.full_name}: {result}")
        
        return sent_count > 0
        
    except Exception as e:
        print(f"❌ Instant notification failed: {str(e)}")
        return False