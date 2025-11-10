"""
Email-to-SMS Test for Indian Numbers
"""
import smtplib
from email.mime.text import MIMEText

def test_email_to_sms():
    """Test email-to-SMS for Indian carriers"""
    
    print("Testing Email-to-SMS for Indian numbers...")
    print("=" * 50)
    
    phone = "919604226339"  # Without +
    message = "BedsideBot Test: Email-to-SMS working! Patient needs help."
    
    # Indian carrier gateways
    gateways = [
        f"{phone}@airtelap.com",      # Airtel
        f"{phone}@jiomsg.com",        # Jio  
        f"{phone}@vimsg.com",         # Vi/Vodafone
        f"{phone}@bplmobile.com",     # BSNL
    ]
    
    gmail_user = "rahulspharande28@gmail.com"
    gmail_password = "cmol wjnx hugt rwyx"
    
    success_count = 0
    
    for gateway in gateways:
        try:
            print(f"Trying gateway: {gateway}")
            
            msg = MIMEText(message)
            msg['From'] = gmail_user
            msg['To'] = gateway
            msg['Subject'] = ""
            
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(gmail_user, gmail_password)
            server.send_message(msg)
            server.quit()
            
            print(f"SUCCESS: Email sent to {gateway}")
            success_count += 1
            
        except Exception as e:
            print(f"Failed {gateway}: {str(e)}")
    
    print(f"\n" + "=" * 50)
    print(f"Sent to {success_count} gateways")
    print("Check your phone for SMS messages")
    print("Note: It may take 1-5 minutes to receive")
    
    return success_count > 0

if __name__ == "__main__":
    test_email_to_sms()