"""
Authentication routes
"""
from flask import Blueprint
from app.controllers import auth_controller
from app.middleware import token_required, validate_request
from app.middleware.validation import UserRegistrationSchema, UserLoginSchema

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
@validate_request(UserRegistrationSchema)
def register():
    return auth_controller.register()

@auth_bp.route('/login', methods=['POST'])
@validate_request(UserLoginSchema)
def login():
    return auth_controller.login()

@auth_bp.route('/verify', methods=['POST'])
@token_required
def verify():
    return auth_controller.verify_token_endpoint()

@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout():
    return auth_controller.logout()

@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password():
    return auth_controller.change_password()
