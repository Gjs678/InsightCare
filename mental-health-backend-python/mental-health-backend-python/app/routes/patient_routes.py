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
