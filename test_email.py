#!/usr/bin/env python3
"""
Email Test Script for BedsideBot
Tests if email service is working with real email addresses
"""

from email_service import email_service
import os
from dotenv import load_dotenv

load_dotenv()

def test_email_service():
    """Test email service with sample data"""
    
    print("BedsideBot Email Service Test")
    print("=" * 40)
    
    # Check email configuration
    print(f"Email Service Type: {email_service.service_type}")
    print(f"SMTP Server: {email_service.smtp_server}")
    print(f"SMTP Port: {email_service.smtp_port}")
    print(f"Email User: {email_service.email_user}")
    print(f"Email Password Set: {'Yes' if email_service.email_password != 'your-app-password' else 'No - NEEDS CONFIGURATION'}")
    print()
    
    # Test hospital registration email
    test_hospital_data = {
        'hospitalName': 'Test Hospital',
        'hospitalId': 'TEST001',
        'hospitalPasskey': 'TEST001123',
        'adminName': 'Test Administrator',
        'email': 'rahulspharande28@gmail.com',  # Your email for testing
        'licenseNumber': 'LIC123456',
        'primaryPhone': '+919604226339',
        'fullAddress': '123 Test Street',
        'city': 'Test City',
        'state': 'Test State',
        'zipCode': '12345',
        'totalBeds': '100',
        'icuBeds': '20'
    }
    
    print("Testing Hospital Registration Email...")
    if email_service.email_password == 'your-gmail-app-password' or email_service.email_password == 'your-app-password':
        print("❌ Email not configured. Please update EMAIL_PASSWORD in .env file")
        print("To configure Gmail:")
        print("1. Go to Google Account settings")
        print("2. Enable 2-Factor Authentication")
        print("3. Generate App Password for 'Mail'")
        print("4. Update EMAIL_PASSWORD in .env file with the app password")
        return False
    
    try:
        result = email_service.send_hospital_credentials(test_hospital_data)
        if result:
            print("✅ Hospital registration email sent successfully!")
            print(f"📧 Email sent to: {test_hospital_data['email']}")
        else:
            print("❌ Failed to send hospital registration email")
            return False
    except Exception as e:
        print(f"❌ Error sending email: {str(e)}")
        return False
    
    print()
    print("Email service is working! Real emails will be sent to:")
    print("- Hospital admin email (from hospital registration form)")
    print("- Staff member email (from staff registration form)")
    print("- Hospital admin email (for patient & caregiver registrations)")
    
    return True

if __name__ == "__main__":
    test_email_service()