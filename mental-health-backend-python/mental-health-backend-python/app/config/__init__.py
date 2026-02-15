"""
Configuration package
"""
from .config import get_config, Config
from .firebase_config import db, Collections, get_collection, get_timestamp

__all__ = ['get_config', 'Config', 'db', 'Collections', 'get_collection', 'get_timestamp']
