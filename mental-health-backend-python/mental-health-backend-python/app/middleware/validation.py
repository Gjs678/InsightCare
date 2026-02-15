"""
Request validation schemas using Marshmallow
"""
from marshmallow import Schema, fields, validate, ValidationError

class UserRegistrationSchema(Schema):
    """User registration validation schema"""
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=6))
    role = fields.Str(required=True, validate=validate.OneOf(['doctor', 'patient']))
    name = fields.Str(required=True, validate=validate.Length(min=1))
    
    # Doctor specific fields
    specialization = fields.Str()
    license_number = fields.Str()
    experience = fields.Int()
    contact_number = fields.Str()
    bio = fields.Str()
    
    # Patient specific fields
    age = fields.Int(validate=validate.Range(min=0, max=150))
    gender = fields.Str()
    address = fields.Str()
    doctor_id = fields.Str()

class UserLoginSchema(Schema):
    """User login validation schema"""
    email = fields.Email(required=True)
    password = fields.Str(required=True)
    remember_me = fields.Bool(missing=False)

class PatientCreationSchema(Schema):
    """Patient creation validation schema"""
    name = fields.Str(required=True, validate=validate.Length(min=1))
    age = fields.Int(required=True, validate=validate.Range(min=0, max=150))
    gender = fields.Str(required=True)
    email = fields.Email(required=True)
    contact_number = fields.Str(required=True, validate=validate.Length(equal=10))
    address = fields.Str(required=True)
    medical_history = fields.Dict()

class MoodEntrySchema(Schema):
    """Mood entry validation schema"""
    patient_id = fields.Str(required=True)
    mood_score = fields.Int(required=True, validate=validate.Range(min=1, max=10))
    emotions = fields.List(fields.Str(), required=True)
    sleep_hours = fields.Float(required=True, validate=validate.Range(min=0, max=24))
    exercise_minutes = fields.Int(validate=validate.Range(min=0))
    journal_entry = fields.Str()
    triggers_identified = fields.List(fields.Str())

class MedicationEntrySchema(Schema):
    """Medication entry validation schema"""
    patient_id = fields.Str(required=True)
    medication_name = fields.Str(required=True, validate=validate.Length(min=1))
    dosage = fields.Str(required=True)
    frequency = fields.Str(required=True)
    prescribed_date = fields.DateTime(required=True)
    instructions = fields.Str()
    purpose = fields.Str()

class MedicationTrackingSchema(Schema):
    """Medication tracking validation schema"""
    medication_id = fields.Str(required=True)
    patient_id = fields.Str(required=True)
    taken_at = fields.DateTime(required=True)
    side_effects = fields.List(fields.Dict())
    effectiveness = fields.Int(validate=validate.Range(min=1, max=10))
    notes = fields.Str()

class AppointmentCreationSchema(Schema):
    """Appointment creation validation schema"""
    patient_id = fields.Str(required=True)
    doctor_id = fields.Str(required=True)
    date_time = fields.DateTime(required=True)
    duration = fields.Int(required=True, validate=validate.Range(min=15, max=240))
    type = fields.Str(required=True, validate=validate.OneOf(['initial', 'follow-up', 'emergency']))
    notes = fields.Str()

class DoctorProfileUpdateSchema(Schema):
    """Doctor profile update validation schema"""
    name = fields.Str(validate=validate.Length(min=1))
    specialization = fields.Str()
    license_number = fields.Str()
    experience = fields.Int(validate=validate.Range(min=0))
    contact_number = fields.Str(validate=validate.Length(equal=10))
    bio = fields.Str()

class SeverityUpdateSchema(Schema):
    """Severity level update validation schema"""
    severity_level = fields.Str(required=True, validate=validate.OneOf(['green', 'yellow', 'red']))
    reason = fields.Str()

# Validation helper function
def validate_request(schema_class):
    """Decorator to validate request data against schema"""
    from functools import wraps
    from flask import request, jsonify
    
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            schema = schema_class()
            try:
                # Validate request JSON
                data = schema.load(request.get_json())
                # Add validated data to request
                request.validated_data = data
                return f(*args, **kwargs)
            except ValidationError as err:
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'VALIDATION_ERROR',
                        'message': 'Validation failed',
                        'details': err.messages
                    }
                }), 400
        
        return decorated_function
    return decorator
