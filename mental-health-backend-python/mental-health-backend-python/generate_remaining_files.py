#!/usr/bin/env python3
"""
Script to generate all remaining controller and route files
"""
import os

# Create directories
os.makedirs('app/routes', exist_ok=True)

# All controller files content
controllers = {
    'doctor_controller.py': '''"""
Doctor controller
"""
from datetime import datetime
from flask import request, jsonify
from app.config import Collections, get_collection
from app.middleware import AppError
from app.utils import SeverityLevels, determine_patient_severity, calculate_treatment_progress, generate_patient_summary

def get_doctor_profile():
    """Get doctor profile"""
    try:
        user_id = request.user['user_id']
        
        doctors_ref = get_collection(Collections.DOCTORS)
        doctor_doc = doctors_ref.document(user_id).get()
        
        if not doctor_doc.exists:
            raise AppError('Doctor profile not found', 404, 'DOCTOR_NOT_FOUND')
        
        doctor_data = doctor_doc.to_dict()
        
        # Get statistics
        patients_ref = get_collection(Collections.PATIENTS)
        all_patients = patients_ref.where('assigned_doctor_id', '==', user_id).stream()
        all_patients_list = list(all_patients)
        
        total_patients = len(all_patients_list)
        active_patients = len([p for p in all_patients_list if p.to_dict().get('status') == 'active'])
        
        # Get unread alerts
        alerts_ref = get_collection(Collections.ALERTS)
        unread_alerts = alerts_ref.where('doctor_id', '==', user_id).where('is_read', '==', False).stream()
        
        return jsonify({
            'success': True,
            'data': {
                'profile': {**doctor_data, 'id': user_id},
                'statistics': {
                    'total_patients': total_patients,
                    'active_patients': active_patients,
                    'unread_alerts': len(list(unread_alerts))
                }
            },
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'PROFILE_ERROR')

def update_doctor_profile():
    """Update doctor profile"""
    try:
        user_id = request.user['user_id']
        data = request.validated_data
        
        data['updated_at'] = datetime.utcnow().isoformat()
        
        doctors_ref = get_collection(Collections.DOCTORS)
        doctors_ref.document(user_id).update(data)
        
        updated_doc = doctors_ref.document(user_id).get()
        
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

def get_dashboard():
    """Get doctor dashboard data"""
    try:
        user_id = request.user['user_id']
        
        # Get all patients
        patients_ref = get_collection(Collections.PATIENTS)
        patients_query = patients_ref.where('assigned_doctor_id', '==', user_id).stream()
        patients = [{'id': p.id, **p.to_dict()} for p in patients_query]
        
        total_patients = len(patients)
        active_patients = len([p for p in patients if p.get('status') == 'active'])
        
        # Get critical alerts
        alerts_ref = get_collection(Collections.ALERTS)
        critical_alerts = alerts_ref.where('doctor_id', '==', user_id)\\
            .where('is_read', '==', False)\\
            .where('severity', 'in', ['high', 'critical'])\\
            .limit(10).stream()
        
        critical_alerts_list = [{'id': a.id, **a.to_dict()} for a in critical_alerts]
        
        # Severity distribution
        severity_dist = {
            'green': len([p for p in patients if p.get('severity_level') == 'green']),
            'yellow': len([p for p in patients if p.get('severity_level') == 'yellow']),
            'red': len([p for p in patients if p.get('severity_level') == 'red'])
        }
        
        return jsonify({
            'success': True,
            'data': {
                'summary': {
                    'total_patients': total_patients,
                    'active_patients': active_patients,
                    'critical_alerts': len(critical_alerts_list),
                    'critical_patients': severity_dist['red']
                },
                'severity_distribution': severity_dist,
                'critical_alerts': critical_alerts_list
            },
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'DASHBOARD_ERROR')

def get_patients():
    """Get all patients for a doctor"""
    try:
        user_id = request.user['user_id']
        status = request.args.get('status', 'active')
        severity_level = request.args.get('severity_level')
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 20))
        
        patients_ref = get_collection(Collections.PATIENTS)
        query = patients_ref.where('assigned_doctor_id', '==', user_id)
        
        if status:
            query = query.where('status', '==', status)
        if severity_level:
            query = query.where('severity_level', '==', severity_level)
        
        patients = query.stream()
        patients_list = [{'id': p.id, **p.to_dict()} for p in patients]
        
        # Pagination
        total = len(patients_list)
        start = (page - 1) * limit
        end = start + limit
        paginated = patients_list[start:end]
        
        return jsonify({
            'success': True,
            'data': {
                'patients': paginated,
                'pagination': {
                    'current_page': page,
                    'total_pages': (total + limit - 1) // limit,
                    'total_items': total,
                    'items_per_page': limit
                }
            },
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'PATIENTS_ERROR')

def get_patient_details(patient_id):
    """Get detailed patient information"""
    try:
        user_id = request.user['user_id']
        
        patients_ref = get_collection(Collections.PATIENTS)
        patient_doc = patients_ref.document(patient_id).get()
        
        if not patient_doc.exists:
            raise AppError('Patient not found', 404, 'PATIENT_NOT_FOUND')
        
        patient_data = patient_doc.to_dict()
        
        if patient_data['assigned_doctor_id'] != user_id:
            raise AppError('Unauthorized access', 403, 'UNAUTHORIZED')
        
        # Get mood entries
        mood_ref = get_collection(Collections.MOOD_ENTRIES)
        moods = mood_ref.where('patient_id', '==', patient_id).limit(30).stream()
        mood_entries = [{'id': m.id, **m.to_dict()} for m in moods]
        
        # Get medications
        meds_ref = get_collection(Collections.MEDICATIONS)
        meds = meds_ref.where('patient_id', '==', patient_id).where('status', '==', 'active').stream()
        medications = [{'id': m.id, **m.to_dict()} for m in meds]
        
        return jsonify({
            'success': True,
            'data': {
                'patient': {'id': patient_id, **patient_data},
                'mood_entries': mood_entries,
                'medications': medications
            },
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'PATIENT_DETAILS_ERROR')

def update_patient_severity(patient_id):
    """Update patient severity level"""
    try:
        user_id = request.user['user_id']
        data = request.validated_data
        
        patients_ref = get_collection(Collections.PATIENTS)
        patient_doc = patients_ref.document(patient_id).get()
        
        if not patient_doc.exists:
            raise AppError('Patient not found', 404, 'PATIENT_NOT_FOUND')
        
        patient_data = patient_doc.to_dict()
        
        if patient_data['assigned_doctor_id'] != user_id:
            raise AppError('Unauthorized access', 403, 'UNAUTHORIZED')
        
        patients_ref.document(patient_id).update({
            'severity_level': data['severity_level'],
            'severity_override': {
                'level': data['severity_level'],
                'reason': data.get('reason', 'Manual override by doctor'),
                'updated_by': user_id,
                'updated_at': datetime.utcnow().isoformat()
            },
            'updated_at': datetime.utcnow().isoformat()
        })
        
        return jsonify({
            'success': True,
            'message': 'Patient severity updated',
            'data': {'patient_id': patient_id, 'severity_level': data['severity_level']},
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'SEVERITY_UPDATE_ERROR')
''',

    'patient_controller.py': '''"""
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
'''
}

# Write controller files
for filename, content in controllers.items():
    filepath = os.path.join('app/controllers', filename)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f"Created {filepath}")

print("All controller files created successfully!")
