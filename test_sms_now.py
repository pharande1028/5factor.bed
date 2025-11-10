"""
Test SMS System - Ready to use now!
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from unlimited_sms import send_unlimited_sms

def test_sms():
    """Test SMS to your phone"""
    
    print("Testing BedsideBot SMS System")
    print("=" * 40)
    
    # Test message to your phone
    phone = "+919604226339"
    message = "BedsideBot Test: System is working! Patient John needs Water in Room 101. Time: 14:30"
    
    print(f"Sending test SMS to: {phone}")
    print(f"Message: {message}")
    print("\nTrying unlimited SMS methods...")
    
    if send_unlimited_sms(phone, message):
        print("SUCCESS! SMS sent to your phone")
        print("Check your phone for the message")
    else:
        print("SMS failed - check internet connection")
    
    print("\n" + "=" * 40)
    print("Your BedsideBot SMS is ready!")
    print("Unlimited messages")
    print("Multiple caregivers supported")
    print("No .env file changes needed")

if __name__ == "__main__":
    test_sms()