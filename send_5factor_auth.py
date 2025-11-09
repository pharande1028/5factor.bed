#!/usr/bin/env python3
"""
Send 5-Factor Authentication Emails
Sends complete ICU Dashboard credentials to all registered staff
"""

from app import app
from database import Hospital, Staff, Patient
from email_service import email_service

def send_complete_auth_emails():
    """Send complete 5-factor authentication to all staff"""
    
    print("BedsideBot - Sending 5-Factor Authentication Emails")
    print("=" * 50)
    
    with app.app_context():
        try:
            # Get hospital data
            hospitals = Hospital.query.all()
            if not hospitals:
                print("No hospitals found in database")
                return False
            
            hospital = hospitals[0]  # Use first hospital
            hospital_data = {
                'hospitalName': hospital.hospital_name,
                'hospitalId': hospital.hospital_id,
                'hospitalPasskey': hospital.hospital_passkey,
                'licenseNumber': hospital.license_number,
                'email': hospital.email
            }
            
            print(f"Hospital: {hospital.hospital_name}")
            print(f"Hospital ID: {hospital.hospital_id}")
            print(f"Hospital Passkey: {hospital.hospital_passkey}")
            print()
            
            # Get staff data
            staff_list = Staff.query.all()
            if not staff_list:
                print("No staff members found in database")
                return False
            
            print(f"Found {len(staff_list)} staff members:")
            for staff in staff_list:
                print(f"  - {staff.full_name} ({staff.staff_id}) - {staff.email}")
            print()
            
            # Get room numbers from patients
            patients = Patient.query.all()
            room_numbers = list(set([p.room_number for p in patients if p.room_number]))
            
            print(f"Available room numbers: {room_numbers}")
            print()
            
            # Send emails to all staff
            emails_sent = 0
            for staff in staff_list:
                staff_data = {
                    'fullName': staff.full_name,
                    'employeeId': staff.staff_id,
                    'email': staff.email,
                    'role': staff.role,
                    'department': staff.department
                }
                
                print(f"Sending 5-factor authentication to {staff.full_name} at {staff.email}...")
                
                result = email_service.send_complete_authentication(
                    staff_data,
                    hospital.hospital_name,
                    hospital.hospital_id,
                    hospital_data,
                    room_numbers
                )
                
                if result:
                    print(f"  ✓ Email sent successfully!")
                    emails_sent += 1
                else:
                    print(f"  ✗ Failed to send email")
            
            print()
            print(f"Summary: {emails_sent}/{len(staff_list)} emails sent successfully")
            
            if emails_sent > 0:
                print()
                print("5-Factor Authentication Details Sent:")
                print(f"1. Hospital ID: {hospital.hospital_id}")
                print(f"2. Hospital Passkey: {hospital.hospital_passkey}")
                print(f"3. License Number: {hospital.license_number}")
                print(f"4. Staff ID: (Individual for each staff member)")
                print(f"5. Room Numbers: {', '.join(room_numbers)}")
                print()
                print("Each staff member can now access ICU Dashboard with these credentials!")
            
            return emails_sent > 0
            
        except Exception as e:
            print(f"Error: {str(e)}")
            return False

if __name__ == "__main__":
    send_complete_auth_emails()