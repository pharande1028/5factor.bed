"""
Direct Email Test - Bypass .env file
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def test_direct_email():
    """Test email directly with hardcoded credentials"""
    
    print("Testing Direct Gmail SMTP...")
    print("=" * 40)
    
    gmail_user = "rahulspharande28@gmail.com"
    gmail_password = "cmol wjnx hugt rwyx"
    to_email = "rahulspharande28@gmail.com"
    
    try:
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to_email
        msg['Subject'] = "BedsideBot Test - Hospital Registration"
        
        body = """
        Hospital Registration Test Email
        
        This is a test email from BedsideBot to verify the email system is working.
        
        Hospital: Test Hospital
        Admin: Rahul Pharande
        
        If you receive this, the email system is working correctly!
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        print("Connecting to Gmail SMTP...")
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        
        print("Logging in...")
        server.login(gmail_user, gmail_password)
        
        print("Sending email...")
        server.send_message(msg)
        server.quit()
        
        print("SUCCESS! Email sent to your Gmail")
        print("Check your inbox for the test email")
        return True
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        return False

if __name__ == "__main__":
    test_direct_email()