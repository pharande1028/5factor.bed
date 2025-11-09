# 🏥 BedsideBot - Advanced Healthcare Management System

BedsideBot is a comprehensive healthcare management platform designed to enhance patient care through real-time monitoring, intelligent communication, and secure data management. The system provides seamless integration between hospitals, medical staff, patients, and caregivers.

## 🚀 Features

### 🏥 Hospital Management
- **Multi-Hospital Support**: Register and manage multiple healthcare facilities
- **Secure Authentication**: 5-factor authentication system for ICU access
- **Hospital Dashboard**: Comprehensive overview of hospital operations
- **License Verification**: Automated hospital license validation

### 👩‍⚕️ Staff Management
- **Staff Registration**: Complete staff onboarding with role-based access
- **ICU Dashboard**: Real-time patient monitoring interface
- **Room-Based Access**: Secure, room-specific patient data access
- **Email Notifications**: Automated credential delivery system

### 🏥 Patient Care
- **Patient Registration**: Comprehensive patient data management
- **Real-Time Monitoring**: Live patient status tracking
- **Communication Interface**: Multi-modal patient communication (voice, gestures, buttons)
- **Medical Records**: Secure patient history and condition tracking

### 👨‍👩‍👧‍👦 Caregiver Integration
- **Family Notifications**: Instant alerts to patient families
- **Communication Preferences**: Customizable contact methods
- **Emergency Alerts**: Critical situation notifications

### 📊 Analytics & Reporting
- **Patient Analytics**: Comprehensive care statistics
- **Request Patterns**: Patient need analysis
- **Performance Metrics**: Hospital efficiency tracking
- **Printable Reports**: Detailed patient and hospital reports

## 🛠️ Technology Stack

- **Backend**: Python Flask
- **Database**: SQLAlchemy with SQLite/PostgreSQL
- **Frontend**: HTML5, CSS3, JavaScript
- **Email Service**: SMTP/Mailjet integration
- **Security**: Session-based authentication with cookies
- **API**: RESTful API design

## 📋 Prerequisites

- Python 3.8+
- pip (Python package manager)
- Git

## 🔧 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/pharande1028/deploy2.bedsidebot.git
   cd deploy2.bedsidebot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file in the root directory:
   ```env
   SECRET_KEY=your-secret-key-here
   DATABASE_URL=sqlite:///bedsidebot.db
   EMAIL_SERVICE=smtp
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   EMAIL_USER=your-email@gmail.com
   EMAIL_PASSWORD=your-app-password
   ```

4. **Initialize the database**
   ```bash
   python -c "from app import app; from database import init_database; init_database(app)"
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   Open your browser and navigate to `http://localhost:8080`

## 🏗️ Project Structure

```
BedsideBot/
├── app.py                 # Main Flask application
├── database.py           # Database models and configuration
├── email_service.py      # Email notification service
├── analytics_routes.py   # Analytics and reporting routes
├── instant_notifications.py # Real-time notification system
├── templates/            # HTML templates
│   ├── landing.html
│   ├── hospital.html
│   ├── staff.html
│   ├── patient.html
│   ├── icu_dashboard.html
│   └── ...
├── static/              # CSS, JS, and image files
├── requirements.txt     # Python dependencies
├── .env                # Environment variables
└── README.md           # This file
```

## 🚀 Quick Start Guide

### 1. Hospital Registration
1. Navigate to `/hospital`
2. Fill in hospital details including license number
3. Receive hospital passkey via email
4. Use credentials for staff registration

### 2. Staff Registration
1. Go to `/staff`
2. Register medical staff with employee details
3. Staff receives basic registration confirmation
4. Complete authentication sent after patient registration

### 3. Patient Registration
1. Access `/patient`
2. Register patients with room and bed assignments
3. Staff automatically receives 5-factor authentication
4. Patients appear in ICU dashboard

### 4. ICU Dashboard Access
1. Navigate to `/icu_access`
2. Enter all 5 authentication factors:
   - Hospital ID
   - Hospital Passkey
   - License Number
   - Staff ID
   - Room Number
3. Access room-specific patient monitoring

## 🔐 Security Features

- **5-Factor Authentication**: Multi-layer security for ICU access
- **Room-Based Access Control**: Staff can only access authorized rooms
- **Session Management**: Secure session handling with automatic expiration
- **Data Encryption**: Secure data transmission and storage
- **Input Validation**: Comprehensive data validation and sanitization

## 📧 Email Integration

BedsideBot supports multiple email services:

### SMTP Configuration
```env
EMAIL_SERVICE=smtp
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
```

### Mailjet Configuration
```env
EMAIL_SERVICE=mailjet
MAILJET_API_KEY=your-api-key
MAILJET_SECRET_KEY=your-secret-key
MAILJET_FROM_EMAIL=noreply@bedsidebot.com
MAILJET_FROM_NAME=BedsideBot Healthcare
```

## 🔄 API Endpoints

### Hospital Management
- `POST /api/register/hospital` - Register new hospital
- `POST /api/hospital/login` - Hospital login

### Staff Management
- `POST /api/register/staff` - Register medical staff
- `POST /api/icu/authenticate` - ICU dashboard login
- `GET /api/icu/session` - Check active session

### Patient Management
- `POST /api/register/patient` - Register new patient
- `GET /api/get_patients` - Get patient list (room-filtered)
- `GET /api/patient/details/<id>` - Get patient details
- `POST /api/remove_patient` - Remove patient from monitoring

### Communication
- `POST /set_button` - Patient request via button interface
- `POST /voice_command` - Voice command processing
- `GET /get_selected_button` - Get latest patient request

## 🎯 Usage Examples

### Patient Communication Interface
Patients can communicate needs through:
- **Button Interface**: 5 predefined request buttons
- **Voice Commands**: Natural language processing
- **Gesture Recognition**: Visual communication support

### Real-Time Monitoring
- Live patient status updates
- Instant notification system
- Activity logging and tracking
- Emergency alert system

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Rahul Pharande**
- GitHub: [@pharande1028](https://github.com/pharande1028)
- Email: rahulspharande28@gmail.com

## 🙏 Acknowledgments

- Flask community for the excellent web framework
- SQLAlchemy for robust database management
- Healthcare professionals who inspired this project

## 📞 Support

For support, email rahulspharande28@gmail.com or create an issue in the GitHub repository.

---

**BedsideBot** - Enhancing Healthcare Through Technology 🏥✨