"""
Authentication controller
"""
import bcrypt
from datetime import datetime
from flask import request, jsonify
from app.config import Collections, get_collection
from app.middleware import generate_token, AppError
from app.utils import UserRoles

def register():
    """Register a new user (doctor or patient)"""
    try:
        data = request.validated_data
        email = data['email']
        password = data['password']
        role = data['role']
        name = data['name']
        
        # Check if user already exists
        users_ref = get_collection(Collections.USERS)
        existing_user = users_ref.where('email', '==', email).limit(1).stream()
        
        if list(existing_user):
            raise AppError('User with this email already exists', 409, 'USER_EXISTS')
        
        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        # Create user document
        user_data = {
            'email': email,
            'password': hashed_password.decode('utf-8'),
            'role': role,
            'name': name,
            'created_at': datetime.utcnow().isoformat(),
            'last_login': None
        }
        
        # Add user
        user_doc_ref = users_ref.add(user_data)
        user_id = user_doc_ref[1].id
        
        # Create role-specific document
        if role == UserRoles.DOCTOR:
            doctors_ref = get_collection(Collections.DOCTORS)
            doctors_ref.document(user_id).set({
                'user_id': user_id,
                'name': name,
                'email': email,
                'specialization': data.get('specialization', ''),
                'license_number': data.get('license_number', ''),
                'experience': data.get('experience', 0),
                'contact_number': data.get('contact_number', ''),
                'bio': data.get('bio', ''),
                'created_at': datetime.utcnow().isoformat()
            })
        elif role == UserRoles.PATIENT:
            patients_ref = get_collection(Collections.PATIENTS)
            patients_ref.document(user_id).set({
                'user_id': user_id,
                'name': name,
                'email': email,
                'age': data.get('age', 0),
                'gender': data.get('gender', ''),
                'contact_number': data.get('contact_number', ''),
                'address': data.get('address', ''),
                'assigned_doctor_id': data.get('doctor_id'),
                'status': 'active',
                'severity_level': 'yellow',
                'medical_history': {
                    'allergies': [],
                    'chronic_conditions': [],
                    'previous_diagnoses': [],
                    'family_history': ''
                },
                'created_at': datetime.utcnow().isoformat()
            })
        
        # Generate tokens
        tokens = generate_token(user_id, role, email, False)
        
        return jsonify({
            'success': True,
            'data': {
                'user_id': user_id,
                'email': email,
                'name': name,
                'role': role,
                'token': tokens['access_token'],
                'refresh_token': tokens['refresh_token']
            },
            'message': 'User registered successfully',
            'timestamp': datetime.utcnow().isoformat()
        }), 201
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'REGISTRATION_ERROR')

def login():
    """Login user"""
    try:
        data = request.validated_data
        email = data['email']
        password = data['password']
        remember_me = data.get('remember_me', False)
        
        # Find user by email
        users_ref = get_collection(Collections.USERS)
        user_docs = users_ref.where('email', '==', email).limit(1).stream()
        user_docs_list = list(user_docs)
        
        if not user_docs_list:
            raise AppError('Invalid email or password', 401, 'INVALID_CREDENTIALS')
        
        user_doc = user_docs_list[0]
        user_data = user_doc.to_dict()
        user_id = user_doc.id
        
        # Verify password
        if not bcrypt.checkpw(password.encode('utf-8'), user_data['password'].encode('utf-8')):
            raise AppError('Invalid email or password', 401, 'INVALID_CREDENTIALS')
        
        # Update last login
        users_ref.document(user_id).update({
            'last_login': datetime.utcnow().isoformat()
        })
        
        # Generate tokens
        tokens = generate_token(user_id, user_data['role'], email, remember_me)
        
        # Get role-specific data
        role_data = {}
        if user_data['role'] == UserRoles.DOCTOR:
            doctor_doc = get_collection(Collections.DOCTORS).document(user_id).get()
            role_data = doctor_doc.to_dict() if doctor_doc.exists else {}
        elif user_data['role'] == UserRoles.PATIENT:
            patient_doc = get_collection(Collections.PATIENTS).document(user_id).get()
            role_data = patient_doc.to_dict() if patient_doc.exists else {}
        
        return jsonify({
            'success': True,
            'data': {
                'user_id': user_id,
                'email': user_data['email'],
                'name': user_data['name'],
                'role': user_data['role'],
                'token': tokens['access_token'],
                'refresh_token': tokens['refresh_token'],
                'profile': role_data
            },
            'message': 'Login successful',
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'LOGIN_ERROR')

def verify_token_endpoint():
    """Verify token endpoint"""
    try:
        user = request.user
        
        return jsonify({
            'success': True,
            'data': {
                'valid': True,
                'user_id': user['user_id'],
                'role': user['role'],
                'email': user['email']
            },
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        raise AppError(str(e), 500, 'VERIFY_ERROR')

def logout():
    """Logout user"""
    try:
        # In a production system, you might want to blacklist the token
        return jsonify({
            'success': True,
            'message': 'Logged out successfully',
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        raise AppError(str(e), 500, 'LOGOUT_ERROR')

def change_password():
    """Change password"""
    try:
        user_id = request.user['user_id']
        data = request.get_json()
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        # Get user
        users_ref = get_collection(Collections.USERS)
        user_doc = users_ref.document(user_id).get()
        
        if not user_doc.exists:
            raise AppError('User not found', 404, 'USER_NOT_FOUND')
        
        user_data = user_doc.to_dict()
        
        # Verify current password
        if not bcrypt.checkpw(current_password.encode('utf-8'), user_data['password'].encode('utf-8')):
            raise AppError('Current password is incorrect', 401, 'INVALID_PASSWORD')
        
        # Hash new password
        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
        
        # Update password
        users_ref.document(user_id).update({
            'password': hashed_password.decode('utf-8')
        })
        
        return jsonify({
            'success': True,
            'message': 'Password changed successfully',
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except AppError:
        raise
    except Exception as e:
        raise AppError(str(e), 500, 'PASSWORD_CHANGE_ERROR')
