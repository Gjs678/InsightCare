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
