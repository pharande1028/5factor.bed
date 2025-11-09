"""
Email Setup Guide for BedsideBot
Run this script to configure email settings
"""

import os
from datetime import datetime

def setup_email_config():
    print("🔧 BedsideBot Email Configuration Setup")
    print("=" * 50)
    
    # Check if .env file exists
    env_file = '.env'
    if os.path.exists(env_file):
        print("✅ .env file already exists")
        choice = input("Do you want to update it? (y/n): ").lower()
        if choice != 'y':
            return
    
    print("\n📧 Choose Email Service:")
    print("1. SMTP (Gmail, Outlook, etc.)")
    print("2. Mailjet (Professional email service)")
    
    service_choice = input("Select service (1 or 2): ").strip()
    
    if service_choice == "2":
        return setup_mailjet_config(env_file)
    else:
        return setup_smtp_config(env_file)

def setup_smtp_config(env_file):
    print("\n📧 SMTP Email Service Configuration")
    print("For Gmail, you need to:")
    print("1. Enable 2-Factor Authentication")
    print("2. Generate an App Password")
    print("3. Use the App Password (not your regular password)")
    print()
    
    # Get email configuration
    email_user = input("Enter your email address: ").strip()
    email_password = input("Enter your email app password: ").strip()
    
    # SMTP settings
    print("\n🌐 SMTP Settings (press Enter for Gmail defaults)")
    smtp_server = input("SMTP Server [smtp.gmail.com]: ").strip() or "smtp.gmail.com"
    smtp_port = input("SMTP Port [587]: ").strip() or "587"
    
    # Create .env content for SMTP
    env_content = f"""# BedsideBot Email Configuration
# Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

# Email Service Type
EMAIL_SERVICE=smtp

# SMTP Email Settings
EMAIL_USER={email_user}
EMAIL_PASSWORD={email_password}
SMTP_SERVER={smtp_server}
SMTP_PORT={smtp_port}

# Database Configuration
DATABASE_URL=sqlite:///bedsidebot.db
SECRET_KEY=bedsidebot-secret-key-change-in-production

# Server Configuration
PORT=8080
FLASK_ENV=development
"""
    
    # Write to .env file
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    print(f"\n✅ SMTP Email configuration saved to {env_file}")

def setup_mailjet_config(env_file):
    print("\n📧 Mailjet Email Service Configuration")
    print("To use Mailjet:")
    print("1. Sign up at https://www.mailjet.com")
    print("2. Get your API Key and Secret Key from account settings")
    print("3. Verify your sender email domain")
    print()
    
    # Get Mailjet configuration
    api_key = input("Enter your Mailjet API Key: ").strip()
    secret_key = input("Enter your Mailjet Secret Key: ").strip()
    from_email = input("Enter your verified sender email: ").strip()
    from_name = input("Enter sender name [BedsideBot Healthcare]: ").strip() or "BedsideBot Healthcare"
    
    # Create .env content for Mailjet
    env_content = f"""# BedsideBot Email Configuration
# Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

# Email Service Type
EMAIL_SERVICE=mailjet

# Mailjet Email Settings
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
    
    # Write to .env file
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    print(f"\n✅ Email configuration saved to {env_file}")
    print("\n🚀 Email service is now configured!")
    print("When users register:")
    print("- Hospitals will receive credentials via email")
    print("- Staff will receive their login details via email")
    print("\n⚠️  Make sure to restart the BedsideBot server to apply changes")

def test_email_config():
    """Test email configuration"""
    try:
        from email_service import email_service
        
        print("\n🧪 Testing Email Configuration...")
        
        # Test email data
        test_data = {
            'hospitalName': 'Test Hospital',
            'hospitalId': 'TEST001',
            'hospitalPasskey': 'TEST001123',
            'licenseNumber': 'LIC123456',
            'adminName': 'Test Admin',
            'email': input("Enter test email address: ").strip()
        }
        
        print("Sending test email...")
        success = email_service.send_hospital_credentials(test_data)
        
        if success:
            print("✅ Test email sent successfully!")
            print("Check your inbox for the test email.")
        else:
            print("❌ Test email failed. Check your configuration.")
            print("Make sure your credentials are correct and try again.")
            
    except Exception as e:
        print(f"❌ Error testing email: {str(e)}")
        print("Make sure you have configured email settings first.")

def show_current_config():
    """Show current email configuration"""
    env_file = '.env'
    if not os.path.exists(env_file):
        print("❌ No .env file found. Please configure email settings first.")
        return
    
    print("\n📄 Current Email Configuration:")
    print("=" * 35)
    
    try:
        with open(env_file, 'r') as f:
            lines = f.readlines()
        
        for line in lines:
            if line.startswith('EMAIL_SERVICE='):
                service = line.split('=')[1].strip()
                print(f"Service Type: {service.upper()}")
            elif line.startswith('EMAIL_USER=') or line.startswith('MAILJET_FROM_EMAIL='):
                email = line.split('=')[1].strip()
                print(f"From Email: {email}")
            elif line.startswith('SMTP_SERVER='):
                server = line.split('=')[1].strip()
                print(f"SMTP Server: {server}")
        
        print("\n✅ Configuration file exists and is readable.")
        
    except Exception as e:
        print(f"❌ Error reading configuration: {str(e)}")

if __name__ == "__main__":
    print("📧 BedsideBot Email Setup")
    print("=" * 30)
    print("1. Configure Email Settings")
    print("2. Test Email Configuration")
    print("3. Show Current Configuration")
    
    choice = input("\nSelect option (1, 2, or 3): ").strip()
    
    if choice == "1":
        setup_email_config()
    elif choice == "2":
        test_email_config()
    elif choice == "3":
        show_current_config()
    else:
        print("Invalid choice. Please run again and select 1, 2, or 3.")