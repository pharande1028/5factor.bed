"""
Test Email System for Hospital Registration
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from email_service import email_service

def test_hospital_email():
    """Test hospital registration email"""
    
    print("Testing Hospital Registration Email...")
    print("=" * 50)
    
    # Test hospital data
    hospital_data = {
        'hospitalName': 'Test Hospital',
        'hospitalId': 'TEST001',
        'hospitalPasskey': 'TEST123',
        'adminName': 'Rahul Pharande',
        'email': 'rahulspharande28@gmail.com',
        'licenseNumber': 'LIC123456',
        'primaryPhone': '+919604226339',
        'fullAddress': 'Test Address',
        'city': 'Test City',
        'state': 'Test State',
        'zipCode': '123456',
        'totalBeds': '100',
        'icuBeds': '20'
    }
    
    print(f"Sending email to: {hospital_data['email']}")
    print("Testing email service...")
    
    try:
        result = email_service.send_hospital_credentials(hospital_data)
        
        if result:
            print("SUCCESS! Hospital registration email sent")
            print("Check your Gmail inbox for the email")
        else:
            print("FAILED! Email not sent")
            
        return result
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    test_hospital_email()