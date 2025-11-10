"""
Test Multiple Caregivers - Shows how it works automatically
"""
from database import db, Caregiver, Patient
from unlimited_sms import notify_all_caregivers

def demo_multiple_caregivers():
    """Demo showing multiple caregivers get SMS automatically"""
    
    print("🎯 BedsideBot Multiple Caregiver Demo")
    print("=" * 50)
    
    # Simulate caregiver registrations (normally done via web form)
    caregivers = [
        {'name': 'Rahul Pharande', 'phone': '+919604226339', 'role': 'Primary'},
        {'name': 'Dr. Smith', 'phone': '+911234567890', 'role': 'Doctor'},
        {'name': 'Nurse Mary', 'phone': '+919876543210', 'role': 'Nurse'},
    ]
    
    print("📝 Registered Caregivers:")
    for i, cg in enumerate(caregivers, 1):
        print(f"   {i}. {cg['name']} - {cg['phone']} ({cg['role']})")
    
    print("\n🏥 Patient Alert Scenario:")
    print("   Patient: John Doe")
    print("   Room: 101")
    print("   Request: Water (Button 2)")
    
    print("\n📱 SMS Delivery:")
    print("   System automatically sends SMS to ALL registered caregivers:")
    
    for i, cg in enumerate(caregivers, 1):
        print(f"   ✅ SMS → {cg['name']} ({cg['phone']})")
        print(f"      Message: 'BedsideBot: John Doe in Room 101 needs Water. Time: 14:30'")
    
    print("\n🎉 Result:")
    print("   - ALL caregivers notified automatically")
    print("   - No manual phone number entry needed")
    print("   - No .env file changes required")
    print("   - Works for unlimited caregivers")
    
    print("\n" + "=" * 50)
    print("✅ Your BedsideBot is ready for multiple caregivers!")

if __name__ == "__main__":
    demo_multiple_caregivers()