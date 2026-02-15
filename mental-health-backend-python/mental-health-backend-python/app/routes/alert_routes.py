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
