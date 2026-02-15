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
