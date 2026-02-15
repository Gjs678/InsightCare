"""
Patient controller
"""
from datetime import datetime
from flask import request, jsonify
from app.config import Collections, get_collection
from app.middleware import AppError

def get_patient_profile():
    """Get patient profile"""
    try:
        user_id = request.user['user_id']
        
        patients_ref = get_collection(Collections.PATIENTS)
        patient_doc = patients_ref.document(user_id).get()
        
        if not patient_doc.exists:
            raise AppError('Patient profile not found', 404, 'PATIENT_NOT_FOUND')
        
        patient_data = patient_doc.to_dict()
        
        # Get doctor info
        doctor_info = None
        if patient_data.get('assigned_doctor_id'):
            doctors_ref = get_collection(Collections.DOCTORS)
            doctor_doc = doctors_ref.document(patient_data['assigned_doctor_id']).get()
            if doctor_doc.exists:
                doctor = doctor_doc.to_dict()
                doctor_info = {
                    'id': patient_data['assigned_doctor_id'],
                    'name': doctor['name'],
                    'specialization': doctor.get('specialization'),
                    'contact_number': doctor.get('contact_number')
                }
        
        return jsonify({
            'success': True,
            'data': {
                'profile': {**patient_data, 'id': user_id},
                'doctor': doctor_info
            },
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'PROFILE_ERROR')

def update_patient_profile():
    """Update patient profile"""
    try:
        user_id = request.user['user_id']
        data = request.get_json()
        
        # Remove protected fields
        data.pop('user_id', None)
        data.pop('email', None)
        data.pop('assigned_doctor_id', None)
        data.pop('severity_level', None)
        data.pop('created_at', None)
        
        data['updated_at'] = datetime.utcnow().isoformat()
        
        patients_ref = get_collection(Collections.PATIENTS)
        patients_ref.document(user_id).update(data)
        
        updated_doc = patients_ref.document(user_id).get()
        
        return jsonify({
            'success': True,
            'data': {**updated_doc.to_dict(), 'id': user_id},
            'message': 'Profile updated successfully',
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'UPDATE_ERROR')

def create_patient():
    """Create new patient (doctor only)"""
    try:
        user_id = request.user['user_id']
        data = request.validated_data
        
        patient_data = {
            **data,
            'assigned_doctor_id': user_id,
            'status': 'active',
            'severity_level': 'yellow',
            'medical_history': data.get('medical_history', {
                'allergies': [],
                'chronic_conditions': [],
                'previous_diagnoses': [],
                'family_history': ''
            }),
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }
        
        patients_ref = get_collection(Collections.PATIENTS)
        doc_ref = patients_ref.add(patient_data)
        patient_id = doc_ref[1].id
        
        return jsonify({
            'success': True,
            'data': {'patient_id': patient_id, **patient_data},
            'message': 'Patient created successfully',
            'timestamp': datetime.utcnow().isoformat()
        }), 201
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'CREATE_ERROR')
