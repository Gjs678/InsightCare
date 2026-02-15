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
