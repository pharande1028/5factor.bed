"""
Telegram Bot Service for BedsideBot - Free Messaging
"""
import requests
import json
from datetime import datetime

class TelegramService:
    def __init__(self, bot_token=None):
        # Get your free bot token from @BotFather on Telegram
        self.bot_token = bot_token or "YOUR_BOT_TOKEN_HERE"
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
    
    def send_message(self, chat_id, message):
        """Send message to Telegram user/group"""
        try:
            url = f"{self.base_url}/sendMessage"
            data = {
                'chat_id': chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, data=data, timeout=10)
            result = response.json()
            
            if result.get('ok'):
                print(f"✅ Telegram message sent to {chat_id}")
                return True
            else:
                print(f"❌ Telegram error: {result.get('description')}")
                return False
                
        except Exception as e:
            print(f"❌ Telegram failed: {str(e)}")
            return False
    
    def send_patient_alert(self, chat_id, patient_name, request_type, room, bed):
        """Send patient alert via Telegram"""
        request_types = {
            1: '🩺 Call Nurse',
            2: '💧 Water Request', 
            3: '🍽️ Food Request',
            4: '🚻 Bathroom Assistance',
            5: '🚨 EMERGENCY'
        }
        
        request_name = request_types.get(request_type, 'Unknown Request')
        urgency = "🚨 URGENT" if request_type == 5 else "📋 Alert"
        
        message = f"""
<b>{urgency} - BedsideBot</b>

👤 <b>Patient:</b> {patient_name}
🏠 <b>Room:</b> {room}
🛏️ <b>Bed:</b> {bed}
📋 <b>Request:</b> {request_name}
⏰ <b>Time:</b> {datetime.now().strftime('%H:%M:%S')}

Please respond immediately.
        """
        
        return self.send_message(chat_id, message.strip())

# Integration with existing notification system
def notify_caregivers_telegram(caregivers, patient_name, request_type, patient_room, patient_bed):
    """Send Telegram notifications to caregivers"""
    telegram = TelegramService()
    notifications_sent = 0
    
    for caregiver in caregivers:
        # Use phone number as chat_id (you'll need to map phone to Telegram chat_id)
        phone = caregiver.get('primaryPhone', '')
        telegram_id = get_telegram_chat_id(phone)  # You'll implement this mapping
        
        if telegram_id:
            if telegram.send_patient_alert(telegram_id, patient_name, request_type, patient_room, patient_bed):
                notifications_sent += 1
    
    return notifications_sent > 0

def get_telegram_chat_id(phone_number):
    """Map phone number to Telegram chat ID"""
    # You'll need to create a mapping system
    # For now, return a test chat ID
    phone_to_telegram = {
        '+919604226339': 'YOUR_TELEGRAM_CHAT_ID'  # Replace with actual chat ID
    }
    return phone_to_telegram.get(phone_number)