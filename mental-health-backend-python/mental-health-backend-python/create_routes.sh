
cat > app/routes/auth_routes.py << 'EOF'
"""
Authentication routes
"""
from flask import Blueprint
from app.controllers import auth_controller
from app.middleware import token_required, validate_request
from app.middleware.validation import UserRegistrationSchema, UserLoginSchema

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
@validate_request(UserRegistrationSchema)
def register():
    return auth_controller.register()

@auth_bp.route('/login', methods=['POST'])
@validate_request(UserLoginSchema)
def login():
    return auth_controller.login()

@auth_bp.route('/verify', methods=['POST'])
@token_required
def verify():
    return auth_controller.verify_token_endpoint()

@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout():
    return auth_controller.logout()

@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password():
    return auth_controller.change_password()
EOF


cat > app/routes/doctor_routes.py << 'EOF'
"""
Doctor routes
"""
from flask import Blueprint
from app.controllers import doctor_controller
from app.middleware import doctor_required, validate_request
from app.middleware.validation import DoctorProfileUpdateSchema, SeverityUpdateSchema

doctor_bp = Blueprint('doctors', __name__)

@doctor_bp.route('/profile', methods=['GET'])
@doctor_required
def get_profile():
    return doctor_controller.get_doctor_profile()

@doctor_bp.route('/profile', methods=['PUT'])
@doctor_required
@validate_request(DoctorProfileUpdateSchema)
def update_profile():
    return doctor_controller.update_doctor_profile()

@doctor_bp.route('/dashboard', methods=['GET'])
@doctor_required
def dashboard():
    return doctor_controller.get_dashboard()

@doctor_bp.route('/patients', methods=['GET'])
@doctor_required
def get_patients():
    return doctor_controller.get_patients()

@doctor_bp.route('/patients/<patient_id>', methods=['GET'])
@doctor_required
def get_patient_details(patient_id):
    return doctor_controller.get_patient_details(patient_id)

@doctor_bp.route('/patients/<patient_id>/severity', methods=['PUT'])
@doctor_required
@validate_request(SeverityUpdateSchema)
def update_severity(patient_id):
    return doctor_controller.update_patient_severity(patient_id)
EOF


cat > app/routes/patient_routes.py << 'EOF'
"""
Patient routes
"""
from flask import Blueprint
from app.controllers import patient_controller
from app.middleware import patient_required, doctor_required, validate_request
from app.middleware.validation import PatientCreationSchema

patient_bp = Blueprint('patients', __name__)

@patient_bp.route('/profile', methods=['GET'])
@patient_required
def get_profile():
    return patient_controller.get_patient_profile()

@patient_bp.route('/profile', methods=['PUT'])
@patient_required
def update_profile():
    return patient_controller.update_patient_profile()

@patient_bp.route('/', methods=['POST'])
@doctor_required
@validate_request(PatientCreationSchema)
def create_patient():
    return patient_controller.create_patient()
EOF

cat > app/routes/mood_routes.py << 'EOF'
"""
Mood tracking routes
"""
from flask import Blueprint
from app.controllers import mood_controller
from app.middleware import authenticated_required, validate_request
from app.middleware.validation import MoodEntrySchema

mood_bp = Blueprint('mood', __name__)

@mood_bp.route('/', methods=['POST'])
@authenticated_required
@validate_request(MoodEntrySchema)
def create_entry():
    return mood_controller.create_mood_entry()

@mood_bp.route('/<patient_id>', methods=['GET'])
@authenticated_required
def get_entries(patient_id):
    return mood_controller.get_mood_entries(patient_id)
EOF


cat > app/routes/medication_routes.py << 'EOF'
"""
Medication routes
"""
from flask import Blueprint
from app.controllers import medication_controller
from app.middleware import authenticated_required, doctor_required, validate_request
from app.middleware.validation import MedicationEntrySchema, MedicationTrackingSchema

medication_bp = Blueprint('medications', __name__)

@medication_bp.route('/', methods=['POST'])
@doctor_required
@validate_request(MedicationEntrySchema)
def add():
    return medication_controller.add_medication()

@medication_bp.route('/<patient_id>', methods=['GET'])
@authenticated_required
def get_meds(patient_id):
    return medication_controller.get_medications(patient_id)

@medication_bp.route('/tracking', methods=['POST'])
@authenticated_required
@validate_request(MedicationTrackingSchema)
def track():
    return medication_controller.track_medication_intake()
EOF

cat > app/routes/appointment_routes.py << 'EOF'
"""
Appointment routes
"""
from flask import Blueprint
from app.controllers import appointment_controller
from app.middleware import authenticated_required, doctor_required, validate_request
from app.middleware.validation import AppointmentCreationSchema

appointment_bp = Blueprint('appointments', __name__)

@appointment_bp.route('/', methods=['POST'])
@doctor_required
@validate_request(AppointmentCreationSchema)
def create():
    return appointment_controller.create_appointment()

@appointment_bp.route('/', methods=['GET'])
@authenticated_required
def get_appointments():
    return appointment_controller.get_appointments()
EOF

cat > app/routes/alert_routes.py << 'EOF'
"""
Alert routes
"""
from flask import Blueprint
from app.controllers import alert_controller
from app.middleware import doctor_required

alert_bp = Blueprint('alerts', __name__)

@alert_bp.route('/', methods=['GET'])
@doctor_required
def get_alerts():
    return alert_controller.get_alerts()

@alert_bp.route('/<alert_id>/read', methods=['PUT'])
@doctor_required
def mark_read(alert_id):
    return alert_controller.mark_alert_as_read(alert_id)
EOF

cat > app/routes/__init__.py << 'EOF'
"""
Routes package
"""
from .auth_routes import auth_bp
from .doctor_routes import doctor_bp
from .patient_routes import patient_bp
from .mood_routes import mood_bp
from .medication_routes import medication_bp
from .appointment_routes import appointment_bp
from .alert_routes import alert_bp

__all__ = [
    'auth_bp', 'doctor_bp', 'patient_bp', 'mood_bp',
    'medication_bp', 'appointment_bp', 'alert_bp'
]
EOF

echo "All route files created!"
