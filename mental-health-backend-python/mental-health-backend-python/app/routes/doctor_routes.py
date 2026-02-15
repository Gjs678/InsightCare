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
