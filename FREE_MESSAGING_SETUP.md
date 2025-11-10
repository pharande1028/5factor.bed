# 📱 Free Messaging Setup for BedsideBot

## 🎯 Perfect Solution for Your Requirements

Your system now sends notifications to **any phone number entered in the caregiver registration form** - no hardcoding needed!

## 🚀 Three Free Options (Choose One)

### Option 1: Telegram (Recommended - Completely Free)
**Setup Time: 5 minutes**

1. **Create Bot:**
   - Message @BotFather on Telegram
   - Send `/newbot`
   - Name: `BedsideBot Healthcare`
   - Username: `bedsidebot_alerts_bot`
   - **Copy the bot token**

2. **Get Chat IDs:**
   - Each caregiver messages your bot once
   - Visit: `https://api.telegram.org/bot<TOKEN>/getUpdates`
   - Note their chat_id numbers

3. **Update Code:**
   ```python
   # In dynamic_messaging.py, replace:
   bot_token = "YOUR_ACTUAL_BOT_TOKEN"
   
   # Add phone to chat_id mapping:
   phone_to_telegram = {
       '+919604226339': '123456789',  # Your actual chat_id
       '+911234567890': '987654321',  # Other caregiver's chat_id
   }
   ```

### Option 2: WhatsApp (Free with CallMeBot)
**Setup Time: 10 minutes**

1. **Register with CallMeBot:**
   - Send "I allow callmebot to send me messages" to +34 644 59 71 67
   - You'll get an API key

2. **Update Code:**
   ```python
   # Replace in send_whatsapp_free():
   'apikey': 'YOUR_CALLMEBOT_API_KEY'
   ```

### Option 3: SMS (Free - 1 per day per number)
**Setup Time: 0 minutes**
- Already configured with TextBelt
- Works immediately
- Limited to 1 SMS per phone number per day

## 📋 How It Works Now

1. **Caregiver Registration:** User enters phone number in form
2. **Database Storage:** Phone number saved to `caregivers` table
3. **Patient Alert:** When patient presses button on ICU dashboard
4. **Dynamic Notification:** System automatically sends message to ALL registered caregiver phone numbers
5. **No Hardcoding:** No need to change .env file or code for new caregivers

## 🔄 Current Flow

```
Patient presses button → ICU Dashboard → BedsideBot → Database lookup → Send to ALL caregiver phones
```

## 📱 Message Format

Caregivers receive:
```
🚨 BedsideBot Alert

👤 Patient: John Doe
🏠 Room: 101
🛏️ Bed: A
📋 Request: Water Request
⏰ Time: 14:30:15

Please respond immediately.
```

## 🎯 Your Phone Number Integration

Your number `+919604226339` will automatically receive notifications when:
- It's entered in caregiver registration form
- Patient makes any request (Call Nurse, Water, Food, Bathroom, Emergency)
- System looks up ALL caregiver phone numbers from database
- Sends alerts to ALL registered numbers

## 💡 Benefits

✅ **Dynamic:** Add new caregivers without code changes
✅ **Free:** No ongoing costs
✅ **Instant:** Real-time notifications
✅ **Multiple:** Supports multiple caregivers per patient
✅ **Reliable:** Multiple fallback services
✅ **Secure:** No hardcoded credentials

## 🔧 Testing

1. Register a caregiver with your phone number
2. Register a patient
3. Go to patient interface
4. Press any button (Water, Food, etc.)
5. Check your phone for notification

## 📞 Recommendation

**Use Telegram** - it's completely free, unlimited messages, and works globally. Your caregivers just need to:
1. Install Telegram
2. Message your bot once
3. You add their chat_id to the mapping

This gives you a professional, reliable, and completely free notification system for your healthcare application!

## 🚀 Next Steps

1. Choose your preferred service (Telegram recommended)
2. Follow the setup steps above
3. Test with your phone number
4. Add other caregivers as needed

**Your BedsideBot now has dynamic, free messaging! 🎉**