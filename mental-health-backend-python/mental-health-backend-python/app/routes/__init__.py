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
