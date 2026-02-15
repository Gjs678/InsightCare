#!/bin/bash

# Create all remaining Python files

# Create mood_controller.py (abbreviated for space - full version would be similar to Node.js)
cat > app/controllers/mood_controller.py << 'EOF'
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
EOF

# Create medication_controller.py (abbreviated)
cat > app/controllers/medication_controller.py << 'EOF'
"""
Medication management controller
"""
from datetime import datetime
from flask import request, jsonify
from app.config import Collections, get_collection
from app.middleware import AppError

def add_medication():
    """Add medication for patient"""
    try:
        user_id = request.user['user_id']
        data = request.validated_data
        
        med_data = {
            **data,
            'doctor_id': user_id,
            'status': 'active',
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }
        
        meds_ref = get_collection(Collections.MEDICATIONS)
        doc_ref = meds_ref.add(med_data)
        
        return jsonify({
            'success': True,
            'data': {'id': doc_ref[1].id, **med_data},
            'message': 'Medication added successfully',
            'timestamp': datetime.utcnow().isoformat()
        }), 201
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'ADD_MEDICATION_ERROR')

def get_medications(patient_id):
    """Get medications for patient"""
    try:
        status = request.args.get('status', 'active')
        
        meds_ref = get_collection(Collections.MEDICATIONS)
        query = meds_ref.where('patient_id', '==', patient_id)
        
        if status:
            query = query.where('status', '==', status)
        
        medications = [{'id': m.id, **m.to_dict()} for m in query.stream()]
        
        return jsonify({
            'success': True,
            'data': {'medications': medications, 'total': len(medications)},
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'GET_MEDICATIONS_ERROR')

def track_medication_intake():
    """Track medication intake"""
    try:
        data = request.validated_data
        
        tracking_data = {
            **data,
            'created_at': datetime.utcnow().isoformat()
        }
        
        tracking_ref = get_collection(Collections.MEDICATION_TRACKING)
        doc_ref = tracking_ref.add(tracking_data)
        
        return jsonify({
            'success': True,
            'data': {'id': doc_ref[1].id, **tracking_data},
            'message': 'Medication intake tracked',
            'timestamp': datetime.utcnow().isoformat()
        }), 201
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'TRACK_MEDICATION_ERROR')
EOF

# Create appointment_controller.py (abbreviated)
cat > app/controllers/appointment_controller.py << 'EOF'
"""
Appointment management controller
"""
from datetime import datetime, timedelta
from flask import request, jsonify
from app.config import Collections, get_collection
from app.middleware import AppError
from app.services import schedule_reminder
from app.utils import ReminderTypes, AppointmentStatus

def create_appointment():
    """Create appointment"""
    try:
        user_id = request.user['user_id']
        data = request.validated_data
        
        appt_data = {
            **data,
            'status': AppointmentStatus.SCHEDULED,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }
        
        appts_ref = get_collection(Collections.APPOINTMENTS)
        doc_ref = appts_ref.add(appt_data)
        
        # Schedule reminders
        appt_time = datetime.fromisoformat(data['date_time'])
        
        # 24 hour reminder
        reminder_24h = appt_time - timedelta(hours=24)
        if reminder_24h > datetime.utcnow():
            schedule_reminder({
                'type': ReminderTypes.APPOINTMENT,
                'recipient_id': data['patient_id'],
                'recipient_type': 'patient',
                'scheduled_for': reminder_24h.isoformat(),
                'message': f'Reminder: Appointment tomorrow at {appt_time.strftime("%I:%M %p")}',
                'metadata': {'appointment_id': doc_ref[1].id}
            })
        
        return jsonify({
            'success': True,
            'data': {'id': doc_ref[1].id, **appt_data},
            'message': 'Appointment created successfully',
            'timestamp': datetime.utcnow().isoformat()
        }), 201
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'CREATE_APPOINTMENT_ERROR')

def get_appointments():
    """Get appointments"""
    try:
        user_id = request.user['user_id']
        role = request.user['role']
        
        appts_ref = get_collection(Collections.APPOINTMENTS)
        
        if role == 'patient':
            query = appts_ref.where('patient_id', '==', user_id)
        else:
            query = appts_ref.where('doctor_id', '==', user_id)
        
        appointments = [{'id': a.id, **a.to_dict()} for a in query.stream()]
        
        return jsonify({
            'success': True,
            'data': {'appointments': appointments, 'total': len(appointments)},
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'GET_APPOINTMENTS_ERROR')
EOF

# Create alert_controller.py (abbreviated)
cat > app/controllers/alert_controller.py << 'EOF'
"""
Alert management controller
"""
from datetime import datetime
from flask import request, jsonify
from app.config import Collections, get_collection
from app.middleware import AppError

def get_alerts():
    """Get alerts for doctor"""
    try:
        user_id = request.user['user_id']
        is_read = request.args.get('is_read')
        severity = request.args.get('severity')
        limit = int(request.args.get('limit', 50))
        
        alerts_ref = get_collection(Collections.ALERTS)
        query = alerts_ref.where('doctor_id', '==', user_id)
        
        if is_read is not None:
            query = query.where('is_read', '==', is_read.lower() == 'true')
        if severity:
            query = query.where('severity', '==', severity)
        
        alerts = [{'id': a.id, **a.to_dict()} for a in query.limit(limit).stream()]
        
        # Count unread
        unread = alerts_ref.where('doctor_id', '==', user_id).where('is_read', '==', False).stream()
        
        return jsonify({
            'success': True,
            'data': {'alerts': alerts, 'unread_count': len(list(unread)), 'total': len(alerts)},
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'GET_ALERTS_ERROR')

def mark_alert_as_read(alert_id):
    """Mark alert as read"""
    try:
        user_id = request.user['user_id']
        
        alerts_ref = get_collection(Collections.ALERTS)
        alert_doc = alerts_ref.document(alert_id).get()
        
        if not alert_doc.exists:
            raise AppError('Alert not found', 404, 'ALERT_NOT_FOUND')
        
        alert_data = alert_doc.to_dict()
        
        if alert_data['doctor_id'] != user_id:
            raise AppError('Unauthorized access', 403, 'UNAUTHORIZED')
        
        alerts_ref.document(alert_id).update({
            'is_read': True,
            'read_at': datetime.utcnow().isoformat()
        })
        
        return jsonify({
            'success': True,
            'message': 'Alert marked as read',
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'MARK_READ_ERROR')
EOF

# Create controllers __init__.py
cat > app/controllers/__init__.py << 'EOF'
"""
Controllers package
"""
from . import auth_controller
from . import doctor_controller
from . import patient_controller
from . import mood_controller
from . import medication_controller
from . import appointment_controller
from . import alert_controller
EOF

echo "All controller files created!"
