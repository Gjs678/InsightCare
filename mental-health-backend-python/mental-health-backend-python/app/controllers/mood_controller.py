"""
Mood tracking controller with sentiment analysis
"""
from datetime import datetime
from flask import request, jsonify
from app.config import Collections, get_collection
from app.middleware import AppError
from app.utils import analyze_sentiment, determine_patient_severity, calculate_average
from app.services import create_automatic_alert
from app.utils import AlertTypes, AlertSeverity

def create_mood_entry():
    """Create mood entry with sentiment analysis"""
    try:
        user_id = request.user['user_id']
        role = request.user['role']
        data = request.validated_data
        
        patient_id = data['patient_id']
        
        # If patient, can only create for themselves
        if role == 'patient' and user_id != patient_id:
            raise AppError('Patients can only create mood entries for themselves', 403, 'FORBIDDEN')
        
        # Perform sentiment analysis
        sentiment_analysis = None
        if data.get('journal_entry'):
            sentiment_analysis = analyze_sentiment(data['journal_entry'])
        
        mood_entry = {
            'patient_id': patient_id,
            'date': datetime.utcnow().isoformat(),
            'mood_score': data['mood_score'],
            'emotions': data.get('emotions', []),
            'sleep_hours': data['sleep_hours'],
            'exercise_minutes': data.get('exercise_minutes', 0),
            'journal_entry': data.get('journal_entry', ''),
            'triggers_identified': data.get('triggers_identified', []),
            'sentiment_analysis': sentiment_analysis,
            'created_at': datetime.utcnow().isoformat()
        }
        
        mood_ref = get_collection(Collections.MOOD_ENTRIES)
        doc_ref = mood_ref.add(mood_entry)
        entry_id = doc_ref[1].id
        
        # Check for critical conditions
        if sentiment_analysis and 'suicidal_ideation' in sentiment_analysis.get('flags', []):
            patients_ref = get_collection(Collections.PATIENTS)
            patient_doc = patients_ref.document(patient_id).get()
            patient_data = patient_doc.to_dict()
            
            create_automatic_alert({
                'patient_id': patient_id,
                'doctor_id': patient_data['assigned_doctor_id'],
                'type': AlertTypes.SUICIDAL_THOUGHTS,
                'severity': AlertSeverity.CRITICAL,
                'message': 'URGENT: Patient showing signs of suicidal ideation. Immediate attention required.',
                'metadata': {'mood_entry_id': entry_id}
            })
            
            # Auto-update severity to RED
            patients_ref.document(patient_id).update({
                'severity_level': 'red',
                'auto_severity_update': {
                    'reason': 'Suicidal ideation detected',
                    'timestamp': datetime.utcnow().isoformat()
                }
            })
        
        return jsonify({
            'success': True,
            'data': {'id': entry_id, **mood_entry},
            'message': 'Mood entry created successfully',
            'timestamp': datetime.utcnow().isoformat()
        }), 201
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'MOOD_ENTRY_ERROR')

def get_mood_entries(patient_id):
    """Get mood entries for a patient"""
    try:
        user_id = request.user['user_id']
        role = request.user['role']
        
        if role == 'patient' and user_id != patient_id:
            raise AppError('Unauthorized access', 403, 'UNAUTHORIZED')
        
        limit = int(request.args.get('limit', 50))
        
        mood_ref = get_collection(Collections.MOOD_ENTRIES)
        moods = mood_ref.where('patient_id', '==', patient_id).limit(limit).stream()
        mood_entries = [{'id': m.id, **m.to_dict()} for m in moods]
        
        # Calculate statistics
        scores = [m['mood_score'] for m in mood_entries if 'mood_score' in m]
        
        stats = {
            'total_entries': len(mood_entries),
            'average_mood': round(calculate_average(scores), 2) if scores else 0,
            'highest_mood': max(scores) if scores else 0,
            'lowest_mood': min(scores) if scores else 0
        }
        
        return jsonify({
            'success': True,
            'data': {'mood_entries': mood_entries, 'statistics': stats},
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'GET_MOODS_ERROR')
