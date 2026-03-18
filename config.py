#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuration EduCongo Backend
Variables d'environnement et paramètres
"""

import os
from datetime import timedelta
import secrets

# ===== BASE DE DONNÉES =====
SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///edu_congo.db')
SQLALCHEMY_TRACK_MODIFICATIONS = False
SQLALCHEMY_ECHO = False

# ===== SÉCURITÉ =====
SECRET_KEY = os.environ.get('SECRET_KEY', secrets.token_hex(32))
JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', secrets.token_hex(32))
JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)

# Protection CSRF
WTF_CSRF_ENABLED = True
WTF_CSRF_TIME_LIMIT = None

# ===== UPLOADS =====
UPLOAD_FOLDER = os.path.join(os.getcwd(), 'static', 'uploads')
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
ALLOWED_EXTENSIONS = {
    'images': {'png', 'jpg', 'jpeg', 'gif', 'webp'},
    'documents': {'pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx'},
    'archives': {'zip', 'rar', '7z'}
}

# ===== EMAIL =====
MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
MAIL_USE_TLS = True
MAIL_USE_SSL = False
MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'educongo@gmail.com')
MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
MAIL_DEFAULT_SENDER = ('EduCongo', 'noreply@educongo.cd')

# ===== SMS (AFRICELL / VODACOM / ORANGE RDC) =====
SMS_PROVIDER = os.environ.get('SMS_PROVIDER', 'africell')
SMS_API_KEY = os.environ.get('SMS_API_KEY', '')
SMS_SENDER_ID = 'EDUCONGO'

# ===== PAIEMENT MOBILE =====
# Support pour M-Pesa, Orange Money, Airtel Money
MOBILE_MONEY_ENABLED = True
MPESA_API_KEY = os.environ.get('MPESA_API_KEY', '')
ORANGE_MONEY_API_KEY = os.environ.get('ORANGE_MONEY_API_KEY', '')
AIRTEL_MONEY_API_KEY = os.environ.get('AIRTEL_MONEY_API_KEY', '')

# ===== API EXTERNE =====
# Intégration avec services RDC
EQUIP_API_KEY = os.environ.get('EQUIP_API_KEY', '')  # Ministère Education RDC
SERNAFOR_API_KEY = os.environ.get('SERNAFOR_API_KEY', '')

# ===== CACHE =====
CACHE_TYPE = 'simple'
CACHE_DEFAULT_TIMEOUT = 300

# ===== REDIS (pour WebSocket et Cache) =====
REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')

# ===== CELERY (Tâches asynchrones) =====
CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', 'redis://localhost:6379/0')
CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')

# ===== LOGGING =====
LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
LOG_FILE = 'educongo.log'

# ===== CORS =====
CORS_ORIGINS = [
    'http://localhost:3000',
    'http://localhost:5000',
    'http://127.0.0.1:5000',
    'https://educongo.com',
    'https://www.educongo.com'
]

# ===== LANGUES =====
LANGUAGES = ['fr', 'en', 'sw', 'ln']  # Français, Anglais, Swahili, Lingala
DEFAULT_LANGUAGE = 'fr'

# ===== PROVINCES RDC =====
PROVINCES = [
    'KINSHASA',
    'BAS-CONGO',
    'BANDUNDU',
    'ÉQUATEUR',
    'PROVINCE-ORIENTALE',
    'NORD-KIVU',
    'SUD-KIVU',
    'MANIEMA',
    'KATANGA',
    'KASAÏ-OCCIDENTAL',
    'KASAÏ-ORIENTAL'
]

# ===== TYPES D'INSTITUTIONS =====
INSTITUTION_TYPES = [
    'primaire',
    'secondaire',
    'université',
    'institut_supérieur',
    'école_professionnelle'
]

# ===== ANNÉE SCOLAIRE =====
CURRENT_ACADEMIC_YEAR = '2024-2025'
ACADEMIC_YEAR_START_MONTH = 9  # Septembre
ACADEMIC_YEAR_END_MONTH = 6    # Juin

# ===== SYSTÈME DE NOTATION =====
GRADING_SYSTEM = {
    'A': {'min': 80, 'max': 100, 'label': 'Excellent'},
    'B': {'min': 70, 'max': 79, 'label': 'Très Bien'},
    'C': {'min': 60, 'max': 69, 'label': 'Bien'},
    'D': {'min': 50, 'max': 59, 'label': 'Passable'},
    'E': {'min': 40, 'max': 49, 'label': 'Faible'},
    'F': {'min': 0, 'max': 39, 'label': 'Échec'}
}

# Note de passage
PASSING_GRADE = 50

# ===== PÉRIODES D'ÉVALUATION =====
EVALUATION_PERIODS = [
    'Trimestre 1',
    'Trimestre 2',
    'Trimestre 3',
    'Examen Final',
    'Rattrapage'
]

# ===== RÔLES ET PERMISSIONS =====
ROLES = {
    'super_admin': {
        'name': 'Super Administrateur',
        'permissions': ['all']
    },
    'school_admin': {
        'name': 'Administrateur École',
        'permissions': [
            'manage_school',
            'manage_teachers',
            'manage_students',
            'manage_classes',
            'view_reports',
            'publish_results',
            'create_announcements'
        ]
    },
    'teacher': {
        'name': 'Enseignant',
        'permissions': [
            'view_classes',
            'manage_attendance',
            'enter_grades',
            'view_students',
            'upload_resources',
            'communicate'
        ]
    },
    'student': {
        'name': 'Étudiant',
        'permissions': [
            'view_profile',
            'view_results',
            'view_schedule',
            'view_announcements',
            'download_resources'
        ]
    },
    'parent': {
        'name': 'Parent',
        'permissions': [
            'view_child_profile',
            'view_child_results',
            'view_child_attendance',
            'communicate_with_teachers'
        ]
    }
}

# ===== LIMITES =====
MAX_STUDENTS_PER_CLASS = 60
MAX_CLASSES_PER_TEACHER = 10
MAX_SUBJECTS_PER_STUDENT = 15

# ===== FRAIS SCOLAIRES =====
SCHOOL_FEES_ENABLED = True
PAYMENT_METHODS = ['cash', 'mobile_money', 'bank_transfer']
CURRENCY = 'CDF'  # Franc Congolais
USD_SUPPORTED = True

# ===== NOTIFICATIONS =====
NOTIFICATION_CHANNELS = ['email', 'sms', 'push', 'in_app']
NOTIFICATION_TYPES = [
    'result_published',
    'announcement',
    'attendance_alert',
    'payment_reminder',
    'schedule_change'
]

# ===== RAPPORTS =====
REPORT_FORMATS = ['pdf', 'excel', 'csv']
REPORT_TYPES = [
    'bulletin',
    'attendance_sheet',
    'class_performance',
    'teacher_report',
    'financial_report'
]

# ===== API RATE LIMITING =====
RATELIMIT_ENABLED = True
RATELIMIT_DEFAULT = "200 per day, 50 per hour"
RATELIMIT_STORAGE_URL = REDIS_URL

# ===== BACKUP =====
BACKUP_ENABLED = True
BACKUP_INTERVAL = 'daily'  # daily, weekly, monthly
BACKUP_RETENTION_DAYS = 30
BACKUP_LOCATION = os.path.join(os.getcwd(), 'backups')

# ===== MAINTENANCE MODE =====
MAINTENANCE_MODE = False
MAINTENANCE_MESSAGE = "EduCongo est en maintenance. Nous serons bientôt de retour!"

# ===== ANALYTICS =====
ANALYTICS_ENABLED = True
TRACK_USER_ACTIVITY = True
GENERATE_INSIGHTS = True

# ===== API VERSIONING =====
API_VERSION = 'v1'
API_PREFIX = f'/api/{API_VERSION}'

# ===== WEBSOCKET =====
SOCKETIO_MESSAGE_QUEUE = REDIS_URL
SOCKETIO_ASYNC_MODE = 'threading'
SOCKETIO_CORS_ALLOWED_ORIGINS = '*'

# ===== DÉVELOPPEMENT =====
DEBUG = os.environ.get('FLASK_ENV') == 'development'
TESTING = False

# ===== PRODUCTION =====
if not DEBUG:
    # Désactiver les messages d'erreur détaillés
    PROPAGATE_EXCEPTIONS = False
    # Forcer HTTPS
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

# ===== TIMEZONE =====
TIMEZONE = 'Africa/Lubumbashi'  # Timezone RDC

# ===== CONTACT SUPPORT =====
SUPPORT_EMAIL = 'support@educongo.cd'
SUPPORT_PHONE = '+243 xxx xxx xxx'
SUPPORT_WHATSAPP = '+243 xxx xxx xxx'

print("✅ Configuration EduCongo chargée avec succès!")