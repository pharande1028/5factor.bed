#!/usr/bin/env python3
"""
Automated BedsideBot Setup with Mailjet
This script automates everything except Mailjet account creation
"""

import os
import subprocess
import sys

def install_dependencies():
    """Install required packages"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def create_env_file():
    """Create .env file with Mailjet configuration"""
    print("\n🔧 Creating environment configuration...")
    
    # Default configuration with placeholders
    env_content = """# BedsideBot Configuration
# Replace the Mailjet credentials with your actual values

# Email Service Type
EMAIL_SERVICE=mailjet

# Mailjet Configuration (REPLACE WITH YOUR CREDENTIALS)
MAILJET_API_KEY=your_mailjet_api_key_here
MAILJET_SECRET_KEY=your_mailjet_secret_key_here
MAILJET_FROM_EMAIL=noreply@yourdomain.com
MAILJET_FROM_NAME=BedsideBot Healthcare

# Database Configuration
DATABASE_URL=sqlite:///bedsidebot.db
SECRET_KEY=bedsidebot-production-secret-key-change-this

# Server Configuration
PORT=8080
FLASK_ENV=development
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("✅ Environment file created (.env)")
    return True

def setup_database():
    """Initialize database"""
    print("\n🗄️ Setting up database...")
    try:
        # Import and initialize database
        from database import init_database
        from app import app
        
        with app.app_context():
            init_database(app)
        
        print("✅ Database initialized successfully!")
        return True
    except Exception as e:
        print(f"❌ Database setup failed: {str(e)}")
        return False

def create_mailjet_instructions():
    """Create instructions file for Mailjet setup"""
    instructions = """
🚀 NEXT STEPS: Complete Mailjet Setup

1. CREATE MAILJET ACCOUNT:
   - Go to: https://www.mailjet.com
   - Sign up for free account
   - Verify your email

2. GET API CREDENTIALS:
   - Login to Mailjet dashboard
   - Go to: Account Settings → API Key Management
   - Copy your API Key and Secret Key

3. UPDATE .env FILE:
   - Open the .env file in this directory
   - Replace these values:
     * MAILJET_API_KEY=your_actual_api_key
     * MAILJET_SECRET_KEY=your_actual_secret_key
     * MAILJET_FROM_EMAIL=your_verified_email@domain.com

4. TEST CONFIGURATION:
   python quick_mailjet_setup.py

5. START BEDSIDEBOT:
   python app.py

6. ACCESS SYSTEM:
   http://localhost:8080

📧 Email Features:
- Hospitals receive credentials automatically
- Staff get login details via email
- Professional HTML email templates
- 6,000 free emails/month with Mailjet

🔧 Need Help?
- Check MAILJET_SETUP_GUIDE.md for detailed instructions
- Run: python setup_email.py for interactive setup
"""
    
    with open('MAILJET_NEXT_STEPS.txt', 'w') as f:
        f.write(instructions)
    
    print("✅ Instructions created (MAILJET_NEXT_STEPS.txt)")

def main():
    print("🤖 BedsideBot Automated Setup")
    print("=" * 40)
    
    # Step 1: Install dependencies
    if not install_dependencies():
        return False
    
    # Step 2: Create environment file
    if not create_env_file():
        return False
    
    # Step 3: Setup database
    if not setup_database():
        return False
    
    # Step 4: Create instructions
    create_mailjet_instructions()
    
    print("\n🎉 Automated setup complete!")
    print("\n📋 What's been done:")
    print("✅ Dependencies installed")
    print("✅ Environment file created")
    print("✅ Database initialized")
    print("✅ Instructions file created")
    
    print("\n🔄 What you need to do:")
    print("1. Get Mailjet API credentials (see MAILJET_NEXT_STEPS.txt)")
    print("2. Update .env file with your credentials")
    print("3. Run: python app.py")
    
    print("\n📖 Read MAILJET_NEXT_STEPS.txt for detailed instructions")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🚀 Ready to configure Mailjet and start BedsideBot!")
        else:
            print("\n❌ Setup failed. Check error messages above.")
    except KeyboardInterrupt:
        print("\n\n⏹️ Setup cancelled by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")