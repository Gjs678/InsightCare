"""
Error handling middleware
"""
from flask import jsonify
from datetime import datetime

class AppError(Exception):
    """Custom application error"""
    def __init__(self, message, status_code=500, code='ERROR'):
        self.message = message
        self.status_code = status_code
        self.code = code
        super().__init__(self.message)

def handle_app_error(error):
    """Handle custom app errors"""
    response = {
        'success': False,
        'error': {
            'code': error.code,
            'message': error.message
        },
        'timestamp': datetime.utcnow().isoformat()
    }
    return jsonify(response), error.status_code

def handle_404_error(error):
    """Handle 404 errors"""
    response = {
        'success': False,
        'error': {
            'code': 'NOT_FOUND',
            'message': 'The requested resource was not found'
        },
        'timestamp': datetime.utcnow().isoformat()
    }
    return jsonify(response), 404

def handle_500_error(error):
    """Handle 500 errors"""
    response = {
        'success': False,
        'error': {
            'code': 'INTERNAL_SERVER_ERROR',
            'message': 'An internal server error occurred'
        },
        'timestamp': datetime.utcnow().isoformat()
    }
    return jsonify(response), 500

def handle_generic_error(error):
    """Handle generic errors"""
    response = {
        'success': False,
        'error': {
            'code': 'ERROR',
            'message': str(error)
        },
        'timestamp': datetime.utcnow().isoformat()
    }
    return jsonify(response), 500

def register_error_handlers(app):
    """Register all error handlers with Flask app"""
    app.register_error_handler(AppError, handle_app_error)
    app.register_error_handler(404, handle_404_error)
    app.register_error_handler(500, handle_500_error)
    app.register_error_handler(Exception, handle_generic_error)
