#!/usr/bin/env python3
"""
Quick Mailjet Setup Script for BedsideBot
Run this for fast Mailjet configuration
"""

import os
import sys

def quick_setup():
    print("🚀 BedsideBot - Quick Mailjet Setup")
    print("=" * 40)
    
    print("\n📋 What you need:")
    print("1. Mailjet account (free at mailjet.com)")
    print("2. API Key and Secret Key from Mailjet dashboard")
    print("3. Verified sender email/domain")
    
    proceed = input("\nDo you have these ready? (y/n): ").lower()
    if proceed != 'y':
        print("\n📖 Please follow the complete setup guide in MAILJET_SETUP_GUIDE.md")
        return
    
    print("\n🔑 Enter your Mailjet credentials:")
    api_key = input("API Key: ").strip()
    secret_key = input("Secret Key: ").strip()
    from_email = input("From Email (e.g., noreply@yourdomain.com): ").strip()
    from_name = input("From Name [BedsideBot Healthcare]: ").strip() or "BedsideBot Healthcare"
    
    # Create .env file
    env_content = f"""# BedsideBot Mailjet Configuration
EMAIL_SERVICE=mailjet
MAILJET_API_KEY={api_key}
MAILJET_SECRET_KEY={secret_key}
MAILJET_FROM_EMAIL={from_email}
MAILJET_FROM_NAME={from_name}

# Database Configuration
DATABASE_URL=sqlite:///bedsidebot.db
SECRET_KEY=bedsidebot-secret-key-change-in-production

# Server Configuration
PORT=8080
FLASK_ENV=development
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("\n✅ Configuration saved to .env file")
    
    # Test configuration
    test = input("\nTest email configuration now? (y/n): ").lower()
    if test == 'y':
        test_email = input("Enter test email address: ").strip()
        
        try:
            # Import and test
            from email_service import email_service
            
            test_data = {
                'hospitalName': 'Test Hospital',
                'hospitalId': 'TEST001',
                'hospitalPasskey': 'TEST001123',
                'licenseNumber': 'LIC123456',
                'adminName': 'Test Admin',
                'email': test_email
            }
            
            print("Sending test email...")
            success = email_service.send_hospital_credentials(test_data)
            
            if success:
                print("✅ Test email sent successfully!")
                print("Check your inbox for the test email.")
            else:
                print("❌ Test failed. Check your credentials and try again.")
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            print("Make sure you have installed requirements: pip install -r requirements.txt")
    
    print("\n🎉 Mailjet setup complete!")
    print("Start BedsideBot with: python app.py")
    print("Then test hospital registration at: http://localhost:8080/hospital")

def install_requirements():
    """Install required packages"""
    print("📦 Installing required packages...")
    os.system("pip install -r requirements.txt")
    print("✅ Packages installed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "install":
        install_requirements()
    else:
        quick_setup()