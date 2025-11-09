#!/usr/bin/env python3
"""
Interactive Mailjet Setup for BedsideBot
Helps configure Mailjet email service step by step
"""

import os
import requests

def setup_mailjet():
    """Interactive Mailjet setup"""
    
    print("BedsideBot - Mailjet Email Setup")
    print("=" * 40)
    print()
    
    print("Step 1: Mailjet Account")
    print("If you don't have a Mailjet account:")
    print("1. Go to https://www.mailjet.com")
    print("2. Click 'Sign Up Free'")
    print("3. Verify your email address")
    print()
    
    print("Step 2: Get API Keys")
    print("1. Login to Mailjet")
    print("2. Go to Account Settings -> API Keys")
    print("3. Copy your API Key and Secret Key")
    print()
    
    # Get API credentials
    api_key = input("Enter your Mailjet API Key: ").strip()
    secret_key = input("Enter your Mailjet Secret Key: ").strip()
    from_email = input("Enter sender email (e.g., rahulspharande28@gmail.com): ").strip()
    from_name = input("Enter sender name (e.g., BedsideBot Healthcare): ").strip() or "BedsideBot Healthcare"
    
    if not api_key or not secret_key or not from_email:
        print("[ERROR] All fields are required!")
        return False
    
    print()
    print("Testing Mailjet configuration...")
    
    # Test email
    test_data = {
        'Messages': [{
            'From': {
                'Email': from_email,
                'Name': from_name
            },
            'To': [{
                'Email': from_email  # Send test to same email
            }],
            'Subject': 'BedsideBot - Mailjet Setup Test',
            'TextPart': 'This is a test email from BedsideBot. Mailjet is working correctly!'
        }]
    }
    
    try:
        response = requests.post(
            'https://api.mailjet.com/v3.1/send',
            auth=(api_key, secret_key),
            json=test_data
        )
        
        if response.status_code == 200:
            print("[SUCCESS] Test email sent successfully!")
            
            # Update .env file
            env_content = f"""# Email Service Selection
EMAIL_SERVICE=mailjet

# Mailjet Configuration (Production Email Service)
MAILJET_API_KEY={api_key}
MAILJET_SECRET_KEY={secret_key}
MAILJET_FROM_EMAIL={from_email}
MAILJET_FROM_NAME={from_name}

# SMTP Configuration (Backup)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USER={from_email}
EMAIL_PASSWORD=your_gmail_app_password_here

# Twilio Configuration for SMS Notifications
TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_PHONE=+1234567890
CAREGIVER_PHONE=+919604226339

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
"""
            
            with open('.env', 'w') as f:
                f.write(env_content)
            
            print("[SUCCESS] Configuration saved to .env file")
            print()
            print("[SUCCESS] Mailjet setup complete!")
            print("BedsideBot will now automatically send emails to:")
            print("- Hospital administrators")
            print("- Staff members (with 5-factor authentication)")
            print("- Any email address entered in registration forms")
            print()
            print("No manual updates needed - emails are sent automatically!")
            return True
            
        else:
            print(f"[ERROR] Test failed. Status: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Error: {str(e)}")
        return False

if __name__ == "__main__":
    setup_mailjet()