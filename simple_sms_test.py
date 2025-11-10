"""
Simple SMS Test - Direct TextBelt API
"""
import requests

def test_textbelt_sms():
    """Test SMS using TextBelt directly"""
    
    print("Testing SMS with TextBelt...")
    print("=" * 40)
    
    phone = "+919604226339"
    message = "BedsideBot Test: SMS working! Patient needs help in Room 101."
    
    try:
        url = "https://textbelt.com/text"
        data = {
            'phone': phone,
            'message': message,
            'key': 'textbelt'
        }
        
        print(f"Sending to: {phone}")
        print(f"Message: {message}")
        print("\nSending SMS...")
        
        response = requests.post(url, data=data, timeout=15)
        result = response.json()
        
        print(f"Response: {result}")
        
        if result.get('success'):
            print("SUCCESS! SMS sent to your phone")
            print("Check your phone for the message")
            return True
        else:
            print(f"Failed: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

if __name__ == "__main__":
    test_textbelt_sms()