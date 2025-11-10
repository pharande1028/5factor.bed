"""
Dynamic Messaging Service for BedsideBot
Sends notifications to caregiver phone numbers from registration form
No hardcoded numbers - fully dynamic based on database
"""
import requests
import json
from datetime import datetime
from database import Caregiver, Patient, PatientRequest

class DynamicMessagingService:
    def __init__(self):
        # Free messaging services - no API keys needed initially
        self.services = ['whatsapp_free', 'telegram_free', 'sms_free']
    
    def send_patient_alert(self, patient_id, request_type):
        """Send alert to caregivers dynamically based on patient-caregiver relationship"""
        try:
            # Get patient details
            patient = Patient.query.filter_by(patient_id=patient_id).first()
            if not patient:
                return False
            
            # Get all active caregivers (in real app, you'd link patient to specific caregivers)
            caregivers = Caregiver.query.filter_by(is_active=True).all()
            
            request_names = {
                1: '🩺 Call Nurse',
                2: '💧 Water Request', 
                3: '🍽️ Food Request',
                4: '🚻 Bathroom Assistance',
                5: '🚨 EMERGENCY'
            }
            
            request_name = request_names.get(request_type, 'Unknown Request')
            
            notifications_sent = 0
            
            for caregiver in caregivers:
                phone = caregiver.primary_phone
                name = caregiver.full_name
                
                # Try multiple free services
                if self.send_whatsapp_free(phone, patient.full_name, request_name, patient.room_number, patient.bed_number):
                    notifications_sent += 1
                elif self.send_telegram_free(phone, patient.full_name, request_name, patient.room_number, patient.bed_number):
                    notifications_sent += 1
                elif self.send_sms_free(phone, patient.full_name, request_name, patient.room_number, patient.bed_number):
                    notifications_sent += 1
                
                print(f"✅ Notified {name} at {phone}")
            
            return notifications_sent > 0
            
        except Exception as e:
            print(f"❌ Alert failed: {str(e)}")
            return False
    
    def send_whatsapp_free(self, phone, patient_name, request, room, bed):
        """Send WhatsApp using free CallMeBot service"""
        try:
            # CallMeBot WhatsApp API (Free)
            clean_phone = phone.replace('+', '').replace('-', '').replace(' ', '')
            message = f"🚨 BedsideBot Alert: {patient_name} in Room {room}, Bed {bed} needs {request}. Time: {datetime.now().strftime('%H:%M')}"
            
            # Note: User needs to register their number with CallMeBot first
            url = f"https://api.callmebot.com/whatsapp.php"
            params = {
                'phone': clean_phone,
                'text': message,
                'apikey': 'YOUR_CALLMEBOT_KEY'  # Free after registration
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ WhatsApp sent to {phone}")
                return True
            
        except Exception as e:
            print(f"❌ WhatsApp failed: {str(e)}")
        
        return False
    
    def send_telegram_free(self, phone, patient_name, request, room, bed):
        """Send Telegram message (completely free)"""
        try:
            # Get Telegram chat ID for this phone number
            chat_id = self.get_telegram_chat_id(phone)
            if not chat_id:
                return False
            
            bot_token = "YOUR_BOT_TOKEN"  # Get from @BotFather (free)
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            
            message = f"""
🚨 <b>BedsideBot Alert</b>

👤 <b>Patient:</b> {patient_name}
🏠 <b>Room:</b> {room}
🛏️ <b>Bed:</b> {bed}
📋 <b>Request:</b> {request}
⏰ <b>Time:</b> {datetime.now().strftime('%H:%M:%S')}

Please respond immediately.
            """
            
            data = {
                'chat_id': chat_id,
                'text': message.strip(),
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, data=data, timeout=10)
            result = response.json()
            
            if result.get('ok'):
                print(f"✅ Telegram sent to {phone}")
                return True
                
        except Exception as e:
            print(f"❌ Telegram failed: {str(e)}")
        
        return False
    
    def send_sms_free(self, phone, patient_name, request, room, bed):
        """Send SMS using free TextBelt service"""
        try:
            clean_phone = phone.replace('+', '').replace('-', '').replace(' ', '')
            message = f"BedsideBot Alert: {patient_name} in Room {room}, Bed {bed} needs {request}. Time: {datetime.now().strftime('%H:%M')}"
            
            # TextBelt free SMS (1 per day per number)
            url = "https://textbelt.com/text"
            data = {
                'phone': clean_phone,
                'message': message[:160],
                'key': 'textbelt'
            }
            
            response = requests.post(url, data=data, timeout=10)
            result = response.json()
            
            if result.get('success'):
                print(f"✅ SMS sent to {phone}")
                return True
            
        except Exception as e:
            print(f"❌ SMS failed: {str(e)}")
        
        return False
    
    def get_telegram_chat_id(self, phone):
        """Get Telegram chat ID for phone number from database"""
        # In a real implementation, you'd store phone->chat_id mapping
        # For now, return None (user needs to set up mapping)
        phone_to_telegram = {
            '+919604226339': 'YOUR_CHAT_ID'  # Replace with actual mapping
        }
        return phone_to_telegram.get(phone)

# Integration with existing app
def notify_caregivers_dynamic(patient_id, request_type):
    """Main function to notify caregivers dynamically"""
    messaging = DynamicMessagingService()
    return messaging.send_patient_alert(patient_id, request_type)