#!/usr/bin/env python3
"""
Mailjet Test Script for BedsideBot
Tests Mailjet email delivery with sample data
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_mailjet():
    """Test Mailjet email service"""
    
    print("BedsideBot Mailjet Email Test")
    print("=" * 40)
    
    # Get Mailjet configuration
    api_key = os.environ.get('MAILJET_API_KEY', '')
    secret_key = os.environ.get('MAILJET_SECRET_KEY', '')
    from_email = os.environ.get('MAILJET_FROM_EMAIL', 'rahulspharande28@gmail.com')
    from_name = os.environ.get('MAILJET_FROM_NAME', 'BedsideBot System')
    
    print(f"API Key: {api_key[:10]}..." if api_key else "API Key: NOT SET")
    print(f"Secret Key: {secret_key[:10]}..." if secret_key else "Secret Key: NOT SET")
    print(f"From Email: {from_email}")
    print(f"From Name: {from_name}")
    print()
    
    if not api_key or not secret_key:
        print("❌ Mailjet not configured. Please:")
        print("1. Sign up at https://www.mailjet.com")
        print("2. Get your API keys from Account Settings")
        print("3. Update MAILJET_API_KEY and MAILJET_SECRET_KEY in .env file")
        return False
    
    # Test email data
    test_email = {
        'Messages': [{
            'From': {
                'Email': from_email,
                'Name': from_name
            },
            'To': [{
                'Email': 'rahulspharande28@gmail.com'  # Your email for testing
            }],
            'Subject': '🏥 BedsideBot - Mailjet Test Email',
            'HTMLPart': '''
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                    .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                    .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 8px; }
                    .content { padding: 30px; background: #f9f9f9; border-radius: 8px; margin: 20px 0; }
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1 style="margin: 0; font-style: italic;">BedsideBot</h1>
                        <p style="margin: 10px 0 0 0;">Healthcare Management System</p>
                    </div>
                    <div class="content">
                        <h2>✅ Mailjet Email Service Working!</h2>
                        <p>This is a test email from BedsideBot using Mailjet.</p>
                        <p><strong>Email service is configured correctly and ready for production use.</strong></p>
                        <ul>
                            <li>Hospital registration emails ✅</li>
                            <li>Staff credential emails ✅</li>
                            <li>Patient registration emails ✅</li>
                            <li>Caregiver notification emails ✅</li>
                        </ul>
                    </div>
                </div>
            </body>
            </html>
            '''
        }]
    }
    
    try:
        print("Sending test email via Mailjet...")
        response = requests.post(
            'https://api.mailjet.com/v3.1/send',
            auth=(api_key, secret_key),
            json=test_email
        )
        
        if response.status_code == 200:
            print("✅ Test email sent successfully!")
            print(f"📧 Email sent to: rahulspharande28@gmail.com")
            print()
            print("🎉 Mailjet is configured correctly!")
            print("Now emails will be sent automatically to:")
            print("- Hospital admin email (from hospital registration)")
            print("- Each staff member's email (from staff registration)")
            print("- Hospital admin email (for patient & caregiver registrations)")
            return True
        else:
            print(f"❌ Failed to send email. Status: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    test_mailjet()