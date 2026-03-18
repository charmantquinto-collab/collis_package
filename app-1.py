#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Backend EduCongo - Version Complètement Corrigée (role et teacher_id)
"""

import os
import sys
import json
import secrets
import random
import traceback
from datetime import datetime, timedelta, timezone
from functools import wraps
from urllib.parse import quote, unquote

# Installation automatique des packages
try:
    from flask import Flask, request, jsonify, send_from_directory, send_file, redirect, session, g
    from flask_sqlalchemy import SQLAlchemy
    from sqlalchemy import func
    from flask_cors import CORS
    from werkzeug.security import generate_password_hash, check_password_hash
    import jwt
except ImportError:
    import subprocess
    packages = ['flask', 'flask-sqlalchemy', 'flask-cors', 'werkzeug', 'pyjwt']
    print("📦 Installation des dépendances manquantes...")
    for pkg in packages:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', pkg])
    from flask import Flask, request, jsonify, send_from_directory, send_file, redirect, session, g
    from flask_sqlalchemy import SQLAlchemy
    from flask_cors import CORS
    from werkzeug.security import generate_password_hash, check_password_hash
    import jwt

# ==================== CONFIGURATION ====================
app = Flask(__name__, static_folder='www', static_url_path='')
app.config['SECRET_KEY'] = 'educongo_secret_key_permanente_2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///educongo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['JWT_SECRET_KEY'] = 'jwt_secret_key_permanente_2025'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

db = SQLAlchemy(app)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# ==================== MODÈLES DE BASE DE DONNÉES ====================
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    matricule = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False) 
    nom = db.Column(db.String(80))
    postnom = db.Column(db.String(80))
    prenom = db.Column(db.String(80))
    email = db.Column(db.String(80))
    matiere = db.Column(db.String(100))
    sexe = db.Column(db.String(20))
    date_naissance = db.Column(db.Date)
    adresse = db.Column(db.String(300))
    contact_info = db.Column(db.String(120))
    profile_pic = db.Column(db.Text)
    school_matricule = db.Column(db.String(50), index=True)
    nom_ecole = db.Column(db.String(200))
    province_territoire = db.Column(db.String(50))
    province_educationnelle = db.Column(db.String(50))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    last_login = db.Column(db.DateTime)
    language = db.Column(db.String(10), default='fr')
    notifications_enabled = db.Column(db.Boolean, default=True)
  
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'matricule': self.matricule,
            'role': self.role,
            'nom': self.nom,
            'postnom': self.postnom,
            'prenom': self.prenom,
            'email': self.email if self.email else "Non defini",      # Assurez-vous que cette ligne existe
            'matiere': self.matiere if hasattr(self, 'matiere') and self.matiere else "Non assigne",  # Assurez-vous que cette ligne existe
            'sexe': self.sexe,
            'date_naissance': self.date_naissance.isoformat() if self.date_naissance else None,
            'adresse': self.adresse,
            'contact_info': self.contact_info,
            'profile_pic': self.profile_pic,
            'school_matricule': self.school_matricule,
            'nom_ecole': self.nom_ecole,
            'province_territoire': self.province_territoire,
            'province_educationnelle': self.province_educationnelle,
            'is_active': self.is_active,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'language': self.language,
            'notifications_enabled': self.notifications_enabled
        }

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    code_regional = db.Column(db.String(10))
    code_local_ecole = db.Column(db.String(10))
    code_classe = db.Column(db.String(10), index=True)
    annee_scolaire_code = db.Column(db.String(10))
    identifiant_unique = db.Column(db.String(50))
    nom_tuteur = db.Column(db.String(100))
    annee_scolaire = db.Column(db.String(20))
    type_ecole = db.Column(db.String(30))
    
    # Relation simple
    user = db.relationship('User', backref=db.backref('student_profile', uselist=False, cascade='all, delete-orphan'))

class Teacher(db.Model):
    __tablename__ = 'teachers'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    matiere = db.Column(db.String(100))
    classes = db.Column(db.Text)
    
    # Relation simple
    user = db.relationship('User', backref=db.backref('teacher_profile', uselist=False, cascade='all, delete-orphan'))

class School(db.Model):
    __tablename__ = 'schools'
    id = db.Column(db.Integer, primary_key=True)
    matricule = db.Column(db.String(50), unique=True, nullable=False, index=True)
    nom = db.Column(db.String(200), nullable=False)
    adresse = db.Column(db.String(300))
    contact = db.Column(db.String(120))
    logo = db.Column(db.Text)
    province_educationnelle = db.Column(db.String(50))
    province = db.Column(db.String(100))
    ville = db.Column(db.String(100))
    commune = db.Column(db.String(100))
    quartier = db.Column(db.String(100))
    avenue = db.Column(db.String(100))
    code_postal = db.Column(db.String(20))
    email = db.Column(db.String(120))
    telephone = db.Column(db.String(50))
    directeur = db.Column(db.String(200))
    website = db.Column(db.String(200))
    statut = db.Column(db.String(50), default='Active')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            'id': self.id,
            'matricule': self.matricule,
            'nom': self.nom,
            'adresse': self.adresse,
            'contact': self.contact,
            'logo': self.logo,
            'province_educationnelle': self.province_educationnelle,
            'province': self.province,
            'ville': self.ville,
            'statut': self.statut,
            'directeur': self.directeur,
            'telephone': self.telephone,
            'email': self.email,
            'website': self.website,
            'commune': self.commune,
            'quartier': self.quartier,
            'avenue': self.avenue,
            'code_postal': self.code_postal
        }

class Classe(db.Model):
    __tablename__ = 'classes'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), nullable=False, index=True)
    nom = db.Column(db.String(100), nullable=False)
    niveau = db.Column(db.String(50))
    school_id = db.Column(db.Integer, db.ForeignKey('schools.id', ondelete='CASCADE'))
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))  # CHANGÉ: teacher_id au lieu de enseignant_id
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relations
    school = db.relationship('School', backref='classes_list')
    teacher = db.relationship('User', backref='classes_taught')
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'nom': self.nom,
            'niveau': self.niveau,
            'school_id': self.school_id,
            'teacher_id': self.teacher_id,
            'school_name': self.school.nom if self.school else None
        }

class Result(db.Model):
    __tablename__ = 'results'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'))
    matiere = db.Column(db.String(100))
    note = db.Column(db.Float)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))  # CHANGÉ: teacher_id au lieu de enseignant_id
    date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    classe_id = db.Column(db.Integer, db.ForeignKey('classes.id', ondelete='CASCADE'))
    
    # Relations
    student = db.relationship('User', foreign_keys=[student_id], backref='student_results')
    teacher = db.relationship('User', foreign_keys=[teacher_id], backref='teacher_results')  # CHANGÉ: teacher au lieu de enseignant
    classe = db.relationship('Classe', foreign_keys=[classe_id], backref='class_results')

class Announcement(db.Model):
    """Modèle pour les annonces"""
    __tablename__ = 'announcements'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    contenu = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    school_id = db.Column(db.Integer, db.ForeignKey('schools.id'))
    target = db.Column(db.String(50), default='all')
    classe_id = db.Column(db.Integer, db.ForeignKey('classes.id'))
    priority = db.Column(db.String(20), default='normal')
    is_active = db.Column(db.Boolean, default=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations sans backref qui crée des conflits
    author = db.relationship('User', foreign_keys=[author_id])
    school = db.relationship('School', foreign_keys=[school_id])
    classe = db.relationship('Classe', foreign_keys=[classe_id])

class CalendarEvent(db.Model):
    __tablename__ = 'calendar_events'
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200))
    date = db.Column(db.Date)
    type_evenement = db.Column(db.String(50))
    school_id = db.Column(db.Integer, db.ForeignKey('schools.id', ondelete='CASCADE'))
    
    # Relations
    school = db.relationship('School', foreign_keys=[school_id])

class Resource(db.Model):
    """Modèle pour les ressources pédagogiques"""
    __tablename__ = 'resources'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    fichier_url = db.Column(db.String(500), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    classe_id = db.Column(db.Integer, db.ForeignKey('classes.id'))
    download_count = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    classe = db.relationship('Classe', foreign_keys=[classe_id])
    teacher = db.relationship('User', foreign_keys=[teacher_id], backref='teacher_resources')

class SupportMessage(db.Model):
    """Modèle pour les messages de support"""
    __tablename__ = 'support_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    expediteur = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), nullable=False)
    sujet = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    lu = db.Column(db.Boolean, default=False)
    repondu = db.Column(db.Boolean, default=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    school_id = db.Column(db.Integer, db.ForeignKey('schools.id'))
    category = db.Column(db.String(50))
    status = db.Column(db.String(20), default='en_attente') # en_attente, resolu

    # Relations
    user = db.relationship('User', foreign_keys=[user_id])


class Message(db.Model):
    """Modèle pour les messages entre utilisateurs"""
    __tablename__ = 'messages'
    
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages')
    recipient = db.relationship('User', foreign_keys=[recipient_id], backref='received_messages')

class PendingInscription(db.Model):
    __tablename__ = 'pending_inscriptions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    etape = db.Column(db.Integer, default=1)
    data = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    payment_verified = db.Column(db.Boolean, default=False)
    
    # Relations
    user = db.relationship('User', foreign_keys=[user_id])

class PrivacyPolicyAcceptance(db.Model):
    __tablename__ = 'privacy_policy_acceptance'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    accepted_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relations
    user = db.relationship('User', foreign_keys=[user_id])

class SystemSettings(db.Model):
    __tablename__ = 'system_settings'
    id = db.Column(db.Integer, primary_key=True)
    nom_plateforme = db.Column(db.String(200), default='EduCongo')
    email_contact = db.Column(db.String(120))
    edition_plateforme = db.Column(db.String(50))
    validite_matricule = db.Column(db.Integer, default=2)
    activation_paiement = db.Column(db.Boolean, default=True)
    force_mdp = db.Column(db.String(20), default='moyen')
    session_timeout = db.Column(db.Integer, default=60)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class Exercise(db.Model):
    __tablename__ = 'exercises'
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    fichier_url = db.Column(db.String(300))
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'))
    classe_id = db.Column(db.Integer, db.ForeignKey('classes.id', ondelete='CASCADE'))
    date_creation = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    date_limite = db.Column(db.DateTime)
    points = db.Column(db.Integer, default=10)
    
    # Relations
    teacher = db.relationship('User', foreign_keys=[teacher_id], backref='teacher_exercises')
    classe = db.relationship('Classe', foreign_keys=[classe_id], backref='class_exercises')
    
class ExerciseSubmission(db.Model):
    __tablename__ = 'exercise_submissions'
    id = db.Column(db.Integer, primary_key=True)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.id', ondelete='CASCADE'))
    student_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'))
    fichier_url = db.Column(db.String(300))
    date_soumission = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    note = db.Column(db.Float)
    commentaire = db.Column(db.Text)
    status = db.Column(db.String(20), default='soumis')
    
    # Relations
    exercise = db.relationship('Exercise', foreign_keys=[exercise_id])
    student = db.relationship('User', foreign_keys=[student_id], backref='student_submissions')
    
class OrientationField(db.Model):
    __tablename__ = 'orientation_fields'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    matieres_requises = db.Column(db.Text)
    note_minimale = db.Column(db.Float, default=10.0)

class OrientationTest(db.Model):
    __tablename__ = 'orientation_tests'
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    reponses = db.Column(db.Text)
    points = db.Column(db.Integer, default=1)

class OrientationResult(db.Model):
    __tablename__ = 'orientation_results'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'))
    test_id = db.Column(db.Integer, db.ForeignKey('orientation_tests.id', ondelete='CASCADE'))
    reponse = db.Column(db.Text)
    score = db.Column(db.Integer)
    date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relations
    student = db.relationship('User', foreign_keys=[student_id])
    test = db.relationship('OrientationTest', foreign_keys=[test_id])
    
class Notification(db.Model):
    """Modèle pour les notifications"""
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    titre = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type_notification = db.Column(db.String(50))
    url_action = db.Column(db.String(500))
    lue = db.Column(db.Boolean, default=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    user = db.relationship('User', foreign_keys=[user_id], backref='user_notifications')
    
class Document(db.Model):
    __tablename__ = 'documents'
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    fichier_url = db.Column(db.String(300))
    type_document = db.Column(db.String(50))
    student_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'))
    date_creation = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relations
    student = db.relationship('User', foreign_keys=[student_id])

class FAQ(db.Model):
    """Modèle pour les questions fréquentes"""
    __tablename__ = 'faqs'
    
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(500), nullable=False)
    reponse = db.Column(db.Text, nullable=False)
    categorie = db.Column(db.String(100))
    ordre = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ==================== MAPPING DES CODES DE PROVINCE ====================
PROVINCE_CODES = {
    'Sud-Kivu': 'SK',
    'Kinshasa': 'KN',
    'Kongo-Central': 'KC',
    'Kwilu': 'KW',
    'Kasaï': 'KS',
    'Kasaï-Central': 'KSC',
    'Kasaï-Oriental': 'KSO',
    'Lomami': 'LM',
    'Sankuru': 'SKR',
    'Maniema': 'MN',
    'Nord-Kivu': 'NK',
    'Ituri': 'IT',
    'Haut-Uele': 'HU',
    'Bas-Uele': 'BU',
    'Tshopo': 'TS',
    'Tshuapa': 'TP',
    'Equateur': 'EQ',
    'Mongala': 'MG',
    'Nord-Ubangi': 'NU',
    'Sud-Ubangi': 'SU',
    'Mai-Ndombe': 'MD',
    'Kwango': 'KWG',
    'Tanganyika': 'TG',
    'Haut-Lomami': 'HL',
    'Lualaba': 'LB'
}

# ==================== UTILITAIRES ====================
def generate_jwt_token(user):
    payload = {
        'user_id': user.id,
        'matricule': user.matricule,
        'role': user.role,
        'school_matricule': user.school_matricule,
        'language': user.language,
        'exp': datetime.now(timezone.utc) + app.config['JWT_ACCESS_TOKEN_EXPIRES']
    }
    return jwt.encode(payload, app.config['JWT_SECRET_KEY'], algorithm='HS256')

def verify_token(token):
    try:
        payload = jwt.decode(token, app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
        return payload
    except:
        return None

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'success': False, 'error': 'Token manquant'}), 401
        
        try:
            token = token.split(' ')[1]
            payload = verify_token(token)
            if not payload:
                return jsonify({'success': False, 'error': 'Token invalide'}), 401
            
            request.user_id = payload['user_id']
            request.user_role = payload['role']
            request.user_school_matricule = payload.get('school_matricule')
        except:
            return jsonify({'success': False, 'error': 'Token invalide'}), 401
        
        return f(*args, **kwargs)
    return decorated

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if request.user_role not in roles:
                return jsonify({
                    'success': False, 
                    'error': f'Permission refusée. Rôles autorisés: {", ".join(roles)}'
                }), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def get_user_from_token():
    """Extraire l'utilisateur du token JWT"""
    try:
        token = request.headers.get('Authorization') or request.args.get('token')
        
        if not token:
            return None
        
        if token.startswith('Bearer '):
            token = token.split(' ')[1]
        
        payload = verify_token(token)
        if not payload:
            return None
        
        user = User.query.get(payload['user_id'])
        if not user or not user.is_active:
            return None
        
        return user
        
    except Exception as e:
        return None

def log_error(error_msg, details=None):
    print(f"❌ ERREUR: {error_msg}")
    if details:
        print(f"   Détails: {details}")
    print(f"   Traceback: {traceback.format_exc()}")

def check_permission(user_id, required_role=None, school_matricule=None, class_code=None):
    """Vérifier les permissions d'un utilisateur"""
    user = User.query.get(user_id)
    
    if not user or not user.is_active:
        return False
    
    # Vérifier le rôle
    if required_role and user.role != required_role:
        if user.role != 'super_admin':
            return False
    
    # Vérifier l'école
    if school_matricule and user.school_matricule != school_matricule:
        if user.role != 'super_admin':
            return False
    
    # Vérifier la classe
    if class_code and user.role in ['teacher', 'student']:
        if user.role == 'teacher':
            teacher = Teacher.query.filter_by(user_id=user.id).first()
            if teacher and teacher.classes:
                classes_list = json.loads(teacher.classes)
                if class_code not in classes_list:
                    return False
        elif user.role == 'student':
            student = Student.query.filter_by(user_id=user.id).first()
            if student and student.code_classe != class_code:
                return False
    
    return True

def get_user_school(user_id):
    """Obtenir l'école de l'utilisateur"""
    user = User.query.get(user_id)
    if user and user.school_matricule:
        return School.query.filter_by(matricule=user.school_matricule).first()
    return None

def get_user_classes(user_id):
    """Obtenir les classes de l'utilisateur"""
    user = User.query.get(user_id)
    if not user:
        return []
    
    if user.role == 'teacher':
        teacher = Teacher.query.filter_by(user_id=user.id).first()
        if teacher and teacher.classes:
            classes_list = json.loads(teacher.classes)
            return Classe.query.filter(Classe.code.in_(classes_list)).all()
    elif user.role == 'student':
        student = Student.query.filter_by(user_id=user.id).first()
        if student and student.code_classe:
            return Classe.query.filter_by(code=student.code_classe).all()
    
    return []

def create_notification(user_id, titre, message, type_notification, url_action=None):
    """Créer une notification pour un utilisateur"""
    try:
        user = User.query.get(user_id)
        if not user or not user.notifications_enabled:
            return None
        
        notification = Notification(
            user_id=user_id,
            titre=titre,
            message=message,
            type_notification=type_notification,
            url_action=url_action
        )
        db.session.add(notification)
        db.session.flush()
        return notification
    except:
        return None

def send_bulk_notifications(school_matricule, titre, message, type_notification, url_action=None, roles=None):
    """Envoyer des notifications en masse à une école"""
    try:
        query = User.query.filter_by(
            school_matricule=school_matricule,
            is_active=True,
            notifications_enabled=True
        )
        
        if roles:
            query = query.filter(User.role.in_(roles))
        
        users = query.all()
        notified_count = 0
        
        for user in users:
            notification = create_notification(
                user.id,
                titre,
                message,
                type_notification,
                url_action
            )
            if notification:
                notified_count += 1
        
        db.session.commit()
        return notified_count
    except Exception as e:
        db.session.rollback()
        log_error("Erreur notifications en masse", str(e))
        return 0

# ==================== ROUTES STATIQUES ====================
@app.route('/')
def serve_index():
    # On ajoute 'www/' devant le nom du fichier
    return send_file('www/acceuil educongo.html')

@app.route('/acceuil%20educongo.html')
@app.route('/acceuil educongo.html')
def serve_accueil():
    """Servir la page d'accueil avec gestion des espaces dans l'URL"""
    try:
        return send_file('acceuil educongo.html')
    except:
        return send_file('acceuil educongo .html')

@app.route('/dashboard')
def dashboard_redirect():
    """Rediriger vers le bon dashboard selon le rôle"""
    token = request.cookies.get('token') or request.headers.get('Authorization') or request.args.get('token')
    
    if token:
        try:
            if token.startswith('Bearer '):
                token = token.split(' ')[1]
            payload = verify_token(token)
            if payload:
                role = payload.get('role')
                dashboard_urls = {
                    'student': '/Eleves.html',
                    'teacher': '/Enseignant.html',
                    'school_admin': '/Ecole.html',
                    'super_admin': '/super%20admn.html'
                }
                dashboard_url = dashboard_urls.get(role, '/')
                return redirect(f'{dashboard_url}?token={quote(token)}')
        except:
            pass
    
    return redirect('/')

@app.route('/Eleves.html')
def serve_student_dashboard():
    try:
        return send_file('www/Eleves.html')
    except:
        return jsonify({
            'success': False,
            'error': 'Page tableau de bord élève non trouvée'
        }), 404

@app.route('/Enseignant.html')
def serve_teacher_dashboard():
    try:
        return send_file('www/Enseignant.html')
    except:
        return jsonify({
            'success': False,
            'error': 'Page tableau de bord enseignant non trouvée'
        }), 404

@app.route('/Ecole.html')
def serve_school_admin_dashboard():
    try:
        return send_file('www/Ecole.html')
    except:
        return jsonify({
            'success': False,
            'error': 'Page tableau de bord admin école non trouvée'
        }), 404

@app.route('/super admn.html')
def serve_super_admin():
    try:
        # Ajoutez 'www/' devant le nom du fichier
        return send_file('www/super admn.html')
    except Exception as e:
        return jsonify({
            "success": False,
            "error": "Page tableau de bord super admin non trouvée",
            "message": str(e)
        }), 404

@app.route('/<path:path>')
def send_report(path):
    # Si l'utilisateur demande "Eleves.html", Flask le cherchera dans le dossier "www"
    return send_from_directory('www', path)

# ==================== ROUTES DE POLITIQUE DE CONFIDENTIALITÉ ====================
@app.route('/api/privacy-policy/accept', methods=['POST'])
def accept_privacy_policy():
    """Accepter la politique de confidentialité"""
    try:
        data = request.get_json()
        
        user_id = data.get('user_id')
        matricule = data.get('matricule')
        token = request.headers.get('Authorization')
        
        user = None
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token.split(' ')[1]
                payload = verify_token(token)
                if payload:
                    user = User.query.get(payload['user_id'])
            except Exception as e:
                print(f"⚠️ Erreur de vérification token: {e}")
        
        if not user and user_id:
            user = User.query.get(int(user_id))
        
        if not user and matricule:
            user = User.query.filter_by(matricule=matricule).first()
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'Utilisateur non trouvé',
                'dashboard_url': '/'
            }), 404
        
        existing = PrivacyPolicyAcceptance.query.filter_by(user_id=user.id).first()
        if not existing:
            acceptance = PrivacyPolicyAcceptance(user_id=user.id)
            db.session.add(acceptance)
            db.session.commit()
        
        dashboard_urls = {
            'student': '/Eleves.html',
            'teacher': '/Enseignant.html',
            'school_admin': '/Ecole.html',
            'super_admin': '/super%20admn.html'
        }
        
        dashboard_url = dashboard_urls.get(user.role, '/')
        
        if not token:
            token = generate_jwt_token(user)
        
        return jsonify({
            'success': True,
            'message': 'Politique de confidentialité acceptée avec succès',
            'dashboard_url': dashboard_url,
            'user_type': user.role,
            'token': token,
            'redirect': True
        }), 200
        
    except Exception as e:
        db.session.rollback()
        log_error("Erreur lors de l'acceptation de la politique", str(e))
        
        return jsonify({
            'success': False,
            'error': str(e),
            'dashboard_url': '/'
        }), 500

@app.route('/api/privacy-policy/check', methods=['GET'])
def check_privacy_policy():
    """Vérifier si l'utilisateur a accepté la politique"""
    try:
        token = request.headers.get('Authorization') or request.args.get('token')
        user_id = request.args.get('user_id')
        matricule = request.args.get('matricule')
        
        user = None
        
        if token:
            try:
                if token.startswith('Bearer '):
                    token = token.split(' ')[1]
                payload = verify_token(token)
                if payload:
                    user = User.query.get(payload['user_id'])
            except:
                pass
        
        if not user and user_id:
            user = User.query.get(int(user_id))
        
        if not user and matricule:
            user = User.query.filter_by(matricule=matricule).first()
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'Utilisateur non trouvé'
            }), 404
        
        accepted = PrivacyPolicyAcceptance.query.filter_by(user_id=user.id).first() is not None
        
        return jsonify({
            'success': True,
            'accepted': accepted,
            'user_id': user.id,
            'matricule': user.matricule,
            'role': user.role
        }), 200
        
    except Exception as e:
        log_error("Erreur de vérification de politique", str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ==================== ROUTES D'AUTHENTIFICATION ====================
@app.route('/api/auth/check', methods=['GET'])
def check_auth():
    """Vérifier si l'utilisateur est authentifié"""
    try:
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({
                'success': False,
                'is_authenticated': False,
                'message': 'Token manquant'
            }), 401
        
        try:
            token = token.split(' ')[1]
            payload = verify_token(token)
            
            if not payload:
                return jsonify({
                    'success': False,
                    'is_authenticated': False,
                    'message': 'Token invalide'
                }), 401
            
            user = User.query.get(payload['user_id'])
            if not user or not user.is_active:
                return jsonify({
                    'success': False,
                    'is_authenticated': False,
                    'message': 'Utilisateur non trouvé ou inactif'
                }), 401
            
            # Mettre à jour la dernière connexion
            user.last_login = datetime.now(timezone.utc)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'is_authenticated': True,
                'user': user.to_dict(),
                'role': user.role,
                'message': 'Utilisateur authentifié',
                'language': user.language
            }), 200
            
        except Exception as e:
            return jsonify({
                'success': False,
                'is_authenticated': False,
                'message': str(e)
            }), 401
            
    except Exception as e:
        return jsonify({
            'success': False,
            'is_authenticated': False,
            'message': str(e)
        }), 500

# ==================== ROUTES DE CONNEXION ====================
@app.route('/api/connexion', methods=['POST'])
def login():
    try:
        data = request.get_json()
        identifiant = data.get('identifiant', '').upper().strip()
        password = data.get('password', '')
        
        user = User.query.filter_by(matricule=identifiant).first()
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'Identifiant ou mot de passe incorrect'
            }), 401
        
        if not user.check_password(password):
            return jsonify({
                'success': False,
                'error': 'Identifiant ou mot de passe incorrect'
            }), 401
        
        if not user.is_active:
            return jsonify({
                'success': False,
                'error': 'Compte désactivé. Contactez un administrateur.'
            }), 403
        
        user.last_login = datetime.now(timezone.utc)
        db.session.commit()
        
        token = generate_jwt_token(user)
        
        policy_accepted = PrivacyPolicyAcceptance.query.filter_by(user_id=user.id).first() is not None
        
        return jsonify({
            'success': True,
            'message': 'Connexion réussie',
            'user': user.to_dict(),
            'token': token,
            'userType': user.role,
            'policy_accepted': policy_accepted,
            'dashboard_url': f'/auth/redirect?token={token}',
            'privacy_required': not policy_accepted,
        }), 200
        
    except Exception as e:
        log_error("Erreur de connexion", str(e))
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Erreur de connexion au serveur'
        }), 500

@app.route('/api/auth/logout', methods=['POST'])
@token_required
def logout():
    try:
        user = User.query.get(request.user_id)
        if user:
            user.last_login = datetime.now(timezone.utc)
            db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Déconnexion réussie'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ==================== ROUTES DE RÉINITIALISATION ====================
@app.route('/api/mot-de-passe/reset-code', methods=['POST'])
def send_reset_code():
    try:
        data = request.get_json()
        identifiant = data.get('identifiant', '').upper().strip()
        
        user = User.query.filter_by(matricule=identifiant).first()
        if not user:
            return jsonify({
                'success': False,
                'error': 'Utilisateur non trouvé'
            }), 404
        
        reset_code = '123456'
        
        return jsonify({
            'success': True,
            'message': 'Code de réinitialisation envoyé',
            'code': reset_code
        }), 200
        
    except Exception as e:
        log_error("Erreur d'envoi de code", str(e))
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Erreur lors de l\'envoi du code'
        }), 500

@app.route('/api/mot-de-passe/reset', methods=['POST'])
def reset_password():
    try:
        data = request.get_json()
        identifiant = data.get('identifiant', '').upper().strip()
        code = data.get('code')
        new_password = data.get('newPassword')
        confirm_password = data.get('confirmNewPassword')
        
        if not identifiant or not code or not new_password:
            return jsonify({
                'success': False,
                'error': 'Données manquantes'
            }), 400
        
        if new_password != confirm_password:
            return jsonify({
                'success': False,
                'error': 'Les mots de passe ne correspondent pas'
            }), 400
        
        if code != '123456':
            return jsonify({
                'success': False,
                'error': 'Code incorrect'
            }), 400
        
        user = User.query.filter_by(matricule=identifiant).first()
        if not user:
            return jsonify({
                'success': False,
                'error': 'Utilisateur non trouvé'
            }), 404
        
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Mot de passe réinitialisé avec succès'
        }), 200
        
    except Exception as e:
        log_error("Erreur de réinitialisation", str(e))
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Erreur lors de la réinitialisation'
        }), 500

# ==================== ROUTES ANNONCES VISIBLES ====================
@app.route('/api/announcements/visible', methods=['GET'])
@token_required
def get_visible_announcements():
    """Récupérer les annonces visibles selon le rôle avec filtrage correct"""
    try:
        user = User.query.get(request.user_id)
        
        print(f"🔍 Récupération annonces pour: {user.role}, école: {user.school_matricule}")
        
        query = Announcement.query
        
        if user.role == 'super_admin':
            # Super admin voit toutes les annonces
            announcements = query.order_by(Announcement.date.desc()).all()
            print(f"👑 Super admin - {len(announcements)} annonces")
            
        elif user.role in ['school_admin', 'teacher', 'student']:
            # CRITIQUE: Filtrer par l'école de l'utilisateur
            if user.school_matricule:
                school = School.query.filter_by(matricule=user.school_matricule).first()
                if school:
                    announcements = query.filter_by(
                        school_id=school.id
                    ).order_by(Announcement.date.desc()).all()
                    print(f"🏫 {user.role} - {len(announcements)} annonces pour école {school.nom}")
                else:
                    announcements = []
                    print(f"⚠️ École non trouvée: {user.school_matricule}")
            else:
                announcements = []
                print(f"⚠️ Utilisateur sans school_matricule: {user.matricule}")
        else:
            return jsonify({'success': False, 'error': 'Rôle non autorisé'}), 403
        
        # Construction de la réponse
        announcements_list = []
        for ann in announcements:
            author = User.query.get(ann.author_id)
            school_info = School.query.get(ann.school_id) if ann.school_id else None
            
            ann_data = {
                'id': ann.id,
                'titre': ann.titre,
                'contenu': ann.contenu,
                'date': ann.date.strftime('%Y-%m-%d %H:%M'),
                'auteur_nom': f"{author.prenom} {author.nom}" if author else "Admin",
                'ecole_nom': school_info.nom if school_info else (user.nom_ecole or "N/A"),
                'ecole_id': ann.school_id,
                'author_role': author.role if author else None
            }
            
            announcements_list.append(ann_data)
        
        return jsonify({
            'success': True,
            'announcements': announcements_list,
            'count': len(announcements_list),
            'user_role': user.role,
            'user_ecole': user.nom_ecole,
            'user_school_matricule': user.school_matricule
        }), 200
        
    except Exception as e:
        log_error("Erreur récupération annonces", str(e))
        return jsonify({'success': False, 'error': str(e), 'debug': traceback.format_exc()}), 500

@app.route('/api/announcements/create', methods=['POST'])
@token_required
@role_required('school_admin', 'super_admin')
def create_announcement():
    """Créer une annonce avec validation améliorée"""
    try:
        user = User.query.get(request.user_id)
        
        data = request.get_json()
        
        # Validation des données
        required_fields = ['titre', 'contenu']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False, 
                    'error': f'Champ requis: {field}'
                }), 400
        
        # S'assurer que l'admin appartient à une école
        if user.role == 'school_admin' and not user.school_matricule:
            return jsonify({
                'success': False, 
                'error': 'Admin sans école assignée'
            }), 400
        
        # Trouver l'école
        school = None
        if user.role == 'school_admin':
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if not school:
                return jsonify({
                    'success': False, 
                    'error': 'École non trouvée'
                }), 404
        elif user.role == 'super_admin' and data.get('school_id'):
            school = School.query.get(data.get('school_id'))
        
        # Création de l'annonce
        announcement = Announcement(
            titre=data.get('titre'),
            contenu=data.get('contenu'),
            school_id=school.id if school else None,
            author_id=user.id
        )
        
        db.session.add(announcement)
        db.session.flush()
        
        # NOTIFICATION AUTOMATIQUE - CRITIQUE
        notified_count = 0
        if school:
            notified_count = send_bulk_notifications(
                school_matricule=school.matricule,
                titre=f"📢 {announcement.titre}",
                message=announcement.contenu,
                type_notification='annonce',
                url_action=f'/announcements/{announcement.id}',
                roles=['teacher', 'student']
            )
            print(f"🔔 Notifications envoyées à {notified_count} utilisateurs")
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Annonce publiée avec succès',
            'announcement_id': announcement.id,
            'notified_users': notified_count,
            'debug_info': {
                'school_id': school.id if school else None,
                'author_id': user.id,
                'school_matricule': school.matricule if school else None
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        log_error("Erreur création annonce", str(e))
        return jsonify({
            'success': False, 
            'error': str(e)
        }), 500

@app.route('/api/announcements/<int:announcement_id>', methods=['GET'])
@token_required
def get_announcement_detail(announcement_id):
    """Récupérer les détails d'une annonce spécifique"""
    try:
        user = User.query.get(request.user_id)
        announcement = Announcement.query.get(announcement_id)
        
        if not announcement:
            return jsonify({'success': False, 'error': 'Annonce non trouvée'}), 404
        
        # Vérifier les permissions
        if user.role != 'super_admin':
            if announcement.school_id:
                school = School.query.get(announcement.school_id)
                if school and user.school_matricule != school.matricule:
                    return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        author = User.query.get(announcement.author_id)
        school_info = School.query.get(announcement.school_id) if announcement.school_id else None
        
        return jsonify({
            'success': True,
            'announcement': {
                'id': announcement.id,
                'titre': announcement.titre,
                'contenu': announcement.contenu,
                'date': announcement.date.strftime('%Y-%m-%d %H:%M'),
                'auteur_nom': f"{author.prenom} {author.nom}" if author else "Admin",
                'auteur_role': author.role if author else None,
                'ecole_nom': school_info.nom if school_info else None,
                'ecole_id': announcement.school_id
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES ANNONCES (COMPLÉMENTAIRES) ====================

@app.route('/api/announcements/<int:announcement_id>', methods=['PUT', 'DELETE'])
@token_required
@role_required('school_admin', 'super_admin')
def update_delete_announcement(announcement_id):
    """Mettre à jour ou supprimer une annonce"""
    try:
        user = User.query.get(request.user_id)
        announcement = Announcement.query.get(announcement_id)
        
        if not announcement:
            return jsonify({'success': False, 'error': 'Annonce non trouvée'}), 404
        
        # Vérifier les permissions
        if user.role == 'school_admin':
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if not school or announcement.school_id != school.id:
                return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        if request.method == 'PUT':
            data = request.get_json()
            
            if 'titre' in data:
                announcement.titre = data.get('titre')
            if 'contenu' in data:
                announcement.contenu = data.get('contenu')
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Annonce modifiée avec succès',
                'announcement_id': announcement.id
            }), 200
        
        elif request.method == 'DELETE':
            db.session.delete(announcement)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Annonce supprimée avec succès'
            }), 200
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES RESSOURCES VISIBLES (CORRIGÉES) ====================
@app.route('/api/resources/visible', methods=['GET'])
@token_required
def get_visible_resources():
    """Récupérer les ressources visibles selon le rôle avec filtrage correct"""
    try:
        user = User.query.get(request.user_id)
        
        if user.role == 'super_admin':
            # Super admin voit toutes les ressources
            resources = Resource.query.order_by(Resource.date.desc()).all()
        elif user.role == 'school_admin':
            # Admin école voit les ressources de son école
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if school:
                # Récupérer tous les enseignants de l'école
                teachers = User.query.filter_by(
                    role='teacher',
                    school_matricule=school.matricule
                ).all()
                teacher_ids = [t.id for t in teachers]
                
                resources = Resource.query.filter(
                    Resource.teacher_id.in_(teacher_ids)
                ).order_by(Resource.date.desc()).all()
            else:
                resources = []
        elif user.role == 'teacher':
            # Enseignant voit ses propres ressources
            resources = Resource.query.filter(
                Resource.teacher_id == user.id
            ).order_by(Resource.date.desc()).all()
        elif user.role == 'student':
            # Élève voit les ressources de sa classe et de son école
            student_profile = Student.query.filter_by(user_id=user.id).first()
            if student_profile and student_profile.code_classe:
                # Trouver la classe
                classe = Classe.query.filter_by(code=student_profile.code_classe).first()
                if classe:
                    # Ressources spécifiques à la classe
                    class_resources = Resource.query.filter_by(
                        classe_id=classe.id
                    ).order_by(Resource.date.desc()).all()
                    
                    # Ressources générales de l'école (sans classe spécifique)
                    school_teachers = User.query.filter_by(
                        school_matricule=user.school_matricule,
                        role='teacher'
                    ).all()
                    teacher_ids = [t.id for t in school_teachers]
                    
                    general_resources = Resource.query.filter(
                        Resource.teacher_id.in_(teacher_ids),
                        Resource.classe_id.is_(None)
                    ).order_by(Resource.date.desc()).all()
                    
                    resources = class_resources + general_resources
                else:
                    resources = []
            else:
                resources = []
        else:
            return jsonify({'success': False, 'error': 'Rôle non autorisé'}), 403
        
        # Éliminer les doublons
        seen_ids = set()
        unique_resources = []
        for resource in resources:
            if resource.id not in seen_ids:
                seen_ids.add(resource.id)
                unique_resources.append(resource)
        
        resources_list = []
        for resource in unique_resources:
            teacher = User.query.get(resource.teacher_id)
            classe = Classe.query.get(resource.classe_id) if resource.classe_id else None
            
            resources_list.append({
                'id': resource.id,
                'titre': resource.titre,
                'description': resource.description if resource.description else '',
                'fichier_url': resource.fichier_url,
                'date': resource.date.strftime('%Y-%m-%d'),
                'enseignant': f"{teacher.prenom} {teacher.nom}" if teacher else "Inconnu",
                'classe': classe.nom if classe else "Toutes classes",
                'ecole': teacher.nom_ecole if teacher else "Inconnue"
            })
        
        return jsonify({
            'success': True,
            'resources': resources_list,
            'count': len(resources_list),
            'user_role': user.role,
            'user_ecole': user.nom_ecole
        }), 200
        
    except Exception as e:
        log_error("Erreur récupération ressources", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/resources/create', methods=['POST'])
@token_required
@role_required('teacher', 'school_admin', 'super_admin')
def create_resource():
    """Créer une ressource (version améliorée)"""
    try:
        user = User.query.get(request.user_id)
        data = request.get_json()
        
        titre = data.get('titre')
        description = data.get('description', '')
        fichier_url = data.get('fichier_url', '')
        classe_id = data.get('classe_id')
        
        if not titre:
            return jsonify({'success': False, 'error': 'Titre requis'}), 400
        
        # Validation de l'école pour les enseignants
        if user.role == 'teacher' and not user.school_matricule:
            return jsonify({'success': False, 'error': 'Enseignant sans école'}), 400
        
        resource = Resource(
            titre=titre,
            description=description,
            fichier_url=fichier_url,
            teacher_id=user.id,
            classe_id=classe_id
        )
        
        db.session.add(resource)
        db.session.flush()
        
        # Notifications pour la classe concernée
        if resource.classe_id:
            classe = Classe.query.get(resource.classe_id)
            if classe:
                students = Student.query.filter_by(code_classe=classe.code).all()
                for student in students:
                    create_notification(
                        student.user_id,
                        'Nouvelle ressource',
                        f"📚 {resource.titre}",
                        'ressource',
                        f'/resources/{resource.id}'
                    )
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Ressource créée avec succès',
            'resource_id': resource.id,
            'resource': {
                'id': resource.id,
                'titre': resource.titre,
                'description': resource.description,
                'fichier_url': resource.fichier_url
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES EXERCICES VISIBLES (CORRIGÉES) ====================
@app.route('/api/exercises/visible', methods=['GET'])
@token_required
def get_visible_exercises():
    """Récupérer les exercices visibles selon le rôle avec filtrage correct"""
    try:
        user = User.query.get(request.user_id)
        
        if user.role == 'super_admin':
            # Super admin voit tous les exercices
            exercises = Exercise.query.order_by(Exercise.date_creation.desc()).all()
        elif user.role == 'school_admin':
            # Admin école voit les exercices de son école
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if school:
                # Récupérer les classes de l'école
                classes = Classe.query.filter_by(school_id=school.id).all()
                class_ids = [c.id for c in classes]
                
                exercises = Exercise.query.filter(
                    Exercise.classe_id.in_(class_ids)
                ).order_by(Exercise.date_creation.desc()).all()
            else:
                exercises = []
        elif user.role == 'teacher':
            # Enseignant voit ses propres exercices
            exercises = Exercise.query.filter_by(
                teacher_id=user.id
            ).order_by(Exercise.date_creation.desc()).all()
        elif user.role == 'student':
            # Élève voit les exercices de sa classe
            student_profile = Student.query.filter_by(user_id=user.id).first()
            if student_profile and student_profile.code_classe:
                # Trouver l'ID de la classe
                classe = Classe.query.filter_by(code=student_profile.code_classe).first()
                if classe:
                    exercises = Exercise.query.filter_by(
                        classe_id=classe.id
                    ).order_by(Exercise.date_creation.desc()).all()
                else:
                    exercises = []
            else:
                exercises = []
        else:
            return jsonify({'success': False, 'error': 'Rôle non autorisé'}), 403
        
        exercises_list = []
        for exercise in exercises:
            teacher = User.query.get(exercise.teacher_id)
            classe = Classe.query.get(exercise.classe_id) if exercise.classe_id else None
            
            # Vérifier les soumissions pour les étudiants
            submission = None
            if user.role == 'student':
                submission = ExerciseSubmission.query.filter_by(
                    exercise_id=exercise.id,
                    student_id=user.id
                ).first()
            
            exercises_list.append({
                'id': exercise.id,
                'titre': exercise.titre,
                'description': exercise.description,
                'fichier_url': exercise.fichier_url,
                'date_creation': exercise.date_creation.strftime('%Y-%m-%d'),
                'date_limite': exercise.date_limite.strftime('%Y-%m-%d') if exercise.date_limite else None,
                'points': exercise.points,
                'enseignant': f"{teacher.prenom} {teacher.nom}" if teacher else "Inconnu",
                'classe': classe.nom if classe else "Toutes classes",
                'soumission': {
                    'status': submission.status if submission else 'non_soumis',
                    'note': submission.note if submission else None,
                    'date': submission.date_soumission.strftime('%Y-%m-%d') if submission else None
                } if user.role == 'student' else None
            })
        
        return jsonify({
            'success': True,
            'exercises': exercises_list,
            'count': len(exercises_list),
            'user_role': user.role
        }), 200
        
    except Exception as e:
        log_error("Erreur récupération exercices", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/exercises/create', methods=['POST'])
@token_required
@role_required('teacher', 'school_admin', 'super_admin')
def create_exercise():
    """Créer un exercice"""
    try:
        user = User.query.get(request.user_id)
        data = request.get_json()
        
        if not data.get('titre') or not data.get('description'):
            return jsonify({'success': False, 'error': 'Titre et description requis'}), 400
        
        exercise = Exercise(
            titre=data.get('titre'),
            description=data.get('description'),
            fichier_url=data.get('fichier_url'),
            teacher_id=user.id,
            classe_id=data.get('classe_id'),
            points=data.get('points', 10)
        )
        
        if data.get('date_limite'):
            exercise.date_limite = datetime.strptime(data.get('date_limite'), '%Y-%m-%d')
        
        db.session.add(exercise)
        db.session.flush()
        
        # Créer des notifications pour les élèves concernés
        if exercise.classe_id:
            classe = Classe.query.get(exercise.classe_id)
            if classe:
                students = Student.query.filter_by(code_classe=classe.code).all()
                for student in students:
                    create_notification(
                        student.user_id,
                        'Nouvel exercice',
                        f"📝 {exercise.titre}",
                        'exercice',
                        f'/exercises/{exercise.id}'
                    )
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Exercice créé avec succès',
            'exercise_id': exercise.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    
@app.route('/api/test-upload', methods=['POST'])
@token_required
def test_file_upload():
    """Route de test pour l'upload de fichiers"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'Aucun fichier'}), 400
        
        file = request.files['file']
        
        return jsonify({
            'success': True,
            'filename': file.filename,
            'content_type': file.content_type,
            'size': len(file.read())
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES CALENDRIER VISIBLE ====================
@app.route('/api/calendar/visible', methods=['GET'])
@token_required
def get_visible_calendar():
    """Récupérer les événements du calendrier selon le rôle"""
    try:
        user = User.query.get(request.user_id)
        
        if user.role == 'super_admin':
            # Super admin voit tous les événements
            events = CalendarEvent.query.order_by(CalendarEvent.date).all()
        elif user.role in ['school_admin', 'teacher', 'student']:
            # Autres rôles voient les événements de leur école
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if school:
                events = CalendarEvent.query.filter_by(
                    school_id=school.id
                ).order_by(CalendarEvent.date).all()
            else:
                events = []
        else:
            return jsonify({'success': False, 'error': 'Rôle non autorisé'}), 403
        
        events_list = []
        for event in events:
            school_info = School.query.get(event.school_id) if event.school_id else None
            
            events_list.append({
                'id': event.id,
                'titre': event.titre,
                'date': event.date.strftime('%Y-%m-%d'),
                'type_evenement': event.type_evenement,
                'ecole': school_info.nom if school_info else "Toutes écoles"
            })
        
        return jsonify({
            'success': True,
            'events': events_list,
            'count': len(events_list),
            'user_ecole': user.nom_ecole
        }), 200
        
    except Exception as e:
        log_error("Erreur récupération calendrier", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES ÉLÈVES ====================
@app.route('/api/student/profile', methods=['GET'])
@token_required
@role_required('student')
def get_student_profile():
    try:
        user = User.query.get(request.user_id)
        student = Student.query.filter_by(user_id=user.id).first()
        
        response_data = user.to_dict()
        if student:
            response_data.update({
                'classe': student.code_classe,
                'tuteur': student.nom_tuteur,
                'ecole': user.nom_ecole,
                'telephone': user.contact_info,
                'email': user.contact_info,
                'photo': user.profile_pic or '/images/default-profile.png'
            })
        
        return jsonify({
            'success': True,
            **response_data
        }), 200
        
    except Exception as e:
        log_error("Erreur profile élève", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/profile/photo', methods=['POST'])
@token_required
@role_required('student')
def upload_student_photo():
    try:
        if 'photo' not in request.files:
            return jsonify({'success': False, 'error': 'Aucun fichier'}), 400
        
        file = request.files['photo']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'Nom de fichier vide'}), 400
        
        import base64
        photo_data = base64.b64encode(file.read()).decode('utf-8')
        photo_url = f"data:image/png;base64,{photo_data}"
        
        user = User.query.get(request.user_id)
        user.profile_pic = photo_url
        db.session.commit()
        
        return jsonify({
            'success': True,
            'photoUrl': photo_url
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/results', methods=['GET'])
@token_required
@role_required('student')
def get_student_results():
    """Récupérer tous les résultats ou filtrés"""
    try:
        user = User.query.get(request.user_id)
        
        year = request.args.get('year')
        subject = request.args.get('subject')
        period = request.args.get('period')
        
        query = Result.query.filter_by(student_id=request.user_id)
        
        if year:
            query = query.filter(Result.date.between(
                datetime(int(year), 1, 1),
                datetime(int(year), 12, 31)
            ))
        
        if subject:
            query = query.filter_by(matiere=subject)
        
        results = query.order_by(Result.date.desc()).all()
        
        results_list = []
        for result in results:
            teacher = User.query.get(result.teacher_id)
            classe = Classe.query.get(result.classe_id)
            
            results_list.append({
                'id': result.id,
                'matiere': result.matiere,
                'note': result.note,
                'enseignant': f"{teacher.prenom} {teacher.nom}" if teacher else "N/A",
                'date': result.date.strftime('%Y-%m-%d'),
                'classe': classe.nom if classe else "N/A",
                'annee': result.date.year
            })
        
        notes = [r.note for r in results if r.note]
        moyenne = sum(notes) / len(notes) if notes else 0
        
        return jsonify({
            'success': True,
            'results': results_list,
            'statistiques': {
                'total': len(results_list),
                'moyenne': round(moyenne, 2),
                'meilleure_note': max(notes) if notes else 0,
                'plus_basse_note': min(notes) if notes else 0
            }
        }), 200
        
    except Exception as e:
        log_error("Erreur résultats élève", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/resources', methods=['GET'])
@token_required
@role_required('student')
def get_student_resources():
    """Récupérer les ressources pédagogiques pour un élève"""
    try:
        user = User.query.get(request.user_id)
        student_profile = Student.query.filter_by(user_id=user.id).first()
        
        if not student_profile or not student_profile.code_classe:
            return jsonify({'success': True, 'resources': []}), 200
        
        # Trouver la classe de l'élève
        classe = Classe.query.filter_by(code=student_profile.code_classe).first()
        if not classe:
            return jsonify({'success': True, 'resources': []}), 200
        
        # Ressources pour la classe de l'élève
        class_resources = Resource.query.filter_by(
            classe_id=classe.id
        ).order_by(Resource.date.desc()).all()
        
        # Ressources générales de l'école (sans classe spécifique)
        school_teachers = User.query.filter_by(
            school_matricule=user.school_matricule,
            role='teacher'
        ).all()
        teacher_ids = [t.id for t in school_teachers]
        
        general_resources = Resource.query.filter(
            Resource.teacher_id.in_(teacher_ids),
            Resource.classe_id.is_(None)
        ).order_by(Resource.date.desc()).all()
        
        # Combiner les ressources
        all_resources = class_resources + general_resources
        
        resources_list = []
        for resource in all_resources:
            teacher = User.query.get(resource.teacher_id)
            classe = Classe.query.get(resource.classe_id) if resource.classe_id else None
            
            resources_list.append({
                'id': resource.id,
                'titre': resource.titre,
                'description': resource.description,
                'fichier_url': resource.fichier_url,
                'date': resource.date.strftime('%Y-%m-%d'),
                'enseignant': f"{teacher.prenom} {teacher.nom}" if teacher else "Inconnu",
                'classe': classe.nom if classe else "Toutes classes",
                'matiere': teacher.teacher_profile.matiere if teacher.teacher_profile else "Inconnue"
            })
        
        return jsonify({
            'success': True,
            'resources': resources_list,
            'count': len(resources_list)
        }), 200
        
    except Exception as e:
        log_error("Erreur récupération ressources élève", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/school', methods=['GET'])
@token_required
def get_student_school():
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if school:
            return jsonify({
                'success': True,
                'nom': school.nom,
                'directeur': school.directeur,
                'adresse': school.adresse,
                'telephone': school.telephone,
                'email': school.email,
                'website': school.website,
                'logo': school.logo,
                'province': school.province,
                'ville': school.ville
            }), 200
        
        return jsonify({
            'success': True,
            'nom': user.nom_ecole or 'École non spécifiée',
            'directeur': 'N/A',
            'adresse': 'N/A',
            'telephone': 'N/A',
            'email': 'N/A',
            'website': 'N/A'
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/exercises', methods=['GET'])
@token_required
@role_required('student')
def get_student_exercises():
    """Liste des exercices et devoirs"""
    try:
        user = User.query.get(request.user_id)
        student = Student.query.filter_by(user_id=user.id).first()
        
        if not student:
            return jsonify({'success': False, 'error': 'Profil étudiant non trouvé'}), 404
        
        # Trouver la classe de l'étudiant
        classe = Classe.query.filter_by(code=student.code_classe).first()
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
        
        exercises = Exercise.query.filter_by(classe_id=classe.id).order_by(Exercise.date_creation.desc()).all()
        
        exercises_list = []
        for exercise in exercises:
            teacher = User.query.get(exercise.teacher_id)
            submission = ExerciseSubmission.query.filter_by(
                exercise_id=exercise.id,
                student_id=user.id
            ).first()
            
            exercises_list.append({
                'id': exercise.id,
                'titre': exercise.titre,
                'description': exercise.description,
                'enseignant': f"{teacher.prenom} {teacher.nom}" if teacher else "N/A",
                'date_creation': exercise.date_creation.strftime('%Y-%m-%d'),
                'date_limite': exercise.date_limite.strftime('%Y-%m-%d') if exercise.date_limite else None,
                'points': exercise.points,
                'fichier_url': exercise.fichier_url,
                'soumission': {
                    'status': submission.status if submission else 'non_soumis',
                    'note': submission.note if submission else None,
                    'date_soumission': submission.date_soumission.strftime('%Y-%m-%d') if submission else None
                }
            })
        
        return jsonify({
            'success': True,
            'exercises': exercises_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/exercises/submit', methods=['POST'])
@token_required
@role_required('student')
def submit_exercise():
    """Soumettre un exercice"""
    try:
        user = User.query.get(request.user_id)
        
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'Aucun fichier'}), 400
        
        file = request.files['file']
        exercise_id = request.form.get('exercise_id')
        
        if not exercise_id:
            return jsonify({'success': False, 'error': 'ID exercice manquant'}), 400
        
        exercise = Exercise.query.get(exercise_id)
        if not exercise:
            return jsonify({'success': False, 'error': 'Exercice non trouvé'}), 404
        
        filename = f"{secrets.token_hex(8)}_{file.filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'submissions', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        file.save(filepath)
        
        submission = ExerciseSubmission.query.filter_by(
            exercise_id=exercise_id,
            student_id=user.id
        ).first()
        
        if submission:
            submission.fichier_url = f"/uploads/submissions/{filename}"
            submission.date_soumission = datetime.now(timezone.utc)
            submission.status = 'soumis'
        else:
            submission = ExerciseSubmission(
                exercise_id=exercise_id,
                student_id=user.id,
                fichier_url=f"/uploads/submissions/{filename}",
                status='soumis'
            )
            db.session.add(submission)
        
        db.session.commit()
        
        # Créer une notification pour l'enseignant
        if exercise.teacher_id:
            create_notification(
                exercise.teacher_id,
                'Nouvelle soumission d\'exercice',
                f"L'élève {user.prenom} {user.nom} a soumis l'exercice: {exercise.titre}",
                'exercice',
                f'/exercises/{exercise_id}/submissions'
            )
        
        return jsonify({
            'success': True,
            'message': 'Exercice soumis avec succès',
            'submission_id': submission.id
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/orientation/fields', methods=['GET'])
@token_required
@role_required('student')
def get_orientation_fields():
    """Récupérer les filières d'orientation disponibles"""
    try:
        fields = OrientationField.query.order_by(OrientationField.nom).all()
        
        fields_list = []
        for field in fields:
            matieres = json.loads(field.matieres_requises) if field.matieres_requises else []
            fields_list.append({
                'id': field.id,
                'nom': field.nom,
                'description': field.description,
                'matieres_requises': matieres,
                'note_minimale': field.note_minimale
            })
        
        return jsonify({
            'success': True,
            'fields': fields_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/orientation/advice', methods=['GET'])
@token_required
@role_required('student')
def get_orientation_advice():
    """Conseils d'orientation basés sur les résultats"""
    try:
        user = User.query.get(request.user_id)
        
        results = Result.query.filter_by(student_id=user.id).all()
        
        if not results:
            return jsonify({
                'success': True,
                'advice': 'Aucun résultat disponible pour donner des conseils d\'orientation.'
            }), 200
        
        notes_par_matiere = {}
        for result in results:
            if result.matiere not in notes_par_matiere:
                notes_par_matiere[result.matiere] = []
            if result.note:
                notes_par_matiere[result.matiere].append(result.note)
        
        moyennes = {}
        for matiere, notes in notes_par_matiere.items():
            if notes:
                moyennes[matiere] = sum(notes) / len(notes)
        
        matieres_fortes = sorted(moyennes.items(), key=lambda x: x[1], reverse=True)[:3]
        
        advice = []
        if moyennes:
            moyenne_generale = sum(moyennes.values()) / len(moyennes)
            
            if moyenne_generale >= 15:
                advice.append("Excellent travail ! Vous avez un excellent niveau académique.")
                advice.append("Considérez les filières scientifiques ou littéraires d'excellence.")
            elif moyenne_generale >= 12:
                advice.append("Bon niveau académique. Continuez vos efforts.")
                advice.append("Les filières générales vous conviendraient bien.")
            elif moyenne_generale >= 10:
                advice.append("Niveau acceptable. Des efforts supplémentaires sont recommandés.")
                advice.append("Les filières techniques pourraient être une bonne option.")
            else:
                advice.append("Des difficultés sont présentes. Un soutien scolaire serait bénéfique.")
                advice.append("Considérez un redoublement ou une orientation vers l'enseignement professionnel.")
        
        if matieres_fortes:
            advice.append(f"Vos matières fortes sont: {', '.join([m[0] for m in matieres_fortes])}")
        
        return jsonify({
            'success': True,
            'advice': advice,
            'moyennes': {k: round(v, 2) for k, v in moyennes.items()},
            'moyenne_generale': round(moyenne_generale, 2) if moyennes else 0
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/orientation/test', methods=['GET'])
@token_required
@role_required('student')
def get_orientation_test():
    """Questions du test d'orientation"""
    try:
        questions = OrientationTest.query.order_by(OrientationTest.id).all()
        
        questions_list = []
        for question in questions:
            reponses = json.loads(question.reponses) if question.reponses else []
            questions_list.append({
                'id': question.id,
                'question': question.question,
                'reponses': reponses,
                'points': question.points
            })
        
        return jsonify({
            'success': True,
            'questions': questions_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/orientation/save', methods=['POST'])
@token_required
@role_required('student')
def save_orientation_results():
    """Sauvegarder les résultats du test d'orientation"""
    try:
        user = User.query.get(request.user_id)
        data = request.get_json()
        
        responses = data.get('responses', [])
        
        OrientationResult.query.filter_by(student_id=user.id).delete()
        
        total_score = 0
        for response in responses:
            test_id = response.get('question_id')
            reponse = response.get('reponse')
            score = response.get('score', 0)
            
            result = OrientationResult(
                student_id=user.id,
                test_id=test_id,
                reponse=reponse,
                score=score
            )
            db.session.add(result)
            
            total_score += score
        
        db.session.commit()
        
        fields = OrientationField.query.all()
        suggestions = []
        
        for field in fields:
            suggestions.append({
                'id': field.id,
                'nom': field.nom,
                'score': total_score,
                'compatibilite': min(100, (total_score / 50) * 100)
            })
        
        suggestions.sort(key=lambda x: x['compatibilite'], reverse=True)
        
        return jsonify({
            'success': True,
            'message': 'Résultats sauvegardés',
            'total_score': total_score,
            'suggestions': suggestions[:5]
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/notifications', methods=['GET'])
@token_required
def get_student_notifications():
    """Liste des notifications"""
    try:
        user = User.query.get(request.user_id)
        
        notifications = Notification.query.filter_by(
            user_id=user.id
        ).order_by(Notification.date.desc()).all()
        
        notifications_list = []
        for notification in notifications:
            notifications_list.append({
                'id': notification.id,
                'titre': notification.titre,
                'message': notification.message,
                'type': notification.type_notification,
                'date': notification.date.strftime('%Y-%m-%d %H:%M'),
                'lue': notification.lue,
                'url_action': notification.url_action
            })
        
        return jsonify({
            'success': True,
            'notifications': notifications_list,
            'unread_count': sum(1 for n in notifications if not n.lue)
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/notifications/<int:notification_id>/read', methods=['POST'])
@token_required
def mark_notification_read(notification_id):
    """Marquer une notification comme lue"""
    try:
        notification = Notification.query.get(notification_id)
        
        if not notification:
            return jsonify({'success': False, 'error': 'Notification non trouvée'}), 404
        
        if notification.user_id != request.user_id:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        notification.lue = True
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Notification marquée comme lue'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/notifications/<int:notification_id>', methods=['DELETE'])
@token_required
def delete_notification(notification_id):
    """Supprimer une notification"""
    try:
        notification = Notification.query.get(notification_id)
        
        if not notification:
            return jsonify({'success': False, 'error': 'Notification non trouvée'}), 404
        
        if notification.user_id != request.user_id:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        db.session.delete(notification)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Notification supprimée'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/student/documents', methods=['GET'])
@token_required
@role_required('student')
def get_student_documents():
    """Liste des documents de l'élève"""
    try:
        user = User.query.get(request.user_id)
        
        documents = Document.query.filter_by(
            student_id=user.id
        ).order_by(Document.date_creation.desc()).all()
        
        documents_list = []
        for document in documents:
            documents_list.append({
                'id': document.id,
                'titre': document.titre,
                'description': document.description,
                'type': document.type_document,
                'date_creation': document.date_creation.strftime('%Y-%m-%d'),
                'fichier_url': document.fichier_url
            })
        
        return jsonify({
            'success': True,
            'documents': documents_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES ENSEIGNANTS ====================
@app.route('/api/teacher/profile', methods=['GET'])
@token_required
@role_required('teacher')
def get_teacher_profile():
    try:
        user = User.query.get(request.user_id)
        teacher = Teacher.query.filter_by(user_id=user.id).first()
        
        response_data = user.to_dict()
        if teacher:
            classes_list = json.loads(teacher.classes) if teacher.classes else []
            response_data.update({
                'matiere': teacher.matiere,
                'classes': classes_list,
                'telephone': user.contact_info,
                'email': user.contact_info,
                'photo': user.profile_pic or '/images/default-profile.png'
            })
        
        return jsonify({
            'success': True,
            **response_data
        }), 200
        
    except Exception as e:
        log_error("Erreur profile enseignant", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/classes', methods=['GET'])
@token_required
@role_required('teacher')
def get_teacher_classes():
    try:
        teacher = Teacher.query.filter_by(user_id=request.user_id).first()
        
        if not teacher:
            return jsonify({'success': True, 'classes': []}), 200
        
        classes_codes = json.loads(teacher.classes) if teacher.classes else []
        
        classes_list = []
        for code in classes_codes:
            classe = Classe.query.filter_by(code=code).first()
            if classe:
                student_count = Student.query.filter_by(code_classe=code).count()
                classes_list.append({
                    'id': classe.id,
                    'code': classe.code,
                    'name': classe.nom,
                    'studentCount': student_count
                })
        
        return jsonify({
            'success': True,
            'classes': classes_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/classes/<int:class_id>/students', methods=['GET'])
@token_required
@role_required('teacher')
def get_class_students(class_id):
    try:
        classe = Classe.query.get(class_id)
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
        
        students = Student.query.filter_by(code_classe=classe.code).all()
        
        students_list = []
        for student in students:
            user = User.query.get(student.user_id)
            if user:
                result = Result.query.filter_by(
                    student_id=user.id,
                    classe_id=class_id
                ).first()
                
                students_list.append({
                    'id': user.id,
                    'nom': user.nom,
                    'prenom': user.prenom,
                    'note': result.note if result else None
                })
        
        return jsonify({
            'success': True,
            'students': students_list,
            'classInfo': {
                'id': classe.id,
                'code': classe.code,
                'nom': classe.nom
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/students/<int:student_id>/grades', methods=['POST'])
@token_required
@role_required('teacher')
def save_student_grade(student_id):
    try:
        data = request.get_json()
        note = data.get('note')
        class_id = data.get('classId')
        
        if note and (float(note) < 0 or float(note) > 20):
            return jsonify({'success': False, 'error': 'Note invalide'}), 400
        
        teacher = Teacher.query.filter_by(user_id=request.user_id).first()
        if not teacher:
            return jsonify({'success': False, 'error': 'Enseignant non trouvé'}), 404
        
        result = Result.query.filter_by(
            student_id=student_id,
            teacher_id=request.user_id,  # CHANGÉ: teacher_id au lieu de enseignant_id
            classe_id=class_id
        ).first()
        
        if result:
            result.note = float(note) if note else None
        else:
            result = Result(
                student_id=student_id,
                matiere=teacher.matiere,
                note=float(note) if note else None,
                teacher_id=request.user_id,  # CHANGÉ: teacher_id au lieu de enseignant_id
                classe_id=class_id
            )
            db.session.add(result)
        
        db.session.commit()
        
        # Créer une notification pour l'élève
        student = User.query.get(student_id)
        if student:
            create_notification(
                student_id,
                'Nouvelle note',
                f"Vous avez reçu une note en {teacher.matiere}: {note}/20",
                'note',
                f'/results'
            )
        
        return jsonify({
            'success': True,
            'message': 'Note enregistrée'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/resources', methods=['GET'])
@token_required
@role_required('teacher')
def get_teacher_resources():
    try:
        resources = Resource.query.filter_by(teacher_id=request.user_id).all()
        
        resources_list = []
        for resource in resources:
            classe = Classe.query.get(resource.classe_id) if resource.classe_id else None
            resources_list.append({
                'id': resource.id,
                'title': resource.titre,
                'date': resource.date.strftime('%Y-%m-%d'),
                'classe': classe.nom if classe else 'Toutes classes'
            })
        
        return jsonify({
            'success': True,
            'resources': resources_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES COMMUNICATION ====================

@app.route('/api/announcements', methods=['GET'])
@token_required
def get_announcements():
    """Récupérer toutes les annonces"""
    try:
        user = User.query.get(request.user_id)
        
        # Récupérer les annonces en fonction du rôle
        if user.role == 'student':
            student_profile = Student.query.filter_by(user_id=user.id).first()
            classe_id = student_profile.classe_id if student_profile else None
            
            announcements = Announcement.query.filter(
                (Announcement.target == 'all') | 
                (Announcement.target == 'students') |
                ((Announcement.target == 'class') & (Announcement.classe_id == classe_id))
            ).filter_by(is_active=True).order_by(Announcement.date.desc()).all()
        elif user.role == 'teacher':
            announcements = Announcement.query.filter(
                (Announcement.target == 'all') | 
                (Announcement.target == 'teachers')
            ).filter_by(is_active=True).order_by(Announcement.date.desc()).all()
        else:
            announcements = Announcement.query.filter_by(is_active=True).order_by(
                Announcement.date.desc()
            ).all()
        
        announcements_list = []
        for ann in announcements:
            author = User.query.get(ann.author_id)
            announcements_list.append({
                'id': ann.id,
                'titre': ann.titre,
                'contenu': ann.contenu,
                'date': ann.date.strftime('%d/%m/%Y %H:%M'),
                'auteur_nom': f"{author.prenom} {author.nom}" if author else 'Admin',
                'target': ann.target,
                'priority': ann.priority
            })
        
        return jsonify({
            'success': True,
            'announcements': announcements_list,
            'count': len(announcements_list)
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notifications/all', methods=['GET'])
@token_required
def get_notifications():
    """Récupérer les notifications de l'utilisateur"""
    try:
        user = User.query.get(request.user_id)
        
        notifications = Notification.query.filter_by(
            user_id=user.id
        ).order_by(Notification.date.desc()).limit(20).all()
        
        notifications_list = []
        for notif in notifications:
            notifications_list.append({
                'id': notif.id,
                'title': notif.titre,
                'message': notif.message,
                'date': notif.date.strftime('%d/%m/%Y %H:%M'),
                'type': notif.type_notification,
                'is_read': notif.lue,
                'link': notif.url_action
            })
            
            # Marquer comme lue
            if not notif.lue:
                notif.lue = True
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'notifications': notifications_list,
            'unread_count': Notification.query.filter_by(
                user_id=user.id,
                lue=False
            ).count()
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/messages', methods=['GET'])
@token_required
def get_messages():
    """Récupérer les messages de l'utilisateur"""
    try:
        user = User.query.get(request.user_id)
        
        # Récupérer les messages reçus
        received_messages = Message.query.filter_by(
            recipient_id=user.id,
            is_active=True
        ).order_by(Message.created_at.desc()).all()
        
        # Récupérer les messages envoyés
        sent_messages = Message.query.filter_by(
            sender_id=user.id,
            is_active=True
        ).order_by(Message.created_at.desc()).all()
        
        messages_list = []
        
        # Messages reçus
        for msg in received_messages:
            sender = User.query.get(msg.sender_id)
            messages_list.append({
                'id': msg.id,
                'sender_id': msg.sender_id,
                'sender_name': f"{sender.prenom} {sender.nom}" if sender else 'Inconnu',
                'recipient_id': msg.recipient_id,
                'subject': msg.subject,
                'content': msg.content,
                'date': msg.created_at.strftime('%d/%m/%Y %H:%M'),
                'is_read': msg.is_read,
                'direction': 'incoming'
            })
            
            # Marquer comme lue
            if not msg.is_read:
                msg.is_read = True
        
        # Messages envoyés
        for msg in sent_messages:
            recipient = User.query.get(msg.recipient_id)
            messages_list.append({
                'id': msg.id,
                'sender_id': msg.sender_id,
                'recipient_id': msg.recipient_id,
                'recipient_name': f"{recipient.prenom} {recipient.nom}" if recipient else 'Inconnu',
                'subject': msg.subject,
                'content': msg.content,
                'date': msg.created_at.strftime('%d/%m/%Y %H:%M'),
                'is_read': msg.is_read,
                'direction': 'outgoing'
            })
        
        # Trier par date
        messages_list.sort(key=lambda x: x['date'], reverse=True)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'messages': messages_list,
            'count': len(messages_list)
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES MANQUANTES POUR LES MESSAGES ====================

@app.route('/api/teacher/profile', methods=['PUT'])
@token_required
@role_required('teacher')
def update_teacher_profile():
    """Mettre à jour le profil enseignant"""
    try:
        user = User.query.get(request.user_id)
        data = request.get_json()
        
        if 'contact_info' in data:
            user.contact_info = data['contact_info']
        if 'matiere' in data:
            teacher = Teacher.query.filter_by(user_id=user.id).first()
            if teacher:
                teacher.matiere = data['matiere']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Profil mis à jour avec succès',
            'user': user.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/statistics', methods=['GET'])
@token_required
@role_required('teacher')
def get_teacher_statistics():
    """Obtenir les statistiques de l'enseignant"""
    try:
        user = User.query.get(request.user_id)
        teacher = Teacher.query.filter_by(user_id=user.id).first()
        
        if not teacher:
            return jsonify({'success': True, 'summary': {}})
        
        classes_list = json.loads(teacher.classes) if teacher.classes else []
        
        summary = {
            'total_classes': len(classes_list),
            'total_students': 0,
            'total_resources': 0,
            'total_exercises': 0,
            'average_grades': {}
        }
        
        # Compter les élèves
        for class_code in classes_list:
            student_count = Student.query.filter_by(code_classe=class_code).count()
            summary['total_students'] += student_count
        
        # Compter les ressources
        summary['total_resources'] = Resource.query.filter_by(teacher_id=user.id).count()
        
        # Compter les exercices
        summary['total_exercises'] = Exercise.query.filter_by(teacher_id=user.id).count()
        
        # Calculer les moyennes par classe
        for class_code in classes_list:
            classe = Classe.query.filter_by(code=class_code).first()
            if classe:
                results = Result.query.filter_by(classe_id=classe.id).all()
                notes = [r.note for r in results if r.note is not None]
                
                if notes:
                    moyenne = sum(notes) / len(notes)
                    summary['average_grades'][class_code] = {
                        'average': round(moyenne, 2),
                        'count': len(notes),
                        'class_name': classe.nom
                    }
        
        return jsonify({
            'success': True,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/exercises/create', methods=['POST'])
@token_required
@role_required('teacher')
def create_exercise_teacher():
    """Créer un exercice (pour enseignant)"""
    try:
        user = User.query.get(request.user_id)
        data = request.get_json()
        
        required_fields = ['titre', 'description', 'classe_id']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'error': f'Champ requis: {field}'}), 400
        
        # Vérifier que l'enseignant a accès à cette classe
        teacher = Teacher.query.filter_by(user_id=user.id).first()
        if teacher and teacher.classes:
            classes_list = json.loads(teacher.classes)
            classe = Classe.query.get(data.get('classe_id'))
            if classe and classe.code not in classes_list:
                return jsonify({'success': False, 'error': 'Accès refusé à cette classe'}), 403
        
        exercise = Exercise(
            titre=data.get('titre'),
            description=data.get('description'),
            teacher_id=user.id,
            classe_id=data.get('classe_id'),
            points=data.get('points', 10)
        )
        
        if data.get('date_limite'):
            try:
                exercise.date_limite = datetime.strptime(data.get('date_limite'), '%Y-%m-%d')
            except:
                pass
        
        db.session.add(exercise)
        db.session.flush()
        
        # Notifier les élèves
        classe = Classe.query.get(exercise.classe_id)
        if classe:
            students = Student.query.filter_by(code_classe=classe.code).all()
            for student in students:
                create_notification(
                    student.user_id,
                    'Nouvel exercice',
                    f"Un nouvel exercice a été publié: {exercise.titre}",
                    'exercice',
                    f'/exercises/{exercise.id}'
                )
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Exercice créé avec succès',
            'exercise_id': exercise.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/exercises/<int:exercise_id>', methods=['DELETE'])
@token_required
@role_required('teacher')
def delete_teacher_exercise(exercise_id):
    """Supprimer un exercice"""
    try:
        exercise = Exercise.query.get(exercise_id)
        
        if not exercise:
            return jsonify({'success': False, 'error': 'Exercice non trouvé'}), 404
        
        # Vérifier que l'enseignant est propriétaire
        if exercise.teacher_id != request.user_id:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        db.session.delete(exercise)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Exercice supprimé avec succès'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/messages/send', methods=['POST'])
@token_required
@role_required('teacher')
def send_teacher_message():
    """Envoyer un message (pour enseignant)"""
    try:
        user = User.query.get(request.user_id)
        data = request.get_json()
        
        recipient_type = data.get('recipient_type')
        recipient_id = data.get('recipient_id')
        subject = data.get('subject')
        content = data.get('content')
        
        if not all([recipient_type, recipient_id, subject, content]):
            return jsonify({'success': False, 'error': 'Tous les champs sont requis'}), 400
        
        # Déterminer le destinataire selon le type
        if recipient_type == 'admin':
            # Trouver l'admin de l'école
            admin = User.query.filter_by(
                role='school_admin',
                school_matricule=user.school_matricule
            ).first()
            if admin:
                recipient_id = admin.id
            else:
                return jsonify({'success': False, 'error': 'Administrateur non trouvé'}), 404
        
        elif recipient_type == 'classe':
            # Envoyer à tous les élèves de la classe
            classe = Classe.query.get(recipient_id)
            if not classe:
                return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
            
            students = Student.query.filter_by(code_classe=classe.code).all()
            for student in students:
                message = Message(
                    sender_id=user.id,
                    recipient_id=student.user_id,
                    subject=subject,
                    content=content
                )
                db.session.add(message)
            
            db.session.commit()
            return jsonify({
                'success': True,
                'message': f'Message envoyé à {len(students)} élève(s)'
            }), 200
        
        elif recipient_type == 'eleve':
            # Vérifier que l'élève existe
            recipient = User.query.get(recipient_id)
            if not recipient or recipient.role != 'student':
                return jsonify({'success': False, 'error': 'Élève non trouvé'}), 404
        
        # Envoyer le message
        message = Message(
            sender_id=user.id,
            recipient_id=recipient_id,
            subject=subject,
            content=content
        )
        
        db.session.add(message)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Message envoyé avec succès'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/messages/recipients', methods=['GET'])
@token_required
@role_required('teacher')
def get_message_recipients():
    """Obtenir la liste des destinataires possibles"""
    try:
        user = User.query.get(request.user_id)
        
        recipients = {
            'classes': [],
            'students': [],
            'admins': []
        }
        
        # Classes de l'enseignant
        teacher = Teacher.query.filter_by(user_id=user.id).first()
        if teacher and teacher.classes:
            classes_list = json.loads(teacher.classes)
            for class_code in classes_list:
                classe = Classe.query.filter_by(code=class_code).first()
                if classe:
                    recipients['classes'].append({
                        'id': classe.id,
                        'name': classe.nom,
                        'code': classe.code
                    })
        
        # Élèves des classes
        for classe_info in recipients['classes']:
            students = Student.query.filter_by(code_classe=classe_info['code']).all()
            for student in students:
                student_user = User.query.get(student.user_id)
                if student_user:
                    recipients['students'].append({
                        'id': student_user.id,
                        'name': f"{student_user.prenom} {student_user.nom}",
                        'classe': classe_info['name']
                    })
        
        # Administrateur de l'école
        admin = User.query.filter_by(
            role='school_admin',
            school_matricule=user.school_matricule
        ).first()
        if admin:
            recipients['admins'].append({
                'id': admin.id,
                'name': f"{admin.prenom} {admin.nom}",
                'role': 'Administrateur'
            })
        
        return jsonify({
            'success': True,
            'recipients': recipients
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES POUR LE SUPPORT ====================

@app.route('/api/support/contact', methods=['POST'])
@token_required
def contact_support():
    """Contacter le support"""
    try:
        user = User.query.get(request.user_id)
        data = request.get_json()
        
        sujet = data.get('sujet')
        message = data.get('message')
        
        if not sujet or not message:
            return jsonify({'success': False, 'error': 'Sujet et message requis'}), 400
        
        support_msg = SupportMessage(
            expediteur=f"{user.prenom} {user.nom}",
            email=user.contact_info,
            sujet=sujet,
            message=message,
            user_id=user.id
        )
        
        db.session.add(support_msg)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Message envoyé au support',
            'ticket_id': support_msg.id
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/support/requests/teacher', methods=['GET'])
@token_required
@role_required('teacher')
def get_teacher_support_requests():
    """Obtenir les demandes de support de l'enseignant"""
    try:
        user = User.query.get(request.user_id)
        
        requests = SupportMessage.query.filter_by(
            user_id=user.id
        ).order_by(SupportMessage.date.desc()).all()
        
        requests_list = []
        for req in requests:
            requests_list.append({
                'id': req.id,
                'sujet': req.sujet,
                'message': req.message,
                'date': req.date.strftime('%Y-%m-%d %H:%M'),
                'lu': req.lu,
                'repondu': req.repondu
            })
        
        return jsonify({
            'success': True,
            'requests': requests_list
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES POUR LES PARAMÈTRES ====================

@app.route('/api/user/settings/notifications', methods=['POST'])
@token_required
def update_notification_settings():
    """Mettre à jour les paramètres de notifications"""
    try:
        user = User.query.get(request.user_id)
        data = request.get_json()
        
        if 'email_notifications' in data:
            # Stocker dans localStorage côté frontend
            pass
        
        if 'push_notifications' in data:
            # Stocker dans localStorage côté frontend
            pass
        
        return jsonify({
            'success': True,
            'message': 'Paramètres mis à jour'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/messages/send', methods=['POST'])
@token_required
def send_message():
    """Envoyer un message"""
    try:
        user = User.query.get(request.user_id)
        data = request.get_json()
        
        recipient_id = data.get('recipient_id')
        subject = data.get('subject')
        content = data.get('content')
        
        if not all([recipient_id, subject, content]):
            return jsonify({'success': False, 'error': 'Tous les champs sont requis'}), 400
        
        # Vérifier que le destinataire existe
        recipient = User.query.get(recipient_id)
        if not recipient:
            return jsonify({'success': False, 'error': 'Destinataire non trouvé'}), 404
        
        # Créer le message
        message = Message(
            sender_id=user.id,
            recipient_id=recipient_id,
            subject=subject,
            content=content,
            is_read=False,
            is_active=True
        )
        
        # Créer une notification pour le destinataire
        notification = Notification(
            user_id=recipient_id,
            titre='Nouveau message',
            message=f"Vous avez reçu un message de {user.prenom} {user.nom}",
            type_notification='message',
            url_action=f'/messages/{message.id}',
            lue=False
        )
        
        db.session.add(message)
        db.session.add(notification)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Message envoyé avec succès',
            'message_id': message.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Fonction d'envoi d'email (exemple avec Flask-Mail)
def send_email_to_user(to_email, subject, message, from_email):
    """Envoyer un email à un utilisateur"""
    # Cette fonction nécessiterait la configuration de Flask-Mail
    # Pour l'instant, nous allons simplement simuler l'envoi
    print(f"📧 Email envoyé à {to_email}: {subject}")
    print(f"Message: {message[:100]}...")
    return True

@app.route('/api/utils/send-email-bulk', methods=['POST'])
@token_required
def send_email():
    """Envoyer un email à un groupe d'utilisateurs"""
    try:
        user = User.query.get(request.user_id)
        data = request.get_json()
        
        subject = data.get('subject')
        message_content = data.get('message')
        recipient_type = data.get('recipient_type')  # 'all', 'students', 'teachers', 'class'
        class_id = data.get('class_id')
        
        if not all([subject, message_content, recipient_type]):
            return jsonify({'success': False, 'error': 'Champs requis manquants'}), 400
        
        # Déterminer les destinataires
        recipients = []
        
        if recipient_type == 'all':
            # Tous les utilisateurs de l'école
            recipients = User.query.filter_by(
                school_matricule=user.school_matricule,
                is_active=True
            ).all()
        elif recipient_type == 'students':
            # Tous les élèves
            recipients = User.query.filter_by(
                role='student',
                school_matricule=user.school_matricule,
                is_active=True
            ).all()
        elif recipient_type == 'teachers':
            # Tous les enseignants
            recipients = User.query.filter_by(
                role='teacher',
                school_matricule=user.school_matricule,
                is_active=True
            ).all()
        elif recipient_type == 'class' and class_id:
            # Une classe spécifique
            classe = Classe.query.get(class_id)
            if classe:
                students = Student.query.filter_by(code_classe=classe.code).all()
                recipients = [User.query.get(s.user_id) for s in students if s.user_id]
        else:
            return jsonify({'success': False, 'error': 'Type de destinataire invalide'}), 400
        
        notification_count = 0
        
        # Créer des notifications pour chaque destinataire
        for recipient in recipients:
            if recipient.id == user.id:
                continue  # Ne pas s'envoyer à soi-même
                
            notification = Notification(
                user_id=recipient.id,
                titre=f"Message: {subject}",
                message=f"De {user.prenom} {user.nom}: {message_content[:100]}...",
                type_notification='email',
                url_action='#',
                lue=False
            )
            
            db.session.add(notification)
            notification_count += 1
            
            # Si l'utilisateur a un email, envoyer un vrai email
            if recipient.contact_info and '@' in recipient.contact_info:
                try:
                    send_email_to_user(
                        recipient.contact_info,
                        subject,
                        message_content,
                        user.contact_info
                    )
                except Exception as e:
                    print(f"Erreur envoi email: {e}")
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Message envoyé à {notification_count} utilisateur(s)',
            'notification_count': notification_count
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/exercises', methods=['GET'])
@token_required
@role_required('teacher')
def get_teacher_exercises():
    """Liste des exercices créés par l'enseignant"""
    try:
        user = User.query.get(request.user_id)
        
        exercises = Exercise.query.filter_by(
            teacher_id=user.id
        ).order_by(Exercise.date_creation.desc()).all()
        
        exercises_list = []
        for exercise in exercises:
            classe = Classe.query.get(exercise.classe_id) if exercise.classe_id else None
            
            # Compter les soumissions
            submissions = ExerciseSubmission.query.filter_by(
                exercise_id=exercise.id
            ).count()
            
            exercises_list.append({
                'id': exercise.id,
                'titre': exercise.titre,
                'description': exercise.description,
                'date_creation': exercise.date_creation.strftime('%Y-%m-%d'),
                'date_limite': exercise.date_limite.strftime('%Y-%m-%d') if exercise.date_limite else None,
                'points': exercise.points,
                'classe': classe.nom if classe else "Toutes classes",
                'submissions_count': submissions
            })
        
        return jsonify({
            'success': True,
            'exercises': exercises_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/exercises/<int:exercise_id>/submissions', methods=['GET'])
@token_required
@role_required('teacher')
def get_exercise_submissions(exercise_id):
    """Récupérer les soumissions d'un exercice"""
    try:
        exercise = Exercise.query.get(exercise_id)
        if not exercise:
            return jsonify({'success': False, 'error': 'Exercice non trouvé'}), 404
        
        # Vérifier que l'enseignant est propriétaire de l'exercice
        if exercise.teacher_id != request.user_id:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        submissions = ExerciseSubmission.query.filter_by(
            exercise_id=exercise_id
        ).all()
        
        submissions_list = []
        for submission in submissions:
            student = User.query.get(submission.student_id)
            if student:
                submissions_list.append({
                    'id': submission.id,
                    'student_id': student.id,
                    'student_nom': f"{student.prenom} {student.nom}",
                    'date_soumission': submission.date_soumission.strftime('%Y-%m-%d %H:%M'),
                    'fichier_url': submission.fichier_url,
                    'note': submission.note,
                    'status': submission.status,
                    'commentaire': submission.commentaire
                })
        
        return jsonify({
            'success': True,
            'submissions': submissions_list,
            'exercise': {
                'id': exercise.id,
                'titre': exercise.titre,
                'total_submissions': len(submissions_list)
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/profile/photo', methods=['POST'])
@token_required
@role_required('teacher')
def upload_teacher_photo():
    try:
        if 'photo' not in request.files:
            return jsonify({'success': False, 'error': 'Aucun fichier'}), 400
        
        file = request.files['photo']
        
        import base64
        photo_data = base64.b64encode(file.read()).decode('utf-8')
        photo_url = f"data:image/png;base64,{photo_data}"
        
        user = User.query.get(request.user_id)
        user.profile_pic = photo_url
        db.session.commit()
        
        return jsonify({
            'success': True,
            'photoUrl': photo_url
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES ENSEIGNANT MANQUANTES ====================

@app.route('/api/teacher/statistics/export', methods=['GET'])
@token_required
@role_required('teacher')
def export_teacher_statistics():
    """Exporter les statistiques de l'enseignant en CSV"""
    try:
        user = User.query.get(request.user_id)
        
        # Récupérer les classes de l'enseignant
        teacher = Teacher.query.filter_by(user_id=user.id).first()
        if not teacher or not teacher.classes:
            return jsonify({'success': False, 'error': 'Aucune classe assignée'}), 404
        
        classes_list = json.loads(teacher.classes) if teacher.classes else []
        
        # Préparer les données CSV
        csv_data = "Classe,Élèves,Notes Moyennes,Taux de Réussite\n"
        
        for class_code in classes_list:
            classe = Classe.query.filter_by(code=class_code).first()
            if classe:
                # Compter les élèves
                student_count = Student.query.filter_by(code_classe=class_code).count()
                
                # Calculer les statistiques des notes
                results = Result.query.filter_by(classe_id=classe.id).all()
                notes = [r.note for r in results if r.note is not None]
                
                if notes:
                    moyenne = sum(notes) / len(notes)
                    taux_reussite = (sum(1 for n in notes if n >= 10) / len(notes)) * 100
                else:
                    moyenne = 0
                    taux_reussite = 0
                
                csv_data += f'"{classe.nom}",{student_count},{moyenne:.2f},{taux_reussite:.2f}%\n'
        
        # Créer le fichier CSV temporaire
        filename = f'statistiques_enseignant_{user.id}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(csv_data)
        
        return send_file(filepath, as_attachment=True, download_name=f'statistiques_{user.nom}.csv')
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/resources/<int:resource_id>', methods=['DELETE'])
@token_required
@role_required('teacher')
def delete_teacher_resource(resource_id):
    """Supprimer une ressource pédagogique"""
    try:
        resource = Resource.query.get(resource_id)
        
        if not resource:
            return jsonify({'success': False, 'error': 'Ressource non trouvée'}), 404
        
        # Vérifier que l'enseignant est propriétaire de la ressource
        if resource.teacher_id != request.user_id:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        db.session.delete(resource)
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': 'Ressource supprimée avec succès'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/teacher/exercises/<int:exercise_id>/grade', methods=['POST'])
@token_required
@role_required('teacher')
def grade_exercise_submission(exercise_id):
    """Noter une soumission d'exercice"""
    try:
        data = request.get_json()
        submission_id = data.get('submission_id')
        note = data.get('note')
        commentaire = data.get('commentaire', '')
        
        if not submission_id or note is None:
            return jsonify({'success': False, 'error': 'Données manquantes'}), 400
        
        # Vérifier que l'exercice appartient à l'enseignant
        exercise = Exercise.query.get(exercise_id)
        if not exercise:
            return jsonify({'success': False, 'error': 'Exercice non trouvé'}), 404
        
        if exercise.teacher_id != request.user_id:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        # Trouver la soumission
        submission = ExerciseSubmission.query.get(submission_id)
        if not submission:
            return jsonify({'success': False, 'error': 'Soumission non trouvée'}), 404
        
        if submission.exercise_id != exercise_id:
            return jsonify({'success': False, 'error': 'Soumission invalide'}), 400
        
        # Mettre à jour la note
        submission.note = float(note)
        submission.commentaire = commentaire
        submission.status = 'corrigé'
        
        # Créer une notification pour l'élève
        student = User.query.get(submission.student_id)
        if student:
            create_notification(
                student.id,
                'Exercice corrigé',
                f'Votre exercice "{exercise.titre}" a été corrigé. Note: {note}/20',
                'exercice',
                f'/exercises/{exercise_id}'
            )
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Note enregistrée avec succès'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES UTILISATEUR MANQUANTES ====================

@app.route('/api/user/delete-account', methods=['DELETE'])
@token_required
def delete_user_account():
    """Désactiver le compte utilisateur"""
    try:
        user = User.query.get(request.user_id)
        
        # Désactiver le compte plutôt que supprimer
        user.is_active = False
        user.contact_info = f"desactive_{user.contact_info}"
        
        # Supprimer les données sensibles
        user.profile_pic = None
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Compte désactivé avec succès'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/user/update', methods=['PUT'])
@token_required
def update_user_profile():
    """Mettre à jour le profil utilisateur"""
    try:
        data = request.get_json()
        user = User.query.get(request.user_id)
        
        if not user:
            return jsonify({'success': False, 'error': 'Utilisateur non trouvé'}), 404
        
        # Mettre à jour les champs autorisés
        if 'contact_info' in data:
            user.contact_info = data['contact_info']
        
        if 'adresse' in data:
            user.adresse = data['adresse']
        
        if 'language' in data and data['language'] in ['fr', 'en', 'ln', 'sw']:
            user.language = data['language']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Profil mis à jour avec succès',
            'user': user.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/user/change-password', methods=['POST'])
@token_required
def change_user_password():
    """Changer le mot de passe de l'utilisateur"""
    try:
        data = request.get_json()
        current_password = data.get('currentPassword')
        new_password = data.get('newPassword')
        confirm_password = data.get('confirmPassword')
        
        if not all([current_password, new_password, confirm_password]):
            return jsonify({'success': False, 'error': 'Données manquantes'}), 400
        
        if new_password != confirm_password:
            return jsonify({'success': False, 'error': 'Les mots de passe ne correspondent pas'}), 400
        
        if len(new_password) < 6:
            return jsonify({'success': False, 'error': 'Le mot de passe doit contenir au moins 6 caractères'}), 400
        
        user = User.query.get(request.user_id)
        
        if not user.check_password(current_password):
            return jsonify({'success': False, 'error': 'Mot de passe actuel incorrect'}), 401
        
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Mot de passe changé avec succès'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES RESSOURCES MANQUANTES ====================

@app.route('/api/teacher/resources/upload', methods=['POST'])
@token_required
@role_required('teacher')
def upload_teacher_resource():
    """Télécharger une ressource pédagogique avec fichier"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'Aucun fichier'}), 400
        
        file = request.files['file']
        titre = request.form.get('titre')
        description = request.form.get('description', '')
        classe_id = request.form.get('classe_id')
        
        if not titre or not file.filename:
            return jsonify({'success': False, 'error': 'Titre et fichier requis'}), 400
        
        # Vérifier le type de fichier (PDF uniquement)
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'success': False, 'error': 'Seuls les fichiers PDF sont acceptés'}), 400
        
        # Vérifier la taille (max 10MB)
        file_data = file.read()
        if len(file_data) > 10 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'Fichier trop volumineux (max 10MB)'}), 400
        
        # Réinitialiser le pointeur
        file.seek(0)
        
        # Sauvegarder le fichier
        filename = f"resource_{secrets.token_hex(8)}_{file.filename}"
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], 'resources')
        os.makedirs(upload_path, exist_ok=True)
        filepath = os.path.join(upload_path, filename)
        file.save(filepath)
        
        # Créer l'enregistrement en base de données
        resource = Resource(
            titre=titre,
            description=description,
            fichier_url=f'/uploads/resources/{filename}',
            teacher_id=request.user_id,
            classe_id=int(classe_id) if classe_id else None
        )
        
        db.session.add(resource)
        db.session.flush()
        
        # Créer des notifications pour les élèves concernés
        if resource.classe_id:
            classe = Classe.query.get(resource.classe_id)
            if classe:
                students = Student.query.filter_by(code_classe=classe.code).all()
                for student in students:
                    create_notification(
                        student.user_id,
                        'Nouvelle ressource disponible',
                        f"Une nouvelle ressource a été publiée: {titre}",
                        'ressource',
                        f'/resources/{resource.id}'
                    )
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Ressource publiée avec succès',
            'resource_id': resource.id,
            'file_url': resource.fichier_url
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES CALENDRIER MANQUANTES ====================

@app.route('/api/calendar', methods=['GET'])
@token_required
def get_calendar():
    """Récupérer le calendrier scolaire (alias pour /api/calendar/visible)"""
    try:
        user = User.query.get(request.user_id)
        
        if user.role == 'super_admin':
            # Super admin voit tous les événements
            events = CalendarEvent.query.order_by(CalendarEvent.date).all()
        elif user.role in ['school_admin', 'teacher', 'student']:
            # Autres rôles voient les événements de leur école
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if school:
                events = CalendarEvent.query.filter_by(
                    school_id=school.id
                ).order_by(CalendarEvent.date).all()
            else:
                events = []
        else:
            return jsonify({'success': False, 'error': 'Rôle non autorisé'}), 403
        
        events_list = []
        for event in events:
            events_list.append({
                'id': event.id,
                'title': event.titre,
                'date': event.date.strftime('%Y-%m-%d'),
                'type': event.type_evenement
            })
        
        return jsonify({
            'success': True,
            'events': events_list,
            'count': len(events_list)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES SUPPORT MANQUANTES ====================

@app.route('/api/support/tickets', methods=['GET'])
@token_required
def get_user_support_tickets():
    """Récupérer les tickets de support de l'utilisateur"""
    try:
        user = User.query.get(request.user_id)
        
        tickets = SupportMessage.query.filter_by(
            user_id=user.id
        ).order_by(SupportMessage.date.desc()).all()
        
        tickets_list = []
        for ticket in tickets:
            tickets_list.append({
                'id': ticket.id,
                'subject': ticket.sujet,
                'message': ticket.message,
                'date': ticket.date.strftime('%Y-%m-%d %H:%M'),
                'read': ticket.lu,
                'replied': ticket.repondu
            })
        
        return jsonify({
            'success': True,
            'tickets': tickets_list,
            'count': len(tickets_list)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES STATISTIQUES MANQUANTES ====================

@app.route('/api/teacher/statistics/summary', methods=['GET'])
@token_required
@role_required('teacher')
def get_teacher_statistics_summary():
    """Récupérer un résumé des statistiques de l'enseignant"""
    try:
        user = User.query.get(request.user_id)
        teacher = Teacher.query.filter_by(user_id=user.id).first()
        
        if not teacher:
            return jsonify({'success': True, 'summary': {}})
        
        classes_list = json.loads(teacher.classes) if teacher.classes else []
        
        summary = {
            'total_classes': len(classes_list),
            'total_students': 0,
            'total_resources': 0,
            'total_exercises': 0,
            'average_grades': {}
        }
        
        # Compter les élèves
        for class_code in classes_list:
            student_count = Student.query.filter_by(code_classe=class_code).count()
            summary['total_students'] += student_count
        
        # Compter les ressources
        summary['total_resources'] = Resource.query.filter_by(teacher_id=user.id).count()
        
        # Compter les exercices
        summary['total_exercises'] = Exercise.query.filter_by(teacher_id=user.id).count()
        
        # Calculer les moyennes par classe
        for class_code in classes_list:
            classe = Classe.query.filter_by(code=class_code).first()
            if classe:
                results = Result.query.filter_by(classe_id=classe.id).all()
                notes = [r.note for r in results if r.note is not None]
                
                if notes:
                    moyenne = sum(notes) / len(notes)
                    summary['average_grades'][class_code] = {
                        'average': round(moyenne, 2),
                        'count': len(notes),
                        'class_name': classe.nom
                    }
        
        return jsonify({
            'success': True,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES EXPORT MANQUANTES ====================

@app.route('/api/export/class-grades/<int:class_id>', methods=['GET'])
@token_required
@role_required('teacher')
def export_class_grades_csv(class_id):
    """Exporter les notes d'une classe en CSV"""
    try:
        classe = Classe.query.get(class_id)
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
        
        # Vérifier que l'enseignant a accès à cette classe
        user = User.query.get(request.user_id)
        teacher = Teacher.query.filter_by(user_id=user.id).first()
        if not teacher or not teacher.classes:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        classes_list = json.loads(teacher.classes) if teacher.classes else []
        if classe.code not in classes_list:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        # Récupérer les élèves et leurs notes
        students = Student.query.filter_by(code_classe=classe.code).all()
        
        csv_data = f"Notes de la classe {classe.nom} ({classe.code})\n"
        csv_data += "Exporté le: " + datetime.now().strftime("%d/%m/%Y %H:%M") + "\n\n"
        csv_data += "Nom,Prénom,Matricule,Note,Matière,Date\n"
        
        for student in students:
            user_student = User.query.get(student.user_id)
            if user_student:
                # Récupérer les notes de cet élève pour cette classe
                results = Result.query.filter_by(
                    student_id=user_student.id,
                    classe_id=classe.id
                ).all()
                
                if results:
                    for result in results:
                        csv_data += f'"{user_student.nom}","{user_student.prenom}","{user_student.matricule}",{result.note or ""},"{result.matiere}","{result.date.strftime("%d/%m/%Y")}"\n'
                else:
                    csv_data += f'"{user_student.nom}","{user_student.prenom}","{user_student.matricule}",,,\n'
        
        # Créer le fichier CSV temporaire
        filename = f'notes_classe_{classe.code}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(csv_data)
        
        return send_file(
            filepath, 
            as_attachment=True, 
            download_name=f'notes_{classe.code}.csv',
            mimetype='text/csv'
        )
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES UTILITAIRES MANQUANTES ====================

@app.route('/api/utils/upload-file', methods=['POST'])
@token_required
def upload_generic_file():
    """Uploader un fichier générique"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'Aucun fichier'}), 400
        
        file = request.files['file']
        file_type = request.form.get('type', 'document')
        
        if not file.filename:
            return jsonify({'success': False, 'error': 'Nom de fichier vide'}), 400
        
        # Vérifier la taille (max 5MB pour les fichiers génériques)
        file_data = file.read()
        if len(file_data) > 5 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'Fichier trop volumineux (max 5MB)'}), 400
        
        file.seek(0)  # Retourner au début
        
        # Générer un nom de fichier sécurisé
        ext = os.path.splitext(file.filename)[1].lower()
        filename = f"{file_type}_{secrets.token_hex(8)}{ext}"
        
        # Déterminer le dossier de destination
        if file_type == 'profile':
            upload_dir = 'profiles'
        elif file_type == 'resource':
            upload_dir = 'resources'
        elif file_type == 'exercise':
            upload_dir = 'exercises'
        elif file_type == 'submission':
            upload_dir = 'submissions'
        else:
            upload_dir = 'documents'
        
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], upload_dir)
        os.makedirs(upload_path, exist_ok=True)
        
        filepath = os.path.join(upload_path, filename)
        file.save(filepath)
        
        file_url = f'/uploads/{upload_dir}/{filename}'
        
        return jsonify({
            'success': True,
            'file_url': file_url,
            'filename': filename,
            'original_name': file.filename
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES COMPLÈTES ADMIN ÉCOLE ====================
@app.route('/api/school/info', methods=['GET', 'PUT'])
@token_required
@role_required('school_admin')
def manage_school_info():
    """Gérer les informations de l'école"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        if request.method == 'GET':
            return jsonify({
                'success': True,
                'name': school.nom,
                'address': school.adresse,
                'phone': school.telephone,
                'email': school.email,
                'logo': school.logo,
                'website': school.website,
                'director': school.directeur,
                'province': school.province,
                'city': school.ville,
                'commune': school.commune,
                'quartier': school.quartier,
                'avenue': school.avenue,
                'postal_code': school.code_postal,
                'matricule': school.matricule,
                'province_educationnelle': school.province_educationnelle,
                'statut': school.statut
            }), 200
        
        elif request.method == 'PUT':
            data = request.get_json()
            
            school.nom = data.get('name', school.nom)
            school.adresse = data.get('address', school.adresse)
            school.telephone = data.get('phone', school.telephone)
            school.email = data.get('email', school.email)
            school.website = data.get('website', school.website)
            school.directeur = data.get('director', school.directeur)
            school.province = data.get('province', school.province)
            school.ville = data.get('city', school.ville)
            school.commune = data.get('commune', school.commune)
            school.quartier = data.get('quartier', school.quartier)
            school.avenue = data.get('avenue', school.avenue)
            school.code_postal = data.get('postal_code', school.code_postal)
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Informations de l\'école mises à jour'
            }), 200
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/school/logo', methods=['POST'])
@token_required
@role_required('school_admin')
def upload_school_logo():
    """Télécharger le logo de l'école"""
    try:
        if 'logo' not in request.files:
            return jsonify({'success': False, 'error': 'Aucun fichier'}), 400
        
        file = request.files['logo']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'Nom de fichier vide'}), 400
        
        import base64
        logo_data = base64.b64encode(file.read()).decode('utf-8')
        logo_url = f"data:image/png;base64,{logo_data}"
        
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        school.logo = logo_url
        db.session.commit()
        
        return jsonify({
            'success': True,
            'logo': logo_url,
            'message': 'Logo mis à jour'
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

#api pour afficher les enseignants
@app.route('/api/school/teachers', methods=['GET'])
@token_required
@role_required('school_admin', 'super_admin')  # AJOUTÉ: super_admin
def get_school_teachers():
    """Récupérer les enseignants de l'école"""
    try:
        user = User.query.get(request.user_id)
        school_matricule = None

        # LOGIQUE SUPER ADMIN
        if user.role == 'super_admin':
            sid = request.args.get('school_id')
            smat = request.args.get('school_matricule')
            
            if sid:
                school = School.query.get(sid)
                if school: school_matricule = school.matricule
            elif smat:
                school_matricule = smat
            
            if not school_matricule:
                 return jsonify({'success': True, 'teachers': [], 'count': 0}), 200

        # LOGIQUE ADMIN ÉCOLE
        elif user.role == 'school_admin':
            school_matricule = user.school_matricule

        if not school_matricule:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        teachers = User.query.filter_by(
            role='teacher',
            school_matricule=school_matricule
        ).all()
        
        teachers_list = []
        for teacher in teachers:
            teacher_profile = Teacher.query.filter_by(user_id=teacher.id).first()
            classes = json.loads(teacher_profile.classes) if teacher_profile and teacher_profile.classes else []
            
            teachers_list.append({
                'id': teacher.id,
                'nom': f"{teacher.prenom} {teacher.nom}",
                'email': teacher.contact_info,
                'matiere': teacher_profile.matiere if teacher_profile else 'Non spécifiée',
                'classes': classes,
                'matricule': teacher.matricule,
                'nom_ecole': teacher.nom_ecole,
                'is_active': teacher.is_active
            })
        
        return jsonify({
            'success': True,
            'teachers': [t.to_dict() for t in teachers],
            'count': len(teachers_list)
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

##api pour afficher les eleves
@app.route('/api/school/students', methods=['GET'])
@token_required
@role_required('school_admin', 'super_admin')  # AJOUTÉ: super_admin
def get_school_students():
    """Récupérer les élèves de l'école"""
    try:
        user = User.query.get(request.user_id)
        school_matricule = None

        # LOGIQUE SUPER ADMIN
        if user.role == 'super_admin':
            class_code = request.args.get('class')
            school_id = request.args.get('school_id')
            
            if school_id:
                school = School.query.get(school_id)
                if school: school_matricule = school.matricule
            elif class_code:
                # Si on filtre par classe, on déduit l'école
                classe = Classe.query.filter_by(code=class_code).first()
                if classe and classe.school:
                    school_matricule = classe.school.matricule
            
            # Si aucune info, on renvoie vide pour éviter de charger TOUS les élèves de la base
            if not school_matricule and not class_code:
                 return jsonify({'success': True, 'students': [], 'count': 0}), 200

        # LOGIQUE ADMIN ÉCOLE
        elif user.role == 'school_admin':
            school_matricule = user.school_matricule

        # Construction de la requête
        query = User.query.filter_by(role='student')
        
        if school_matricule:
            query = query.filter_by(school_matricule=school_matricule)
        
        if request.args.get('class'):
            class_code = request.args.get('class')
            students_in_class = Student.query.filter_by(code_classe=class_code).all()
            student_ids = [s.user_id for s in students_in_class]
            query = query.filter(User.id.in_(student_ids))
        
        students = query.all()
        
        students_list = []
        for student in students:
            student_profile = Student.query.filter_by(user_id=student.id).first()
            
            students_list.append({
                'id': student.id,
                'nom': f" {student.nom} {student.postnom if student.postnom else ''} {student.prenom}",
                'classe': student_profile.code_classe if student_profile else 'Non spécifiée',
                'matricule': student.matricule,
                'date_naissance': student.date_naissance.strftime('%Y-%m-%d') if student.date_naissance else '',
                'contact': student.contact_info,
                'email': student.contact_info,
                'is_active': student.is_active
            })
        
        return jsonify({
            'success': True,
            'students': students_list,
            'count': len(students_list)
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    
##===============api pour afficher lse classes
@app.route('/api/school/classes', methods=['GET'])
@token_required
@role_required('school_admin', 'super_admin')  # AJOUTÉ: super_admin
def get_school_classes():
    """Récupérer les classes de l'école"""
    try:
        user = User.query.get(request.user_id)
        school_id = None

        # LOGIQUE SUPER ADMIN
        if user.role == 'super_admin':
            school_id_param = request.args.get('school_id')
            if school_id_param:
                school_id = int(school_id_param)
            else:
                # Si aucun ID n'est fourni, on renvoie une liste vide
                return jsonify({'success': True, 'classes': [], 'count': 0}), 200
        
        # LOGIQUE ADMIN ÉCOLE
        elif user.role == 'school_admin':
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if not school:
                return jsonify({'success': False, 'error': 'École non trouvée'}), 404
            school_id = school.id

        # Récupération des classes
        classes = Classe.query.filter_by(school_id=school_id).all()
        
        classes_list = []
        for classe in classes:
            teacher = User.query.get(classe.teacher_id) if classe.teacher_id else None
            student_count = Student.query.filter_by(code_classe=classe.code).count()
            
            classes_list.append({
                'id': classe.id,
                'code': classe.code,
                'nom': classe.nom,
                'niveau': classe.niveau,
                'teacher': f"{teacher.prenom} {teacher.nom}" if teacher else 'Non attribué',
                'teacher_id': classe.teacher_id,
                'student_count': student_count
            })
        
        return jsonify({
            'success': True,
            'classes': classes_list,
            'count': len(classes_list)
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/school/classes/<class_id>', methods=['GET'])
@token_required
def get_class_detail(class_id):
    """Récupérer les détails d'une classe"""
    try:
        user = User.query.get(request.user_id)
        classe = Classe.query.get(class_id)
        
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
        
        # Vérifier les permissions
        school = School.query.get(classe.school_id)
        if user.role == 'school_admin' and user.school_matricule != school.matricule:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        teacher = User.query.get(classe.teacher_id) if classe.teacher_id else None
        student_count = Student.query.filter_by(code_classe=classe.code).count()
        
        return jsonify({
            'success': True,
            'class': {
                'id': classe.id,
                'code': classe.code,
                'nom': classe.nom,
                'niveau': classe.niveau,
                'school_id': classe.school_id,
                'teacher_id': classe.teacher_id,
                'teacher_nom': f"{teacher.prenom} {teacher.nom}" if teacher else None,
                'student_count': student_count,
                'created_at': classe.created_at.isoformat() if classe.created_at else None
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES COMPLÈTES ADMIN ÉCOLE (GESTION ÉLÈVES) ====================

@app.route('/api/school/students/<student_id>', methods=['GET', 'PUT', 'DELETE'])
@token_required
@role_required('school_admin')
def manage_student(student_id):
    """Gérer un élève spécifique (GET, UPDATE, DELETE)"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        # Chercher l'élève par ID ou matricule
        student = None
        if student_id.isdigit():
            student = User.query.get(int(student_id))
        else:
            student = User.query.filter_by(matricule=student_id, role='student').first()
        
        if not student:
            return jsonify({'success': False, 'error': 'Élève non trouvé'}), 404
        
        # Vérifier que l'élève appartient à la même école
        if student.school_matricule != school.matricule:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        if request.method == 'GET':
            student_profile = Student.query.filter_by(user_id=student.id).first()
            
            return jsonify({
                'success': True,
                'student': {
                    'id': student.id,
                    'matricule': student.matricule,
                    'nom': student.nom,
                    'prenom': student.prenom,
                    'postnom': student.postnom,
                    'sexe': student.sexe,
                    'date_naissance': student.date_naissance.isoformat() if student.date_naissance else None,
                    'adresse': student.adresse,
                    'contact_info': student.contact_info,
                    'classe': student_profile.code_classe if student_profile else None,
                    'tuteur': student_profile.nom_tuteur if student_profile else None,
                    'is_active': student.is_active,
                    'created_at': student.created_at.isoformat() if student.created_at else None
                }
            }), 200
        
        elif request.method == 'PUT':
            data = request.get_json()
            student_profile = Student.query.filter_by(user_id=student.id).first()
            
            # Mettre à jour les informations de base
            if 'nom' in data:
                student.nom = data.get('nom')
            if 'prenom' in data:
                student.prenom = data.get('prenom')
            if 'postnom' in data:
                student.postnom = data.get('postnom')
            if 'sexe' in data:
                student.sexe = data.get('sexe')
            if 'contact_info' in data:
                student.contact_info = data.get('contact_info')
            if 'adresse' in data:
                student.adresse = data.get('adresse')
            if 'is_active' in data:
                student.is_active = data.get('is_active')
            
            # Mettre à jour le profil étudiant
            if student_profile:
                if 'classe' in data:
                    student_profile.code_classe = data.get('classe')
                if 'tuteur' in data:
                    student_profile.nom_tuteur = data.get('tuteur')
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Élève mis à jour avec succès'
            }), 200
        
        elif request.method == 'DELETE':
            # Désactiver l'utilisateur plutôt que de le supprimer
            student.is_active = False
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Élève désactivé avec succès'
            }), 200
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/school/students', methods=['POST'])
@token_required
@role_required('school_admin')
def create_student():
    """Créer un nouvel élève"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        data = request.get_json()
        
        # Validation des données requises
        required_fields = ['nom', 'prenom', 'classe']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'error': f'Champ requis: {field}'}), 400
        
        # Vérifier si la classe existe
        classe = Classe.query.filter_by(code=data.get('classe'), school_id=school.id).first()
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
        
        # Compter les élèves dans cette école
        student_count = User.query.filter_by(
            role='student',
            school_matricule=school.matricule
        ).count() + 1
        
        # Générer le matricule selon le format : SK01-E0001-STU0001
        matricule = f"{school.matricule}-STU{student_count:04d}"
        
        # Vérifier que le matricule n'existe pas déjà
        while User.query.filter_by(matricule=matricule).first():
            student_count += 1
            matricule = f"{school.matricule}-STU{student_count:04d}"
        
        # Créer l'utilisateur
        new_student = User(
            matricule=matricule,
            role='student',
            nom=data.get('nom'),
            prenom=data.get('prenom'),
            postnom=data.get('postnom', ''),
            sexe=data.get('sexe', 'non_specifie'),
            contact_info=data.get('email') or data.get('telephone', ''),
            adresse=data.get('adresse', ''),
            school_matricule=school.matricule,
            nom_ecole=school.nom,
            province_educationnelle=school.province_educationnelle,
            province_territoire=school.province,
            is_active=True,
            language='fr'
        )
        
        # Définir le mot de passe
        password = data.get('password', 'eleve123')
        if data.get('password') and data.get('confirmPassword'):
            if data.get('password') != data.get('confirmPassword'):
                return jsonify({'success': False, 'error': 'Les mots de passe ne correspondent pas'}), 400
            password = data.get('password')
        
        new_student.set_password(password)
        
        db.session.add(new_student)
        db.session.flush()
        
        # Créer le profil étudiant
        student_profile = Student(
            user_id=new_student.id,
            code_regional=school.matricule[:4] if len(school.matricule) >= 4 else 'SK01',
            code_local_ecole=school.matricule.split('-')[1] if '-' in school.matricule else 'E0001',
            code_classe=classe.code,
            annee_scolaire_code=str(datetime.now().year),
            identifiant_unique=f"ID{secrets.token_hex(4).upper()}",
            nom_tuteur=data.get('tuteur', ''),
            annee_scolaire=f"{datetime.now().year}-{datetime.now().year + 1}",
            type_ecole='conventionne'
        )
        db.session.add(student_profile)
        
        # Accepter automatiquement la politique de confidentialité
        acceptance = PrivacyPolicyAcceptance(user_id=new_student.id)
        db.session.add(acceptance)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Élève créé avec succès',
            'student_id': new_student.id,
            'matricule': matricule,
            'password': password if data.get('password') else 'eleve123 (mot de passe par défaut)'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/school/students/<student_id>/assign-class', methods=['PUT'])
@token_required
@role_required('school_admin')
def assign_student_class(student_id):
    """Affecter un élève à une classe"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        data = request.get_json()
        class_code = data.get('class_code')
        
        if not class_code:
            return jsonify({'success': False, 'error': 'Code de classe requis'}), 400
        
        # Vérifier que la classe existe dans l'école
        classe = Classe.query.filter_by(code=class_code, school_id=school.id).first()
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée dans cette école'}), 404
        
        # Trouver l'élève
        student = None
        if student_id.isdigit():
            student = User.query.get(int(student_id))
        else:
            student = User.query.filter_by(matricule=student_id, role='student').first()
        
        if not student:
            return jsonify({'success': False, 'error': 'Élève non trouvé'}), 404
        
        # Vérifier que l'élève appartient à la même école
        if student.school_matricule != school.matricule:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        # Mettre à jour la classe de l'élève
        student_profile = Student.query.filter_by(user_id=student.id).first()
        if student_profile:
            student_profile.code_classe = class_code
        else:
            student_profile = Student(
                user_id=student.id,
                code_classe=class_code,
                code_regional=school.province_educationnelle.split('-')[0] if '-' in school.province_educationnelle else 'REG01',
                code_local_ecole=school.matricule.split('-')[-1] if '-' in school.matricule else 'E001',
                annee_scolaire_code=str(datetime.now().year)
            )
            db.session.add(student_profile)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Élève affecté à la classe {class_code} avec succès'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/school/students/<student_id>/remove-class', methods=['PUT'])
@token_required
@role_required('school_admin')
def remove_student_from_class(student_id):
    """Retirer un élève d'une classe"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        data = request.get_json()
        class_code = data.get('class_code', '')
        
        # Trouver l'élève
        student = None
        if student_id.isdigit():
            student = User.query.get(int(student_id))
        else:
            student = User.query.filter_by(matricule=student_id, role='student').first()
        
        if not student:
            return jsonify({'success': False, 'error': 'Élève non trouvé'}), 404
        
        # Vérifier que l'élève appartient à la même école
        if student.school_matricule != school.matricule:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        # Retirer l'élève de la classe spécifiée ou de toutes les classes
        student_profile = Student.query.filter_by(user_id=student.id).first()
        if student_profile:
            if class_code and student_profile.code_classe == class_code:
                student_profile.code_classe = ''
            elif not class_code:
                student_profile.code_classe = ''
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Élève retiré de la classe avec succès'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES COMPLÈTES ADMIN ÉCOLE (GESTION ENSEIGNANTS) ====================

@app.route('/api/school/teachers/<teacher_id>', methods=['GET', 'PUT', 'DELETE'])
@token_required
@role_required('school_admin')
def manage_teacher(teacher_id):
    """Gérer un enseignant spécifique (GET, UPDATE, DELETE)"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        # Chercher l'enseignant par ID ou matricule
        teacher = None
        if teacher_id.isdigit():
            teacher = User.query.get(int(teacher_id))
        else:
            teacher = User.query.filter_by(matricule=teacher_id, role='teacher').first()
        
        if not teacher:
            return jsonify({'success': False, 'error': 'Enseignant non trouvé'}), 404
        
        # Vérifier que l'enseignant appartient à la même école
        if teacher.school_matricule != school.matricule:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        if request.method == 'GET':
            teacher_profile = Teacher.query.filter_by(user_id=teacher.id).first()
            
            classes_list = []
            if teacher_profile and teacher_profile.classes:
                classes_list = json.loads(teacher_profile.classes)
            
            return jsonify({
                'success': True,
                'teacher': {
                    'id': teacher.id,
                    'matricule': teacher.matricule,
                    'nom': teacher.nom,
                    'prenom': teacher.prenom,
                    'postnom': teacher.postnom,
                    'sexe': teacher.sexe,
                    'contact_info': teacher.contact_info,
                    'adresse': teacher.adresse,
                    'matiere': teacher_profile.matiere if teacher_profile else None,
                    'classes': classes_list,
                    'is_active': teacher.is_active,
                    'created_at': teacher.created_at.isoformat() if teacher.created_at else None
                }
            }), 200
        
        elif request.method == 'PUT':
            data = request.get_json()
            teacher_profile = Teacher.query.filter_by(user_id=teacher.id).first()
            
            # Mettre à jour les informations de base
            if 'nom' in data:
                teacher.nom = data.get('nom')
            if 'prenom' in data:
                teacher.prenom = data.get('prenom')
            if 'postnom' in data:
                teacher.postnom = data.get('postnom')
            if 'contact_info' in data:
                teacher.contact_info = data.get('contact_info')
            if 'adresse' in data:
                teacher.adresse = data.get('adresse')
            if 'is_active' in data:
                teacher.is_active = data.get('is_active')
            
            # Mettre à jour le profil enseignant
            if teacher_profile:
                if 'matiere' in data:
                    teacher_profile.matiere = data.get('matiere')
                if 'classes' in data:
                    classes_data = data.get('classes')
                    if isinstance(classes_data, list):
                        teacher_profile.classes = json.dumps(classes_data)
            else:
                # Créer le profil s'il n'existe pas
                teacher_profile = Teacher(
                    user_id=teacher.id,
                    matiere=data.get('matiere', ''),
                    classes=json.dumps(data.get('classes', [])) if data.get('classes') else '[]'
                )
                db.session.add(teacher_profile)
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Enseignant mis à jour avec succès'
            }), 200
        
        elif request.method == 'DELETE':
            # Désactiver l'utilisateur plutôt que de le supprimer
            teacher.is_active = False
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Enseignant désactivé avec succès'
            }), 200
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/school/teachers', methods=['POST'])
@token_required
@role_required('school_admin')
def create_teacher_account():
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        data = request.get_json()
        
        # Validation des données requises
        required_fields = ['nom', 'prenom', 'matiere', 'email']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'error': f'Champ requis: {field}'}), 400
        
        # Vérifier si l'email est déjà utilisé
        existing_user = User.query.filter_by(contact_info=data.get('email')).first()
        if existing_user:
            return jsonify({'success': False, 'error': 'Cet email est déjà utilisé'}), 400
        
        # Compter les enseignants dans cette école
        teacher_count = User.query.filter_by(
            role='teacher',
            school_matricule=school.matricule
        ).count() + 1
        
        # Générer le matricule selon le format : SK01-E0001-T001
        teacher_matricule = f"{school.matricule}-T{teacher_count:03d}"
        
        # Vérifier que le matricule n'existe pas déjà
        while User.query.filter_by(matricule=teacher_matricule).first():
            teacher_count += 1
            teacher_matricule = f"{school.matricule}-T{teacher_count:03d}"
        
        # Créer l'utilisateur
        new_teacher = User(
            matricule=teacher_matricule,
            role='teacher',
            nom=data.get('nom'),
            prenom=data.get('prenom'),
            postnom=data.get('postnom', ''),
            sexe=data.get('sexe', 'non_specifie'),
            contact_info=data.get('email'),
            adresse=data.get('adresse', ''),
            school_matricule=school.matricule,
            nom_ecole=school.nom,
            province_educationnelle=school.province_educationnelle,
            province_territoire=school.province,
            is_active=True,
            language='fr'
        )
        
        # Définir le mot de passe
        password = data.get('password', 'enseignant123')
        if data.get('password') and data.get('confirmPassword'):
            if data.get('password') != data.get('confirmPassword'):
                return jsonify({'success': False, 'error': 'Les mots de passe ne correspondent pas'}), 400
            password = data.get('password')
        
        new_teacher.set_password(password)
        
        db.session.add(new_teacher)
        db.session.flush()
        
        # Créer le profil enseignant
        teacher_profile = Teacher(
            user_id=new_teacher.id,
            matiere=data.get('matiere'),
            classes=json.dumps(data.get('classes', [])) if data.get('classes') else '[]'
        )
        db.session.add(teacher_profile)
        
        # Accepter automatiquement la politique de confidentialité
        acceptance = PrivacyPolicyAcceptance(user_id=new_teacher.id)
        db.session.add(acceptance)
        
        db.session.commit()
        
        # Créer une notification de bienvenue
        create_notification(
            new_teacher.id,
            'Bienvenue sur EduCongo',
            f'Bienvenue {new_teacher.prenom} {new_teacher.nom}! Votre compte enseignant a été créé avec succès.',
            'bienvenue',
            '/teacher/dashboard'
        )
        
        return jsonify({
            'success': True,
            'message': 'Enseignant créé avec succès',
            'teacher_id': new_teacher.id,
            'matricule': teacher_matricule,
            'password': password if data.get('password') else 'enseignant123 (mot de passe par défaut)'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/school/teachers/<teacher_id>/classes', methods=['PUT'])
@token_required
@role_required('school_admin')
def assign_teacher_classes(teacher_id):
    """Affecter des classes à un enseignant"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        data = request.get_json()
        classes_data = data.get('classes', [])
        
        if not isinstance(classes_data, list):
            return jsonify({'success': False, 'error': 'Les classes doivent être une liste'}), 400
        
        # Vérifier que toutes les classes existent dans l'école
        for class_code in classes_data:
            classe = Classe.query.filter_by(code=class_code, school_id=school.id).first()
            if not classe:
                return jsonify({'success': False, 'error': f'Classe {class_code} non trouvée dans cette école'}), 404
        
        # Trouver l'enseignant
        teacher = None
        if teacher_id.isdigit():
            teacher = User.query.get(int(teacher_id))
        else:
            teacher = User.query.filter_by(matricule=teacher_id, role='teacher').first()
        
        if not teacher:
            return jsonify({'success': False, 'error': 'Enseignant non trouvé'}), 404
        
        # Vérifier que l'enseignant appartient à la même école
        if teacher.school_matricule != school.matricule:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        # Mettre à jour les classes de l'enseignant
        teacher_profile = Teacher.query.filter_by(user_id=teacher.id).first()
        if teacher_profile:
            teacher_profile.classes = json.dumps(classes_data)
        else:
            teacher_profile = Teacher(
                user_id=teacher.id,
                matiere='',
                classes=json.dumps(classes_data)
            )
            db.session.add(teacher_profile)
        
        # Mettre à jour les classes pour qu'elles référencent cet enseignant
        for class_code in classes_data:
            classe = Classe.query.filter_by(code=class_code, school_id=school.id).first()
            if classe:
                classe.teacher_id = teacher.id  # CHANGÉ: teacher_id au lieu de enseignant_id
        
        db.session.commit()
        
        # Créer des notifications pour les élèves des classes affectées
        for class_code in classes_data:
            students = Student.query.filter_by(code_classe=class_code).all()
            for student in students:
                create_notification(
                    student.user_id,
                    'Nouvel enseignant',
                    f"L'enseignant {teacher.prenom} {teacher.nom} a été affecté à votre classe {class_code}",
                    'enseignant',
                    f'/classes/{class_code}'
                )
        
        return jsonify({
            'success': True,
            'message': f'{len(classes_data)} classe(s) affectée(s) à l\'enseignant avec succès'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES COMPLÈTES ADMIN ÉCOLE (GESTION CLASSES) ====================

@app.route('/api/school/classes/<class_id>', methods=['GET', 'PUT', 'DELETE'])
@token_required
@role_required('school_admin')
def manage_class(class_id):
    """Gérer une classe spécifique (GET, UPDATE, DELETE)"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        # Chercher la classe par ID ou code
        classe = None
        if class_id.isdigit():
            classe = Classe.query.get(int(class_id))
        else:
            classe = Classe.query.filter_by(code=class_id, school_id=school.id).first()
        
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
        
        # Vérifier que la classe appartient à la même école
        if classe.school_id != school.id:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        if request.method == 'GET':
            teacher = User.query.get(classe.teacher_id) if classe.teacher_id else None
            student_count = Student.query.filter_by(code_classe=classe.code).count()
            
            return jsonify({
                'success': True,
                'class': {
                    'id': classe.id,
                    'code': classe.code,
                    'nom': classe.nom,
                    'niveau': classe.niveau,
                    'school_id': classe.school_id,
                    'teacher_id': classe.teacher_id,
                    'teacher_nom': f"{teacher.prenom} {teacher.nom}" if teacher else None,
                    'student_count': student_count,
                    'created_at': classe.created_at.isoformat() if classe.created_at else None
                }
            }), 200
        
        elif request.method == 'PUT':
            data = request.get_json()
            
            # Mettre à jour les informations de la classe
            if 'nom' in data:
                classe.nom = data.get('nom')
            if 'niveau' in data:
                classe.niveau = data.get('niveau')
            if 'teacher_id' in data:
                teacher_id = data.get('teacher_id')
                if teacher_id:
                    # Vérifier que l'enseignant existe et appartient à la même école
                    teacher = User.query.get(teacher_id)
                    if teacher and teacher.role == 'teacher' and teacher.school_matricule == school.matricule:
                        classe.teacher_id = teacher_id
                    else:
                        return jsonify({'success': False, 'error': 'Enseignant invalide'}), 400
                else:
                    classe.teacher_id = None
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Classe mise à jour avec succès'
            }), 200
        
        elif request.method == 'DELETE':
            # Vérifier si la classe a des élèves
            student_count = Student.query.filter_by(code_classe=classe.code).count()
            if student_count > 0:
                return jsonify({
                    'success': False,
                    'error': f'Impossible de supprimer la classe car elle contient {student_count} élève(s)'
                }), 400
            
            # Supprimer la classe
            db.session.delete(classe)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Classe supprimée avec succès'
            }), 200
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/classes', methods=['POST'])
@token_required
@role_required('super_admin')
def create_class_superadmin():
    """Créer une nouvelle classe (pour super admin)"""
    try:
        data = request.get_json()
        
        # Validation des données requises
        required_fields = ['nom', 'code', 'niveau', 'school_id']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'error': f'Champ requis: {field}'}), 400
        
        # Vérifier que l'école existe
        school = School.query.get(data.get('school_id'))
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        # Vérifier si le code est déjà utilisé dans l'école
        existing_class = Classe.query.filter_by(
            code=data.get('code'), 
            school_id=school.id
        ).first()
        
        if existing_class:
            return jsonify({'success': False, 'error': 'Ce code de classe est déjà utilisé dans cette école'}), 400
        
        # Vérifier l'enseignant si spécifié
        teacher_id = data.get('teacher_id')
        if teacher_id:
            teacher = User.query.filter_by(
                id=teacher_id,
                role='teacher',
                school_matricule=school.matricule
            ).first()
            
            if not teacher:
                return jsonify({'success': False, 'error': 'Enseignant non trouvé dans cette école'}), 404
        
        # Créer la classe
        new_class = Classe(
            code=data.get('code'),
            nom=data.get('nom'),
            niveau=data.get('niveau'),
            school_id=school.id,
            teacher_id=teacher_id
        )
        
        db.session.add(new_class)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Classe créée avec succès',
            'class_id': new_class.id,
            'class_code': new_class.code,
            'school_name': school.nom
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/school/classes', methods=['POST'])
@token_required
@role_required('school_admin', 'super_admin')
def create_class():
    data = request.get_json()
    print("Données reçues pour création classe :", data)
    
    try:
        if not data or 'nom' not in data or 'code' not in data:
            return jsonify({'success': False, 'error': 'Données manquantes (nom et code requis)'}), 400
        
        user = User.query.get(request.user_id)
        if not user or not user.school_matricule:
            return jsonify({'success': False, 'error': 'Utilisateur ou école non trouvé'}), 400
        
        school = School.query.filter_by(matricule=user.school_matricule).first()
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 400
        
        # Vérifier si le code existe déjà
        existing = Classe.query.filter_by(code=data['code'], school_id=school.id).first()
        if existing:
            return jsonify({'success': False, 'error': 'Ce code de classe existe déjà'}), 400
        
        new_classe = Classe(
            code=data['code'].upper().strip(),
            nom=data['nom'],
            niveau=data.get('niveau'),
            school_id=school.id
        )
        db.session.add(new_classe)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Classe créée avec succès', 'classe': new_classe.to_dict()})
    
    except Exception as e:
        db.session.rollback()
        print("Erreur création classe :", str(e))
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': 'Erreur serveur lors de la création'}), 500

@app.route('/api/school/classes/<int:class_id>', methods=['DELETE'])
@token_required
@role_required('school_admin', 'super_admin')
def delete_class(class_id):
    print(f"Tentative de suppression de la classe ID: {class_id} par user_id: {request.user_id}")
    
    try:
        # Récupérer l'utilisateur connecté
        user = User.query.get(request.user_id)
        if not user or not user.school_matricule:
            return jsonify({'success': False, 'error': 'Utilisateur ou école non trouvé'}), 400
        
        # Récupérer l'école de l'admin
        school = School.query.filter_by(matricule=user.school_matricule).first()
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 400
        
        # Récupérer la classe à supprimer
        classe = Classe.query.filter_by(id=class_id, school_id=school.id).first()
        
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée ou ne appartient pas à votre école'}), 404
        
        # Optionnel : vérifier s'il y a des élèves dans la classe
        from sqlalchemy import func
        student_count = db.session.query(func.count(Student.id)) \
                                  .filter(Student.code_classe == classe.code) \
                                  .scalar()
        
        if student_count > 0:
            return jsonify({
                'success': False, 
                'error': f'Impossible de supprimer la classe : {student_count} élève(s) y sont inscrit(s)'
            }), 400
        
        # Supprimer la classe
        db.session.delete(classe)
        db.session.commit()
        
        print(f"Classe {classe.nom} (code: {classe.code}) supprimée avec succès")
        
        return jsonify({
            'success': True, 
            'message': 'Classe supprimée avec succès'
        })
    
    except Exception as e:
        db.session.rollback()
        print("Erreur lors de la suppression de la classe :", str(e))
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': 'Erreur serveur lors de la suppression'}), 500

@app.route('/api/school/classes', methods=['POST'])
@token_required
@role_required('school_admin')
def create_class_account():
    """Créer une nouvelle classe"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        data = request.get_json()
        
        # 1. Validation des données requises
        required_fields = ['nom', 'code', 'niveau']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'error': f'Champ requis: {field}'}), 400
        
        # 2. Validation des longueurs
        if len(data.get('code', '')) > 10:
            return jsonify({'success': False, 'error': 'Code trop long (max 10 caractères)'}), 400
            
        if len(data.get('nom', '')) > 100:
            return jsonify({'success': False, 'error': 'Nom trop long (max 100 caractères)'}), 400
        
        # 3. Validation du niveau
        niveaux_autorises = ['7ème', '8ème', '9ème', '10ème', '11ème', '12ème']
        if data.get('niveau') not in niveaux_autorises:
            return jsonify({'success': False, 'error': f'Niveau invalide. Choisissez parmi: {", ".join(niveaux_autorises)}'}), 400
        
        # 4. Vérifier si le code est déjà utilisé dans l'école
        existing_class = Classe.query.filter_by(code=data.get('code'), school_id=school.id).first()
        if existing_class:
            return jsonify({'success': False, 'error': 'Ce code de classe est déjà utilisé'}), 400
        
        # 5. Vérifier l'enseignant si fourni
        teacher_id = data.get('teacher_id')
        if teacher_id:
            teacher = User.query.filter_by(
                id=teacher_id, 
                role='teacher', 
                school_matricule=user.school_matricule
            ).first()
            if not teacher:
                return jsonify({'success': False, 'error': 'Enseignant non trouvé dans cette école'}), 400
        
        # 6. Créer la classe
        new_class = Classe(
            code=data.get('code'),
            nom=data.get('nom'),
            niveau=data.get('niveau'),
            description=data.get('description', ''),
            school_id=school.id,
            teacher_id=teacher_id
        )
        
        db.session.add(new_class)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Classe créée avec succès',
            'classe': {
                'id': new_class.id,
                'code': new_class.code,
                'nom': new_class.nom,
                'niveau': new_class.niveau,
                'description': new_class.description,
                'school_id': new_class.school_id,
                'teacher_id': new_class.teacher_id,
                'created_at': new_class.created_at.isoformat() if new_class.created_at else None
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Erreur création classe: {str(e)}")
        return jsonify({'success': False, 'error': 'Erreur serveur lors de la création de la classe'}), 500

# ==================== ROUTES COMPLÈTES ADMIN ÉCOLE (CALENDRIER) ====================

@app.route('/api/school/calendar', methods=['POST'])
@token_required
@role_required('school_admin')
def create_calendar_event():
    """Créer un événement dans le calendrier scolaire"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        data = request.get_json()
        
        # Validation des données requises
        required_fields = ['titre', 'date', 'type_evenement']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'error': f'Champ requis: {field}'}), 400
        
        # Convertir la date
        try:
            event_date = datetime.strptime(data.get('date'), '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'success': False, 'error': 'Format de date invalide. Utilisez YYYY-MM-DD'}), 400
        
        # Créer l'événement
        event = CalendarEvent(
            titre=data.get('titre'),
            date=event_date,
            type_evenement=data.get('type_evenement'),
            school_id=school.id
        )
        
        db.session.add(event)
        db.session.flush()
        
        # Créer des notifications pour tous les utilisateurs de l'école
        send_bulk_notifications(
            school_matricule=school.matricule,
            titre='Nouvel événement au calendrier',
            message=f"📅 {event.titre} - {event.date.strftime('%d/%m/%Y')}",
            type_notification='calendrier',
            url_action=f'/calendar/{event.id}',
            roles=['teacher', 'student']
        )
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Événement ajouté au calendrier avec succès',
            'event_id': event.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Endpoints nécessaires pour le backend :

# 1. Récupérer tous les élèves (y compris ceux sans classe)
@app.route('/api/school/all-students', methods=['GET'])
@token_required
@role_required('school_admin')
def get_all_students():
    """Récupérer tous les élèves de l'école"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        students = User.query.filter_by(
            role='student',
            school_matricule=school.matricule
        ).all()
        
        students_data = []
        for student in students:
            # Récupérer le profil étudiant
            student_profile = Student.query.filter_by(user_id=student.id).first()
            
            students_data.append({
                'id': student.id,
                'matricule': student.matricule,
                'nom': f"{student.prenom} {student.nom}",
                'prenom': student.prenom,
                'nom_famille': student.nom,
                'email': student.contact_info,
                'contact': student.contact_info,
                'classe': student_profile.code_classe if student_profile else '',
                'tuteur': student_profile.nom_tuteur if student_profile else '',
                'is_active': student.is_active,
                'created_at': student.created_at.isoformat() if student.created_at else None
            })
        
        return jsonify({
            'success': True,
            'students': students_data
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# 2. Récupérer les élèves sans classe
@app.route('/api/school/students/unassigned', methods=['GET'])
@token_required
@role_required('school_admin')
def get_unassigned_students():
    """Récupérer les élèves sans classe"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        # Récupérer tous les étudiants
        all_students = User.query.filter_by(
            role='student',
            school_matricule=school.matricule,
            is_active=True
        ).all()
        
        # Filtrer les étudiants sans classe
        students_data = []
        for student in all_students:
            student_profile = Student.query.filter_by(user_id=student.id).first()
            
            # Vérifier si l'étudiant a une classe
            if not student_profile or not student_profile.code_classe or student_profile.code_classe == '':
                students_data.append({
                    'id': student.id,
                    'matricule': student.matricule,
                    'nom': f"{student.prenom} {student.nom}",
                    'prenom': student.prenom,
                    'nom_famille': student.nom,
                    'email': student.contact_info,
                    'contact': student.contact_info,
                    'is_active': student.is_active,
                    'created_at': student.created_at.isoformat() if student.created_at else None
                })
        
        return jsonify({
            'success': True,
            'students': students_data
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# 3. Assignation multiple d'élèves
@app.route('/api/school/students/bulk-assign', methods=['POST'])
@token_required
@role_required('school_admin')
def bulk_assign_students():
    """Assigner plusieurs élèves à une classe"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        data = request.get_json()
        student_ids = data.get('student_ids', [])
        class_code = data.get('class_code', '')
        
        if not student_ids or not class_code:
            return jsonify({'success': False, 'error': 'Données manquantes'}), 400
        
        # Vérifier que la classe existe
        classe = Classe.query.filter_by(code=class_code, school_id=school.id).first()
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
        
        updated_count = 0
        for student_id in student_ids:
            # Vérifier si c'est un ID ou un matricule
            if isinstance(student_id, int) or student_id.isdigit():
                student = User.query.filter_by(
                    id=int(student_id) if student_id.isdigit() else student_id,
                    role='student',
                    school_matricule=school.matricule
                ).first()
            else:
                # C'est peut-être un matricule
                student = User.query.filter_by(
                    matricule=student_id,
                    role='student',
                    school_matricule=school.matricule
                ).first()
            
            if student:
                # Mettre à jour ou créer le profil étudiant
                student_profile = Student.query.filter_by(user_id=student.id).first()
                if student_profile:
                    student_profile.code_classe = class_code
                else:
                    student_profile = Student(
                        user_id=student.id,
                        code_classe=class_code
                    )
                    db.session.add(student_profile)
                updated_count += 1
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'{updated_count} élève(s) assigné(s) à la classe {class_code}',
            'assigned_count': updated_count
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# 4. Récupérer les classes avec leurs enseignants
@app.route('/api/school/classes/with-teachers', methods=['GET'])
@token_required
@role_required('school_admin')
def get_classes_with_teachers():
    """Récupérer les classes avec leurs enseignants assignés"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        classes = Classe.query.filter_by(school_id=school.id).all()
        
        classes_data = []
        for classe in classes:
            # Trouver l'enseignant assigné à cette classe
            teacher = User.query.get(classe.teacher_id) if classe.teacher_id else None
            
            # Compter les élèves
            student_count = Student.query.filter_by(code_classe=classe.code).count()
            
            classes_data.append({
                'id': classe.id,
                'nom': classe.nom,
                'code': classe.code,
                'niveau': classe.niveau,
                'teacher_id': classe.teacher_id,
                'teacher_name': f"{teacher.prenom} {teacher.nom}" if teacher else None,
                'teacher_subject': teacher.teacher_profile.matiere if teacher and teacher.teacher_profile else None,
                'student_count': student_count
            })
        
        return jsonify({
            'success': True,
            'classes': classes_data
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# 5. Assigner un enseignant à une classe
@app.route('/api/school/classes/assign-teacher', methods=['POST'])
@token_required
@role_required('school_admin')
def assign_teacher_to_class():
    """Assigner un enseignant à une classe"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        data = request.get_json()
        class_id = data.get('class_id')
        teacher_id = data.get('teacher_id')
        
        if not class_id or not teacher_id:
            return jsonify({'success': False, 'error': 'Données manquantes'}), 400
        
        # Vérifier que la classe existe
        classe = Classe.query.filter_by(id=class_id, school_id=school.id).first()
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
        
        # Vérifier que l'enseignant existe
        teacher = User.query.filter_by(
            id=teacher_id,
            role='teacher',
            school_matricule=school.matricule
        ).first()
        
        if not teacher:
            return jsonify({'success': False, 'error': 'Enseignant non trouvé'}), 404
        
        # Assigner l'enseignant à la classe
        classe.teacher_id = teacher_id
        db.session.commit()
        
        # Mettre à jour la liste des classes de l'enseignant
        teacher_profile = Teacher.query.filter_by(user_id=teacher_id).first()
        if teacher_profile:
            classes_list = json.loads(teacher_profile.classes) if teacher_profile.classes else []
            if classe.code not in classes_list:
                classes_list.append(classe.code)
                teacher_profile.classes = json.dumps(classes_list)
                db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Enseignant assigné à la classe {classe.nom}'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/school/calendar/<int:event_id>', methods=['DELETE'])
@token_required
@role_required('school_admin')
def delete_calendar_event(event_id):
    """Supprimer un événement du calendrier"""
    try:
        user = User.query.get(request.user_id)
        school = School.query.filter_by(matricule=user.school_matricule).first()
        
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        event = CalendarEvent.query.get(event_id)
        
        if not event:
            return jsonify({'success': False, 'error': 'Événement non trouvé'}), 404
        
        # Vérifier que l'événement appartient à la même école
        if event.school_id != school.id:
            return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        # Supprimer l'événement
        db.session.delete(event)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Événement supprimé avec succès'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES SUPER ADMIN ====================
@app.route('/api/superadmin/profile', methods=['GET'])
@token_required
@role_required('super_admin')
def get_superadmin_profile():
    try:
        user = User.query.get(request.user_id)
        
        return jsonify({
            'success': True,
            'nom': f"{user.prenom} {user.nom}",
            'matricule': user.matricule,
            'email': user.contact_info,
            'language': user.language
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/schools', methods=['GET'])
@token_required
@role_required('super_admin')
def get_all_schools_superadmin():
    try:
        schools = School.query.all()
        
        schools_list = []
        for school in schools:
            schools_list.append({
                'id': school.id,
                'nom': school.nom,
                'matricule': school.matricule,
                'province': school.province,
                'ville': school.ville,
                'statut': school.statut,
                'directeur': school.directeur,
                'telephone': school.telephone,
                'email': school.email
            })
        
        return jsonify({
            'success': True,
            'schools': schools_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/statistics', methods=['GET'])
@token_required
@role_required('super_admin')
def get_global_statistics():
    try:
        nb_eleves = User.query.filter_by(role='student').count()
        nb_ecoles = School.query.count()
        nb_enseignants = User.query.filter_by(role='teacher').count()
        nb_paiements = PendingInscription.query.filter_by(payment_verified=True).count()
        
        # Statistiques par province
        schools_by_province = {}
        schools = School.query.all()
        for school in schools:
            province = school.province or 'Non spécifiée'
            if province not in schools_by_province:
                schools_by_province[province] = 0
            schools_by_province[province] += 1
        
        return jsonify({
            'success': True,
            'nbEleves': nb_eleves,
            'nbEcoles': nb_ecoles,
            'nbEnseignants': nb_enseignants,
            'nbPaiements': nb_paiements,
            'schools_by_province': schools_by_province
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/all-schools', methods=['GET'])
@token_required
@role_required('super_admin')
def get_all_schools_admin():
    try:
        schools = School.query.all()
        
        schools_list = []
        for school in schools:
            # Compter les étudiants de cette école
            student_count = User.query.filter_by(
                role='student',
                school_matricule=school.matricule
            ).count()
            
            schools_list.append({
                'id': school.id,
                'nom': school.nom,
                'matricule': school.matricule,
                'province': school.province,
                'ville': school.ville,
                'statut': school.statut,
                'student_count': student_count,
                'directeur': school.directeur,
                'telephone': school.telephone
            })
        
        return jsonify({
            'success': True,
            'schools': schools_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/schools', methods=['POST'])
@token_required
@role_required('super_admin')
def create_school_superadmin():
    try:
        data = request.get_json()
        
        # Validation des données requises
        if not data.get('nom') or not data.get('province') or not data.get('ville') or not data.get('email'):
            return jsonify({'success': False, 'error': 'Données manquantes'}), 400
        
        province = data.get('province')
        ville = data.get('ville', '').strip().upper()
        
        print(f"📝 Création école: {data.get('nom')} - {province} - {ville}")
        
        # DÉTERMINATION SPÉCIFIQUE POUR BUKAVU
        if ville == 'BUKAVU' and province.upper() == 'SUD-KIVU':
            province_area_code = 'SK01'  # TOUJOURS SK01 pour Bukavu
            print(f"🏙️  École à Bukavu -> Code zone: {province_area_code}")
        else:
            # Pour les autres villes
            province_code = PROVINCE_CODES.get(province, 'XX')
            
            # Si la province n'est pas dans le mapping, utiliser les 2 premières lettres
            if province_code == 'XX':
                province_code = province[:2].upper() if len(province) >= 2 else 'XX'
            
            # Compter les écoles dans cette province pour la séquence zone
            schools_in_province = School.query.filter(
                School.matricule.like(f'{province_code}%')
            ).all()
            
            # Extraire les numéros de zone existants (ex: SK01, SK02, etc.)
            zone_numbers = []
            for school in schools_in_province:
                try:
                    # Format: SK01-E0001 -> extraire "01" de "SK01"
                    parts = school.matricule.split('-')
                    if len(parts) > 0 and parts[0].startswith(province_code):
                        zone_part = parts[0][len(province_code):]  # "01"
                        if zone_part.isdigit():
                            zone_numbers.append(int(zone_part))
                except:
                    pass
            
            # Déterminer le prochain numéro de zone
            if zone_numbers:
                next_zone_number = max(zone_numbers) + 1
            else:
                next_zone_number = 1
            
            province_area_code = f"{province_code}{next_zone_number:02d}"
            print(f"🏙️  École à {ville} -> Code zone: {province_area_code}")
        
        # TROUVER LE PROCHAIN NUMÉRO SÉQUENTIEL DANS CETTE ZONE
        schools_in_zone = School.query.filter(
            School.matricule.like(f'{province_area_code}-E%')
        ).all()
        
        print(f"🔍 Écoles trouvées dans la zone {province_area_code}: {len(schools_in_zone)}")
        
        # Extraire les numéros séquentiels existants (ex: E0001 -> 1)
        existing_numbers = []
        for school in schools_in_zone:
            try:
                # Format: SK01-E0001 -> extraire "0001"
                parts = school.matricule.split('-E')
                if len(parts) == 2:
                    number_part = parts[1]  # "0001"
                    if number_part.isdigit():
                        existing_numbers.append(int(number_part))
                        print(f"   - {school.matricule}: numéro {number_part}")
            except Exception as e:
                print(f"⚠️  Erreur extraction numéro pour {school.matricule}: {e}")
                continue
        
        # Trouver le prochain numéro séquentiel
        if existing_numbers:
            school_number = max(existing_numbers) + 1
            print(f"🔢 Numéros existants: {existing_numbers}")
        else:
            school_number = 1
            print(f"🔢 Première école dans cette zone")
        
        # Générer le matricule selon le format : SK01-E0001, SK01-E0002, etc.
        school_matricule = f"{province_area_code}-E{school_number:04d}"
        
        print(f"🎯 Matricule généré: {school_matricule}")
        
        # Vérifier que le matricule n'existe pas déjà (sécurité supplémentaire)
        counter = school_number
        max_attempts = 100
        attempts = 0
        while School.query.filter_by(matricule=school_matricule).first() and attempts < max_attempts:
            counter += 1
            school_matricule = f"{province_area_code}-E{counter:04d}"
            attempts += 1
            print(f"⚠️  Matricule existe déjà, essai {counter}")
        
        if attempts >= max_attempts:
            return jsonify({
                'success': False, 
                'error': 'Impossible de générer un matricule unique'
            }), 500
        
        # Création de l'adresse complète
        adresse_parts = []
        if data.get('avenue'):
            adresse_parts.append(data.get('avenue'))
        if data.get('quartier'):
            adresse_parts.append(data.get('quartier'))
        if data.get('commune'):
            adresse_parts.append(data.get('commune'))
        
        adresse = ', '.join(adresse_parts) if adresse_parts else ''
        
        # Créer l'école
        school = School(
            matricule=school_matricule,
            nom=data.get('nom'),
            province=province,
            ville=ville,
            commune=data.get('commune'),
            quartier=data.get('quartier'),
            avenue=data.get('avenue'),
            code_postal=data.get('codePostal'),
            telephone=data.get('telephone'),
            email=data.get('email'),
            directeur=data.get('directeur'),
            adresse=adresse,
            province_educationnelle=province + '-01',
            statut='Active'
        )
        db.session.add(school)
        db.session.flush()
        
        # Créer un admin pour cette école
        admin_matricule = f"{school_matricule}-ADM"
        admin = User(
            matricule=admin_matricule,
            role='school_admin',
            nom='Admin',
            prenom='École',
            postnom=data.get('nom'),
            contact_info=data.get('email'),
            school_matricule=school_matricule,
            nom_ecole=data.get('nom'),
            province_educationnelle=province + '-01',
            is_active=True
        )
        admin.set_password(data.get('password', 'admin123'))
        db.session.add(admin)
        
        db.session.commit()
        
        print(f"✅ École créée avec succès: {school_matricule}")
        
        return jsonify({
            'success': True,
            'message': 'École créée avec succès',
            'school_matricule': school_matricule,
            'admin_matricule': admin_matricule,
            'school_id': school.id,
            'debug': {
                'province_area_code': province_area_code,
                'school_number': school_number,
                'existing_numbers': existing_numbers,
                'schools_in_zone': len(schools_in_zone)
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        log_error("Erreur création école", str(e))
        print(f"❌ Erreur création école: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500
        
    except Exception as e:
        db.session.rollback()
        log_error("Erreur création école", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/schools/<int:school_id>', methods=['DELETE'])
@token_required
@role_required('super_admin')
def delete_school_superadmin(school_id):
    try:
        school = School.query.get(school_id)
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        # Désactiver tous les utilisateurs de cette école au lieu de les supprimer
        User.query.filter_by(school_matricule=school.matricule).update({'is_active': False})
        
        # Désactiver l'école
        school.statut = 'Inactive'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'École désactivée avec succès'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/schools/<int:school_id>', methods=['GET'])
@token_required
@role_required('super_admin')
def get_school_detail(school_id):
    """Récupérer les détails d'une école spécifique"""
    try:
        school = School.query.get(school_id)
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        return jsonify({
            'success': True,
            'school': school.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/schools/<int:school_id>', methods=['PUT'])
@token_required
@role_required('super_admin')
def update_school_detail(school_id):
    """Mettre à jour une école"""
    try:
        school = School.query.get(school_id)
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        data = request.get_json()
        
        school.nom = data.get('nom', school.nom)
        school.province = data.get('province', school.province)
        school.ville = data.get('ville', school.ville)
        school.email = data.get('email', school.email)
        school.telephone = data.get('telephone', school.telephone)
        school.statut = data.get('statut', school.statut)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'École mise à jour avec succès'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/config', methods=['GET'])
@token_required
@role_required('super_admin')
def get_system_config():
    try:
        config = SystemSettings.query.first()
        
        if not config:
            return jsonify({
                'success': True,
                'nomPlateforme': 'EduCongo',
                'emailContact': '',
                'editionPlateforme': '',
                'validiteMatricule': 2,
                'activationPaiement': True,
                'forceMdp': 'moyen',
                'sessionTimeout': 60
            }), 200
        
        return jsonify({
            'success': True,
            'nomPlateforme': config.nom_plateforme,
            'emailContact': config.email_contact,
            'editionPlateforme': config.edition_plateforme,
            'validiteMatricule': config.validite_matricule,
            'activationPaiement': config.activation_paiement,
            'forceMdp': config.force_mdp,
            'sessionTimeout': config.session_timeout
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    
@app.route('/api/superadmin/payments/validated', methods=['GET'])
@token_required
@role_required('super_admin')
def get_validated_payments():
    """Récupérer les paiements validés"""
    try:
        # Pour l'instant, retourner une liste vide
        return jsonify({
            'success': True,
            'payments': []
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/payments/history', methods=['GET'])
@token_required
@role_required('super_admin')
def get_payment_history():
    """Récupérer l'historique des paiements"""
    try:
        start_date = request.args.get('start')
        end_date = request.args.get('end')
        school_id = request.args.get('school_id')
        
        # Pour l'instant, retourner une liste vide
        return jsonify({
            'success': True,
            'payments': []
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/payments/report', methods=['GET'])
@token_required
@role_required('super_admin')
def get_payment_report():
    """Générer un rapport de paiement"""
    try:
        start_date = request.args.get('start')
        end_date = request.args.get('end')
        
        # Données fictives pour le moment
        return jsonify({
            'success': True,
            'total_revenue': 15000,
            'pending_amount': 5000,
            'month_revenue': 2500,
            'avg_payment': 120,
            'chart_data': {
                'labels': ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun'],
                'data': [1200, 1900, 1500, 2500, 2200, 3000]
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    

@app.route('/api/superadmin/config', methods=['PUT'])
@token_required
@role_required('super_admin')
def update_system_config():
    try:
        data = request.get_json()
        
        config = SystemSettings.query.first()
        if not config:
            config = SystemSettings()
            db.session.add(config)
        
        config.nom_plateforme = data.get('nomPlateforme')
        config.email_contact = data.get('emailContact')
        config.edition_plateforme = data.get('editionPlateforme')
        config.validite_matricule = data.get('validiteMatricule')
        config.activation_paiement = data.get('activationPaiement')
        config.force_mdp = data.get('forceMdp')
        config.session_timeout = data.get('sessionTimeout')
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Configuration mise à jour'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    
# ==================== ROUTES SUPER ADMIN MANQUANTES ====================

@app.route('/api/superadmin/schools/<int:school_id>/admins', methods=['GET'])
@token_required
@role_required('super_admin')
def get_school_admins(school_id):
    """Récupérer les administrateurs d'une école spécifique"""
    try:
        school = School.query.get(school_id)
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        admins = User.query.filter_by(
            role='school_admin',
            school_matricule=school.matricule
        ).all()
        
        admins_list = []
        for admin in admins:
            admins_list.append({
                'id': admin.id,
                'nom': f"{admin.prenom} {admin.nom}",
                'matricule': admin.matricule,
                'contact_info': admin.contact_info,
                'nom_ecole': admin.nom_ecole,
                'is_active': admin.is_active,
                'telephone': admin.contact_info
            })
        
        return jsonify({
            'success': True,
            'admins': admins_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/support/messages', methods=['GET'])
@token_required
@role_required('super_admin')
def get_all_support_messages():
    """Récupérer tous les messages de support"""
    try:
        messages = SupportMessage.query.order_by(SupportMessage.date.desc()).all()
        
        messages_list = []
        for message in messages:
            user = User.query.get(message.user_id) if message.user_id else None
            
            messages_list.append({
                'id': message.id,
                'expediteur': message.expediteur,
                'email': message.email,
                'sujet': message.sujet,
                'message': message.message,
                'date': message.date.strftime('%Y-%m-%d %H:%M'),
                'lu': message.lu,
                'repondu': message.repondu,
                'user_nom': f"{user.prenom} {user.nom}" if user else "Anonyme"
            })
        
        return jsonify({
            'success': True,
            'messages': messages_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/support/messages/<int:message_id>', methods=['GET'])
@token_required
@role_required('super_admin')
def get_support_message_detail(message_id):
    """Récupérer le détail d'un message de support"""
    try:
        message = SupportMessage.query.get(message_id)
        if not message:
            return jsonify({'success': False, 'error': 'Message non trouvé'}), 404
        
        user = User.query.get(message.user_id) if message.user_id else None
        
        return jsonify({
            'success': True,
            'message': {
                'id': message.id,
                'expediteur': message.expediteur,
                'email': message.email,
                'sujet': message.sujet,
                'message': message.message,
                'date': message.date.strftime('%Y-%m-%d %H:%M'),
                'lu': message.lu,
                'repondu': message.repondu,
                'user_nom': f"{user.prenom} {user.nom}" if user else "Anonyme",
                'user_id': message.user_id
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/support/messages/<int:message_id>/read', methods=['POST'])
@token_required
@role_required('super_admin')
def mark_support_message_read(message_id):
    """Marquer un message de support comme lu"""
    try:
        message = SupportMessage.query.get(message_id)
        if not message:
            return jsonify({'success': False, 'error': 'Message non trouvé'}), 404
        
        message.lu = True
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Message marqué comme lu'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/support/messages/<int:message_id>/reply', methods=['POST'])
@token_required
@role_required('super_admin')
def reply_to_support_message(message_id):
    """Répondre à un message de support"""
    try:
        data = request.get_json()
        subject = data.get('subject')
        message_text = data.get('message')
        
        if not subject or not message_text:
            return jsonify({'success': False, 'error': 'Sujet et message requis'}), 400
        
        original_message = SupportMessage.query.get(message_id)
        if not original_message:
            return jsonify({'success': False, 'error': 'Message non trouvé'}), 404
        
        # Marquer comme répondu
        original_message.repondu = True
        original_message.lu = True
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Réponse envoyée avec succès'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/payments/pending', methods=['GET'])
@token_required
@role_required('super_admin')
def get_pending_payments():
    """Récupérer les paiements en attente"""
    try:
        # Pour l'instant, retourner une liste vide car le modèle n'existe pas
        # Dans une version future, créer un modèle Payment
        return jsonify({
            'success': True,
            'payments': []
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/payments/<int:payment_id>/validate', methods=['POST'])
@token_required
@role_required('super_admin')
def validate_payment(payment_id):
    """Valider un paiement"""
    try:
        # Pour l'instant, simuler la validation
        return jsonify({
            'success': True,
            'message': 'Paiement validé avec succès'
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/users/<int:user_id>', methods=['GET'])
@token_required
@role_required('super_admin')
def get_user_detail(user_id):
    """Récupérer les détails d'un utilisateur"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'error': 'Utilisateur non trouvé'}), 404
        
        return jsonify({
            'success': True,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/users/<int:user_id>', methods=['PUT'])
@token_required
@role_required('super_admin')
def update_user(user_id):
    """Mettre à jour un utilisateur"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'error': 'Utilisateur non trouvé'}), 404
        
        data = request.get_json()
        
        user.nom = data.get('nom', user.nom)
        user.prenom = data.get('prenom', user.prenom)
        user.contact_info = data.get('contact_info', user.contact_info)
        user.is_active = data.get('is_active', user.is_active)
        user.language = data.get('language', user.language)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Utilisateur mis à jour avec succès'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/users/<int:user_id>/toggle-status', methods=['POST'])
@token_required
@role_required('super_admin')
def toggle_user_status(user_id):
    """Activer/désactiver un utilisateur"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'error': 'Utilisateur non trouvé'}), 404
        
        user.is_active = not user.is_active
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Utilisateur {"activé" if user.is_active else "désactivé"} avec succès',
            'is_active': user.is_active
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/teachers', methods=['POST'])
@token_required
@role_required('super_admin')
def create_teacher():
    """Créer un enseignant (version super admin)"""
    try:
        data = request.get_json()
        
        required_fields = ['nom', 'prenom', 'matiere', 'email', 'password', 'school_matricule', 'nom_ecole']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'error': f'Champ requis: {field}'}), 400
        
        # Vérifier que l'école existe
        school = School.query.filter_by(matricule=data.get('school_matricule')).first()
        if not school:
            return jsonify({'success': False, 'error': 'École non trouvée'}), 404
        
        # Compter les enseignants dans cette école
        teacher_count = User.query.filter_by(
            role='teacher',
            school_matricule=school.matricule
        ).count() + 1
        
        # Générer le matricule selon le format : SK01-E0001-T001
        teacher_matricule = f"{school.matricule}-T{teacher_count:03d}"
        
        # Vérifier que le matricule n'existe pas déjà
        while User.query.filter_by(matricule=teacher_matricule).first():
            teacher_count += 1
            teacher_matricule = f"{school.matricule}-T{teacher_count:03d}"
        
        teacher_user = User(
            matricule=teacher_matricule,
            role='teacher',
            nom=data.get('nom'),
            prenom=data.get('prenom'),
            contact_info=data.get('email'),
            school_matricule=school.matricule,
            nom_ecole=school.nom,
            is_active=True,
            language='fr'
        )
        teacher_user.set_password(data.get('password'))
        
        db.session.add(teacher_user)
        db.session.flush()
        
        teacher_profile = Teacher(
            user_id=teacher_user.id,
            matiere=data.get('matiere'),
            classes='[]'
        )
        db.session.add(teacher_profile)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Enseignant créé avec succès',
            'teacher_id': teacher_user.id,
            'matricule': teacher_matricule
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/school-admins', methods=['POST'])
@token_required
@role_required('super_admin')
def create_school_admin():
    """Créer un administrateur d'école"""
    try:
        data = request.get_json()
        
        required_fields = ['nom', 'prenom', 'email', 'password', 'school_matricule', 'nom_ecole']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'error': f'Champ requis: {field}'}), 400
        
        # Générer un matricule
        admin_matricule = f"{data.get('school_matricule')}-ADM"
        
        admin_user = User(
            matricule=admin_matricule,
            role='school_admin',
            nom=data.get('nom'),
            prenom=data.get('prenom'),
            contact_info=data.get('email'),
            school_matricule=data.get('school_matricule'),
            nom_ecole=data.get('nom_ecole'),
            is_active=True,
            language='fr'
        )
        admin_user.set_password(data.get('password'))
        
        db.session.add(admin_user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Administrateur créé avec succès',
            'admin_id': admin_user.id,
            'matricule': admin_matricule
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/config/reset', methods=['POST'])
@token_required
@role_required('super_admin')
def reset_system_config():
    """Réinitialiser la configuration système aux valeurs par défaut"""
    try:
        config = SystemSettings.query.first()
        if config:
            db.session.delete(config)
        
        default_config = SystemSettings(
            nom_plateforme='EduCongo',
            email_contact='contact@educongo.cd',
            edition_plateforme='Édition Standard',
            validite_matricule=2,
            activation_paiement=True,
            force_mdp='moyen',
            session_timeout=60
        )
        
        db.session.add(default_config)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Configuration réinitialisée aux valeurs par défaut'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/backup/manual', methods=['POST'])
@token_required
@role_required('super_admin')
def create_manual_backup():
    """Créer une sauvegarde manuelle"""
    try:
        # Simuler la sauvegarde pour l'instant
        backup_date = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = f'backup_{backup_date}.db'
        
        return jsonify({
            'success': True,
            'message': f'Sauvegarde créée: {backup_name}',
            'backup_name': backup_name
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/backup/list', methods=['GET'])
@token_required
@role_required('super_admin')
def list_backups():
    """Lister les sauvegardes disponibles"""
    try:
        # Simuler la liste des sauvegardes
        backups = [
            {'id': 1, 'name': 'backup_20241201_143022.db', 'date': '2024-12-01 14:30:22', 'size': '2.4 MB'},
            {'id': 2, 'name': 'backup_20241115_093015.db', 'date': '2024-11-15 09:30:15', 'size': '2.3 MB'},
            {'id': 3, 'name': 'backup_20241101_101500.db', 'date': '2024-11-01 10:15:00', 'size': '2.2 MB'}
        ]
        
        return jsonify({
            'success': True,
            'backups': backups
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/backup/restore/<int:backup_id>', methods=['POST'])
@token_required
@role_required('super_admin')
def restore_backup(backup_id):
    """Restaurer une sauvegarde"""
    try:
        # Simuler la restauration
        return jsonify({
            'success': True,
            'message': f'Sauvegarde {backup_id} restaurée avec succès'
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/logs', methods=['GET'])
@token_required
@role_required('super_admin')
def get_system_logs():
    """Récupérer les journaux système"""
    try:
        # Simuler les journaux
        logs = [
            {'timestamp': '2024-12-01 14:30:22', 'level': 'INFO', 'message': 'Sauvegarde automatique effectuée'},
            {'timestamp': '2024-12-01 14:25:10', 'level': 'INFO', 'message': 'Nouvelle école créée: Institut Primaire de Bukavu'},
            {'timestamp': '2024-12-01 14:20:05', 'level': 'WARNING', 'message': 'Tentative de connexion échouée pour utilisateur: test123'},
            {'timestamp': '2024-12-01 14:15:30', 'level': 'INFO', 'message': 'Paiement validé: $100.00 - École Test'},
        ]
        
        return jsonify({
            'success': True,
            'logs': logs
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/classes/<int:class_id>/generate-matricules', methods=['POST'])
@token_required
@role_required('super_admin')
def generate_matricules_for_class(class_id):
    """Générer les matricules pour une classe"""
    try:
        classe = Classe.query.get(class_id)
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
        
        # Récupérer les élèves de cette classe
        students = Student.query.filter_by(code_classe=classe.code).all()
        
        updated_count = 0
        for student in students:
            user = User.query.get(student.user_id)
            if user and not user.matricule.startswith('TEMP-'):
                # Le matricule est déjà généré
                continue
            
            # Générer un matricule définitif
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if school:
                matricule = f"{school.matricule}-{classe.code}-EDU{secrets.token_hex(2).upper()}-2025"
                user.matricule = matricule
                updated_count += 1
        
        if updated_count > 0:
            db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'{updated_count} matricules générés avec succès',
            'updated_count': updated_count
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/superadmin/classes/<int:class_id>/activate-paid', methods=['POST'])
@token_required
@role_required('super_admin')
def activate_paid_accounts(class_id):
    """Activer les comptes payés d'une classe"""
    try:
        classe = Classe.query.get(class_id)
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
        
        # Récupérer les élèves de cette classe
        students = Student.query.filter_by(code_classe=classe.code).all()
        
        activated_count = 0
        for student in students:
            user = User.query.get(student.user_id)
            if user and not user.is_active:
                user.is_active = True
                activated_count += 1
        
        if activated_count > 0:
            db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'{activated_count} comptes activés avec succès',
            'activated_count': activated_count
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
    
@app.route('/api/superadmin/export/students/<int:class_id>', methods=['GET'])
@token_required
@role_required('super_admin')
def export_students_csv(class_id):
    """Exporter les élèves d'une classe en CSV"""
    try:
        classe = Classe.query.get(class_id)
        if not classe:
            return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
        
        # Récupérer les élèves de la classe
        students = Student.query.filter_by(code_classe=classe.code).all()
        
        # Préparer les données CSV
        csv_data = "Matricule,Nom,Prénom,Date de naissance,Tuteur,Contact,Statut\n"
        
        for student in students:
            user = User.query.get(student.user_id)
            if user:
                csv_data += f'"{user.matricule}","{user.nom}","{user.prenom}",'
                csv_data += f'"{user.date_naissance.strftime("%d/%m/%Y") if user.date_naissance else ""}",'
                csv_data += f'"{student.nom_tuteur}","{user.contact_info}","{"Actif" if user.is_active else "Inactif"}"\n'
        
        # Créer le fichier CSV temporaire
        filename = f'eleves_{classe.code}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(csv_data)
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=f'eleves_{classe.code}.csv',
            mimetype='text/csv'
        )
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    
@app.route('/api/superadmin/export/payments', methods=['GET'])
@token_required
@role_required('super_admin')
def export_payments_history():
    """Exporter l'historique des paiements en CSV"""
    try:
        start_date = request.args.get('start')
        end_date = request.args.get('end')
        school_id = request.args.get('school_id')
        
        # Préparer les données CSV
        csv_data = "Date,École,Montant,Type,Statut,Référence\n"
        
        # Pour l'instant, données fictives
        csv_data += '2024-12-01,Institut Primaire de Bukavu,100,Abonnement annuel,Validé,PAY-12345\n'
        csv_data += '2024-11-15,Collège Moderne de Goma,150,Abonnement annuel,Validé,PAY-12346\n'
        csv_data += '2024-11-01,École Secondaire de Kinshasa,120,Abonnement annuel,En attente,PAY-12347\n'
        
        # Créer le fichier CSV temporaire
        filename = f'paiements_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(csv_data)
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name='historique_paiements.csv',
            mimetype='text/csv'
        )
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES SUPPORT & FAQ ====================
@app.route('/api/support/faq', methods=['GET'])
def get_faq():
    """Questions fréquentes"""
    try:
        faqs = FAQ.query.order_by(FAQ.ordre, FAQ.id).all()
        
        faqs_list = []
        for faq in faqs:
            faqs_list.append({
                'id': faq.id,
                'question': faq.question,
                'reponse': faq.reponse,
                'categorie': faq.categorie
            })
        
        return jsonify({
            'success': True,
            'faqs': faqs_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/support/faq', methods=['POST'])
@token_required
@role_required('super_admin')
def create_faq():
    """Créer une FAQ"""
    try:
        data = request.get_json()
        
        required_fields = ['question', 'reponse']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'success': False, 'error': f'Champ requis: {field}'}), 400
        
        faq = FAQ(
            question=data.get('question'),
            reponse=data.get('reponse'),
            categorie=data.get('categorie'),
            ordre=data.get('ordre', 0)
        )
        
        db.session.add(faq)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'FAQ créée avec succès',
            'faq_id': faq.id
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/support/faq/<int:faq_id>', methods=['GET'])
@token_required
def get_faq_detail(faq_id):
    """Récupérer le détail d'une FAQ"""
    try:
        faq = FAQ.query.get(faq_id)
        if not faq:
            return jsonify({'success': False, 'error': 'FAQ non trouvée'}), 404
        
        return jsonify({
            'success': True,
            'faq': {
                'id': faq.id,
                'question': faq.question,
                'reponse': faq.reponse,
                'categorie': faq.categorie,
                'ordre': faq.ordre
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/support/faq/<int:faq_id>', methods=['PUT', 'DELETE'])
@token_required
@role_required('super_admin')
def update_delete_faq(faq_id):
    """Mettre à jour ou supprimer une FAQ"""
    try:
        faq = FAQ.query.get(faq_id)
        if not faq:
            return jsonify({'success': False, 'error': 'FAQ non trouvée'}), 404
        
        if request.method == 'PUT':
            data = request.get_json()
            
            if 'question' in data:
                faq.question = data.get('question')
            if 'reponse' in data:
                faq.reponse = data.get('reponse')
            if 'categorie' in data:
                faq.categorie = data.get('categorie')
            if 'ordre' in data:
                faq.ordre = data.get('ordre')
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'FAQ mise à jour avec succès'
            }), 200
        
        elif request.method == 'DELETE':
            db.session.delete(faq)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'FAQ supprimée avec succès'
            }), 200
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/support/requests', methods=['GET'])
@token_required
def get_support_requests():
    """Demandes de support de l'utilisateur"""
    try:
        user = User.query.get(request.user_id)
        
        requests = SupportMessage.query.filter_by(
            user_id=user.id
        ).order_by(SupportMessage.date.desc()).all()
        
        requests_list = []
        for req in requests:
            requests_list.append({
                'id': req.id,
                'sujet': req.sujet,
                'message': req.message,
                'date': req.date.strftime('%Y-%m-%d %H:%M'),
                'lu': req.lu,
                'repondu': req.repondu
            })
        
        return jsonify({
            'success': True,
            'requests': requests_list
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/support/question', methods=['POST'])
@token_required
def create_support_question():
    """Envoyer une question au support"""
    try:
        data = request.get_json()
        question = data.get('question')
        sujet = data.get('sujet', 'Question générale')
        
        if not question:
            return jsonify({'success': False, 'error': 'Question requise'}), 400
        
        user = User.query.get(request.user_id)
        
        support_msg = SupportMessage(
            expediteur=f"{user.prenom} {user.nom}",
            email=user.contact_info,
            sujet=sujet,
            message=question,
            user_id=user.id
        )
        db.session.add(support_msg)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Question envoyée',
            'id': support_msg.id
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES STATISTIQUES ====================
@app.route('/api/stats', methods=['GET'])
def get_stats():
    try:
        stats = {
            'eleves': User.query.filter_by(role='student', is_active=True).count(),
            'enseignants': User.query.filter_by(role='teacher', is_active=True).count(),
            'ecoles': School.query.filter_by(statut='Active').count(),
            'resultats': Result.query.count(),
            'success': True
        }
        
        return jsonify(stats), 200
        
    except Exception as e:
        log_error("Erreur de statistiques", str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ==================== ROUTES COMPLEMENTAIRES ====================
@app.route('/api/schools', methods=['GET'])
def get_schools():
    try:
        schools = School.query.filter_by(statut='Active').all()
        return jsonify([s.to_dict() for s in schools]), 200
    except Exception as e:
        log_error("Erreur de récupération des écoles", str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500    


@app.route('/api/get-dashboard-url', methods=['GET'])
@token_required
def get_dashboard_url():
    """Retourne l'URL du dashboard selon le rôle de l'utilisateur"""
    try:
        user = User.query.get(request.user_id)
        
        if user.role == 'student':
            return jsonify({
                'success': True,
                'dashboard_url': '/Eleves.html',
                'role': 'student'
            }), 200
        elif user.role == 'teacher':
            return jsonify({
                'success': True,
                'dashboard_url': '/Enseignant.html',
                'role': 'teacher'
            }), 200
        elif user.role == 'school_admin':
            return jsonify({
                'success': True,
                'dashboard_url': '/Ecole.html',
                'role': 'school_admin'
            }), 200
        elif user.role == 'super_admin':
            return jsonify({
                'success': True,
                'dashboard_url': '/super admn.html',
                'role': 'super_admin'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Rôle utilisateur inconnu'
            }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/user/notifications/settings', methods=['POST'])
@token_required
def update_user_notifications():
    """Activer/désactiver les notifications"""
    try:
        data = request.get_json()
        enabled = data.get('enabled')
        
        user = User.query.get(request.user_id)
        user.notifications_enabled = enabled
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Préférences de notifications mises à jour'
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES NOTIFICATIONS (COMPLÉMENTAIRES) ====================

@app.route('/api/notifications/mark-all-read', methods=['POST'])
@token_required
def mark_all_notifications_read():
    """Marquer toutes les notifications comme lues"""
    try:
        user = User.query.get(request.user_id)
        
        Notification.query.filter_by(user_id=user.id, lue=False).update({'lue': True})
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Toutes les notifications marquées comme lues'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500    

# ==================== ROUTES D'INSCRIPTION ====================
# Dans app-1.py

@app.route('/api/inscription/etape1', methods=['POST'])
def inscription_etape1():
    """Vérification de l'existence de l'élève créé par l'admin"""
    try:
        data = request.get_json()
        
        # 1. Nettoyage des données reçues (strip enlève les espaces, lower met en minuscule)
        nom_input = data.get('nom', '').strip()
        postnom_input = data.get('postnom', '').strip()
        prenom_input = data.get('prenom', '').strip()
        nom_ecole = data.get('nomEcole')
        
        print(f"🔍 TENTATIVE INSCRIPTION: Nom='{nom_input}', Post='{postnom_input}', Pre='{prenom_input}', Ecole='{nom_ecole}'")
        # 2. Trouver l'école d'abord
        ecole = School.query.filter_by(nom=nom_ecole).first()
        if not ecole:
            print("❌ École non trouvée")
            return jsonify({
                'success': False,
                'message': "Cette école n'existe pas dans notre système."
            }), 404

        print(f"✅ École trouvée: {ecole.nom} (Matricule: {ecole.matricule})")

        # 3. CHERCHER L'ÉLÈVE (Comparaison insensible à la casse)
        # On utilise func.lower() pour comparer en minuscules des deux côtés
        existing_user = User.query.filter(
            func.lower(User.nom) == nom_input.lower(),
            func.lower(User.postnom) == postnom_input.lower(),
            func.lower(User.prenom) == prenom_input.lower(),
            User.school_matricule == ecole.matricule,
            User.role == 'student'
        ).first()

        # --- DIAGNOSTIC (Si l'élève n'est pas trouvé, on cherche pourquoi) ---
        if not existing_user:
            # On cherche s'il existe au moins quelqu'un avec ce nom de famille dans cette école
            partial_match = User.query.filter(
                func.lower(User.nom) == nom_input.lower(),
                User.school_matricule == ecole.matricule,
                User.role == 'student'
            ).first()
            
            if partial_match:
                print(f"⚠️ PROCHE CORRESPONDANCE TROUVÉE EN BASE: Nom='{partial_match.nom}', Post='{partial_match.postnom}', Pre='{partial_match.prenom}'")
                print("   -> L'erreur vient probablement du Prénom ou du Postnom qui diffère.")
            else:
                print("❌ Aucune correspondance, même partielle, trouvée dans cette école.")

            return jsonify({
                'success': False, 
                'message': "Aucun élève trouvé. Vérifiez l'orthographe (Nom, Postnom, Prénom) identique à celle enregistrée par l'école."
            }), 404

        # 4. VÉRIFIER SI LE COMPTE EST DÉJÀ ACTIVÉ
        policy_check = PrivacyPolicyAcceptance.query.filter_by(user_id=existing_user.id).first()
        # On vérifie aussi si le mot de passe a été changé (différent du défaut 'eleve123')
        # Note: ceci est une vérification supplémentaire de sécurité
        # --- AVANT (Bloquant) ---

        # --- APRÈS (Autorise la suite) ---
        if existing_user:
            # On ne bloque plus si l'utilisateur est déjà actif. 
            # Le fait de le trouver confirme que ses informations existent déjà.
            pending = PendingInscription.query.filter_by(user_id=existing_user.id).first()
            if not pending:
                pending = PendingInscription(user_id=existing_user.id, etape=1)
                db.session.add(pending)
            
            pending.data = json.dumps({'etape1': data}) # Sauvegarde les infos de l'étape 1
            pending.etape = 1
            db.session.commit()
            
            return jsonify({
                'success': True, 
                'message': 'Élève reconnu dans le système. Veuillez confirmer votre classe à l\'étape suivante.',
                'next_step': 2,
                'user_id': existing_user.id
            }), 200
        
    except Exception as e:
        db.session.rollback()
        log_error("Erreur étape 1 vérification", str(e))
        return jsonify({
            'success': False,
            'message': "Erreur serveur lors de la vérification.",
            'error': str(e)
        }), 500

# ==================== ROUTE D'INSCRIPTION AMÉLIORÉE ====================
@app.route('/api/inscription/etape2', methods=['POST'])
def inscription_etape2_check_class():
    try:
        data = request.get_json()
        
        # --- AJOUTER CES LIGNES POUR RÉCUPÉRER LES DONNÉES ---
        user_id = data.get('user_id')
        code_classe_selectionne = data.get('code_classe')
        # ----------------------------------------------------

        if not user_id:
            return jsonify({'success': False, 'message': "ID utilisateur manquant."}), 400

        # Chercher le profil de l'élève
        student_profile = Student.query.filter_by(user_id=user_id).first()
        
        if not student_profile:
            return jsonify({'success': False, 'message': "Profil élève introuvable."}), 404

        # Comparaison de la classe (Sécurité)
        if student_profile.code_classe != code_classe_selectionne:
            return jsonify({
                'success': False, 
                'message': "❌ La classe sélectionnée ne correspond pas à celle de votre dossier scolaire."
            }), 400

        # Mise à jour du suivi de l'inscription
        pending = PendingInscription.query.filter_by(user_id=user_id).first()
        if pending:
            pending_data = json.loads(pending.data)
            pending_data['etape2'] = data
            pending.data = json.dumps(pending_data)
            pending.etape = 2
            db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': 'Classe vérifiée avec succès.',
            'next_step': 3,
            'user_id': user_id
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f"Erreur serveur: {str(e)}"}), 500
    
# ==================== ROUTES POUR LES CLASSES PAR ÉCOLE ====================

@app.route('/api/school/<school_matricule>/classes', methods=['GET'])
def get_classes_by_school(school_matricule):
    """Récupérer les classes d'une école spécifique"""
    try:
        school = School.query.filter_by(matricule=school_matricule).first()
        if not school:
            return jsonify({
                'success': False,
                'error': 'École non trouvée'
            }), 404
        
        classes = Classe.query.filter_by(school_id=school.id).order_by(Classe.nom).all()
        
        classes_list = []
        for classe in classes:
            classes_list.append({
                'id': classe.id,
                'code': classe.code,
                'nom': classe.nom,
                'niveau': classe.niveau,
                'teacher_id': classe.teacher_id  # Correction: enseignant_id -> teacher_id
            })
        
        return jsonify({
            'success': True,
            'school': {
                'id': school.id,
                'nom': school.nom,
                'matricule': school.matricule
            },
            'classes': classes_list,
            'count': len(classes_list)
        }), 200
        
    except Exception as e:
        log_error("Erreur récupération classes", str(e))
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/classes/available/<school_matricule>', methods=['GET'])
def get_available_classes(school_matricule):
    """Récupérer les classes disponibles pour l'inscription"""
    try:
        school = School.query.filter_by(matricule=school_matricule).first()
        if not school:
            return jsonify({
                'success': False,
                'error': 'École non trouvée'
            }), 404
        
        classes = Classe.query.filter_by(school_id=school.id).order_by(Classe.code).all()
        
        classes_list = []
        for classe in classes:
            # Compter les élèves dans cette classe
            student_count = Student.query.filter_by(code_classe=classe.code).count()
            
            classes_list.append({
                'id': classe.id,
                'code': classe.code,
                'nom': classe.nom,
                'niveau': classe.niveau,
                'student_count': student_count,
                'capacity': 40,  # Capacité par défaut
                'available': student_count < 40  # Places disponibles
            })
        
        return jsonify({
            'success': True,
            'classes': classes_list,
            'school_name': school.nom
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/inscription/etape3', methods=['POST'])
def inscription_etape3_update():
    """Mettre à jour le mot de passe de l'utilisateur existant"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        password = data.get('password')
        confirm = data.get('confirmPassword')
        
        # ... (Validations de mot de passe identiques) ...
        if password != confirm:
             return jsonify({'success': False, 'message': 'Mots de passe non identiques'}), 400

        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'message': 'Utilisateur introuvable'}), 404
            
        # MISE À JOUR DU MOT DE PASSE
        user.set_password(password)
        
        # Gestion photo de profil (optionnel, comme avant)
        profile_pic = data.get('profile_pic')
        if profile_pic:
            user.profile_pic = profile_pic

        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': 'Mot de passe défini avec succès.', 
            'next_step': 4
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500
    

@app.route('/api/inscription/etape4', methods=['POST'])
def inscription_etape4_finalize():
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        contact = data.get('contactInfo')
        
        user = User.query.get(user_id)
        user.contact_info = contact
        user.is_active = True # On s'assure qu'il est actif maintenant
        
        # Nettoyage
        PendingInscription.query.filter_by(user_id=user_id).delete()
        
        # Token pour connexion immédiate
        token = generate_jwt_token(user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Inscription terminée !',
            'matricule': user.matricule,
            'token': token
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/inscription/check', methods=['GET'])
def check_inscription_status():
    """Vérifier l'état d'une inscription en cours"""
    try:
        user_id = request.args.get('user_id')
        matricule = request.args.get('matricule')
        
        user = None
        
        if user_id:
            user = User.query.get(user_id)
        elif matricule:
            user = User.query.filter_by(matricule=matricule).first()
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Utilisateur non trouvé.'
            }), 404
        
        pending = PendingInscription.query.filter_by(user_id=user.id).first()
        
        return jsonify({
            'success': True,
            'user_id': user.id,
            'matricule': user.matricule,
            'is_active': user.is_active,
            'has_pending': pending is not None,
            'current_step': pending.etape if pending else 0,
            'is_complete': user.is_active and pending is None
        }), 200
        
    except Exception as e:
        log_error("Erreur vérification inscription", str(e))
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

# ==================== ROUTES DE DIAGNOSTIC ====================
@app.route('/api/debug/school-data', methods=['GET'])
@token_required
def debug_school_data():
    """Route de diagnostic pour vérifier les données d'école"""
    try:
        user = User.query.get(request.user_id)
        
        data = {
            'user': {
                'id': user.id,
                'matricule': user.matricule,
                'role': user.role,
                'school_matricule': user.school_matricule,
                'nom_ecole': user.nom_ecole,
                'is_active': user.is_active
            },
            'school': None,
            'announcements': [],
            'teachers': [],
            'students': []
        }
        
        # Vérifier l'école
        if user.school_matricule:
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if school:
                data['school'] = {
                    'id': school.id,
                    'nom': school.nom,
                    'matricule': school.matricule,
                    'statut': school.statut
                }
                
                # Annonces de l'école
                announcements = Announcement.query.filter_by(school_id=school.id).all()
                data['announcements'] = [{
                    'id': a.id,
                    'titre': a.titre,
                    'date': a.date.strftime('%Y-%m-%d'),
                    'author_id': a.author_id
                } for a in announcements]
        
        return jsonify({
            'success': True,
            'debug': data,
            'message': 'Données de diagnostic'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'trace': traceback.format_exc()
        }), 500

# ==================== ROUTES POUR UPLOAD DE FICHIERS ====================

@app.route('/api/uploads/<path:filename>')
def serve_uploaded_file(filename):
    """Servir les fichiers uploadés"""
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    except:
        return jsonify({'success': False, 'error': 'Fichier non trouvé'}), 404

@app.route('/api/resources/upload-file', methods=['POST'])
@token_required
@role_required('teacher', 'school_admin')
def upload_resource_file():
    """Uploader un fichier pour une ressource"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'Aucun fichier'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'Nom de fichier vide'}), 400
        
        # Vérifier l'extension
        allowed_extensions = {'pdf', 'doc', 'docx', 'txt', 'ppt', 'pptx'}
        filename = file.filename.lower()
        if '.' not in filename or filename.rsplit('.', 1)[1] not in allowed_extensions:
            return jsonify({
                'success': False, 
                'error': 'Type de fichier non autorisé. Formats acceptés: PDF, DOC, DOCX, TXT, PPT, PPTX'
            }), 400
        
        # Vérifier la taille (max 10MB)
        file.seek(0, 2)  # Aller à la fin
        file_size = file.tell()
        file.seek(0)  # Retourner au début
        
        if file_size > 10 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'Fichier trop volumineux (max 10MB)'}), 400
        
        # Créer le nom de fichier sécurisé
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"resource_{timestamp}_{secrets.token_hex(4)}_{filename}"
        
        # Créer le dossier s'il n'existe pas
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], 'resources')
        os.makedirs(upload_path, exist_ok=True)
        
        # Sauvegarder le fichier
        file_path = os.path.join(upload_path, safe_filename)
        file.save(file_path)
        
        # Retourner l'URL du fichier
        file_url = f'/uploads/resources/{safe_filename}'
        
        return jsonify({
            'success': True,
            'message': 'Fichier uploadé avec succès',
            'file_url': file_url,
            'original_name': file.filename,
            'file_size': file_size
        }), 200
        
    except Exception as e:
        log_error("Erreur upload fichier", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/resources/create-complete', methods=['POST'])
@token_required
@role_required('teacher', 'school_admin')
def create_resource_complete():
    """Créer une ressource complète avec fichier"""
    try:
        user = User.query.get(request.user_id)
        
        # Vérifier si c'est un formulaire multipart
        if request.content_type.startswith('multipart/form-data'):
            titre = request.form.get('titre')
            description = request.form.get('description', '')
            classe_id = request.form.get('classe_id')
            fichier_url = request.form.get('fichier_url', '')
            
            # Gérer l'upload de fichier
            if 'file' in request.files and request.files['file'].filename:
                file = request.files['file']
                
                # Uploader le fichier
                upload_response = upload_resource_file()
                if isinstance(upload_response, tuple):
                    # Erreur d'upload
                    return upload_response
                
                # Extraire l'URL du fichier
                try:
                    upload_data = json.loads(upload_response.get_data())
                    if upload_data.get('success'):
                        fichier_url = upload_data.get('file_url')
                except:
                    pass
        else:
            # Données JSON
            data = request.get_json()
            titre = data.get('titre')
            description = data.get('description', '')
            classe_id = data.get('classe_id')
            fichier_url = data.get('fichier_url', '')
        
        # Validation
        if not titre:
            return jsonify({'success': False, 'error': 'Titre requis'}), 400
        
        # Vérifier la classe
        if classe_id:
            classe = Classe.query.get(classe_id)
            if not classe:
                return jsonify({'success': False, 'error': 'Classe non trouvée'}), 404
            
            # Vérifier que l'enseignant a accès à cette classe
            teacher = Teacher.query.filter_by(user_id=user.id).first()
            if teacher and teacher.classes:
                classes_list = json.loads(teacher.classes)
                if classe.code not in classes_list and user.role != 'school_admin':
                    return jsonify({'success': False, 'error': 'Accès refusé à cette classe'}), 403
        
        # Créer la ressource
        resource = Resource(
            titre=titre,
            description=description,
            fichier_url=fichier_url,
            teacher_id=user.id,  # Correction: enseignant_id -> teacher_id
            classe_id=classe_id
        )
        
        db.session.add(resource)
        db.session.flush()
        
        # Créer des notifications pour les élèves
        if resource.classe_id:
            classe = Classe.query.get(resource.classe_id)
            if classe:
                students = Student.query.filter_by(code_classe=classe.code).all()
                for student in students:
                    create_notification(
                        student.user_id,
                        'Nouvelle ressource disponible',
                        f"Une nouvelle ressource a été publiée: {titre}",
                        'ressource',
                        f'/resources/{resource.id}'
                    )
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Ressource créée avec succès',
            'resource_id': resource.id,
            'resource': {
                'id': resource.id,
                'titre': resource.titre,
                'description': resource.description,
                'fichier_url': resource.fichier_url,
                'date': resource.date.strftime('%Y-%m-%d %H:%M'),
                'teacher_id': resource.teacher_id,
                'classe_id': resource.classe_id
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        log_error("Erreur création ressource complète", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/resources/<int:resource_id>', methods=['GET'])
@token_required
def get_resource_detail(resource_id):
    """Récupérer les détails d'une ressource spécifique"""
    try:
        user = User.query.get(request.user_id)
        resource = Resource.query.get(resource_id)
        
        if not resource:
            return jsonify({'success': False, 'error': 'Ressource non trouvée'}), 404
        
        # Vérifier les permissions
        if user.role == 'student':
            student = Student.query.filter_by(user_id=user.id).first()
            if student and resource.classe_id:
                classe = Classe.query.get(resource.classe_id)
                if classe and student.code_classe != classe.code:
                    return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        elif user.role == 'teacher':
            if resource.teacher_id != user.id:
                teacher = Teacher.query.filter_by(user_id=user.id).first()
                if teacher and teacher.classes and resource.classe_id:
                    classe = Classe.query.get(resource.classe_id)
                    if classe and classe.code not in json.loads(teacher.classes):
                        return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        teacher = User.query.get(resource.teacher_id)
        classe = Classe.query.get(resource.classe_id) if resource.classe_id else None
        
        return jsonify({
            'success': True,
            'resource': {
                'id': resource.id,
                'titre': resource.titre,
                'description': resource.description,
                'fichier_url': resource.fichier_url,
                'date': resource.date.strftime('%Y-%m-%d %H:%M'),
                'teacher': {
                    'id': teacher.id,
                    'nom': f"{teacher.prenom} {teacher.nom}",
                    'matiere': teacher.teacher_data[0].matiere if teacher.teacher_data else None
                },
                'classe': {
                    'id': classe.id,
                    'code': classe.code,
                    'nom': classe.nom
                } if classe else None,
                'can_download': True
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/resources/<int:resource_id>', methods=['DELETE'])
@token_required
def delete_resource(resource_id):
    """Supprimer une ressource"""
    try:
        user = User.query.get(request.user_id)
        resource = Resource.query.get_or_404(resource_id)
        
        # Vérifier que l'utilisateur est l'auteur de la ressource ou un admin
        if user.role != 'teacher' or (user.role == 'teacher' and resource.teacher_id != user.id):
            return jsonify({'success': False, 'error': 'Accès non autorisé'}), 403
        
        # Supprimer le fichier physique
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'resources', 
                               resource.fichier_url.split('/')[-1])
        if os.path.exists(filepath):
            os.remove(filepath)
        
        # Supprimer de la base de données
        db.session.delete(resource)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Ressource supprimée avec succès'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/resources/<int:resource_id>/download', methods=['GET'])
@token_required
def download_resource(resource_id):
    """Télécharger une ressource"""
    try:
        user = User.query.get(request.user_id)
        resource = Resource.query.get(resource_id)
        
        if not resource:
            return jsonify({'success': False, 'error': 'Ressource non trouvée'}), 404
        
        if not resource.fichier_url:
            return jsonify({'success': False, 'error': 'Fichier non disponible'}), 404
        
        # Vérifier les permissions
        if user.role == 'student':
            student = Student.query.filter_by(user_id=user.id).first()
            if student and resource.classe_id:
                classe = Classe.query.get(resource.classe_id)
                if classe and student.code_classe != classe.code:
                    return jsonify({'success': False, 'error': 'Accès refusé'}), 403
        
        # Extraire le nom du fichier
        filename = resource.fichier_url.split('/')[-1]
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'resources', filename)
        
        if not os.path.exists(filepath):
            return jsonify({'success': False, 'error': 'Fichier introuvable sur le serveur'}), 404
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=f"{resource.titre}_{filename}"
        )
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES POUR LES ÉLÈVES VOIR RESSOURCES ====================
@app.route('/api/student/resources/available', methods=['GET'])
@token_required
@role_required('student')
def get_available_resources_for_student():
    """Récupérer toutes les ressources disponibles pour un élève"""
    try:
        user = User.query.get(request.user_id)
        student = Student.query.filter_by(user_id=user.id).first()
        
        if not student:
            return jsonify({'success': False, 'error': 'Profil étudiant non trouvé'}), 404
        
        # Ressources pour la classe de l'élève
        classe = Classe.query.filter_by(code=student.code_classe).first()
        
        if not classe:
            return jsonify({'success': True, 'resources': [], 'message': 'Aucune classe assignée'}), 200
        
        # Ressources spécifiques à la classe
        class_resources = Resource.query.filter_by(classe_id=classe.id).all()
        
        # Ressources générales (sans classe spécifique) de l'école
        school_teachers = User.query.filter_by(
            school_matricule=user.school_matricule,
            role='teacher'
        ).all()
        
        teacher_ids = [t.id for t in school_teachers]
        
        general_resources = Resource.query.filter(
            Resource.teacher_id.in_(teacher_ids),
            Resource.classe_id.is_(None)
        ).all()
        
        # Combiner les ressources
        all_resources = class_resources + general_resources
        
        resources_list = []
        for resource in all_resources:
            teacher = User.query.get(resource.teacher_id)
            resource_classe = Classe.query.get(resource.classe_id) if resource.classe_id else None
            
            resources_list.append({
                'id': resource.id,
                'titre': resource.titre,
                'description': getattr(resource, 'description', ''),
                'fichier_url': resource.fichier_url,
                'date': resource.date.strftime('%Y-%m-%d %H:%M') if resource.date else 'Date inconnue',
                'teacher': f"{teacher.prenom} {teacher.nom}" if teacher else "Inconnu",
                'classe': resource_classe.nom if resource_classe else "Toutes classes",
                'matiere': teacher.teacher_data[0].matiere if teacher and teacher.teacher_data else "Inconnue",
                'can_download': True
            })
        
        return jsonify({
            'success': True,
            'resources': resources_list,
            'count': len(resources_list),
            'student_class': student.code_classe
        }), 200
        
    except Exception as e:
        log_error("Erreur récupération ressources élève", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTE POUR LES ÉLÈVES TÉLÉCHARGER RESSOURCES ====================
@app.route('/api/student/resources/<int:resource_id>/download', methods=['GET'])
@token_required
@role_required('student')
def student_download_resource(resource_id):
    """Permettre à un élève de télécharger une ressource"""
    try:
        user = User.query.get(request.user_id)
        student = Student.query.filter_by(user_id=user.id).first()
        resource = Resource.query.get(resource_id)
        
        if not resource:
            return jsonify({'success': False, 'error': 'Ressource non trouvée'}), 404
        
        if not student:
            return jsonify({'success': False, 'error': 'Profil étudiant non trouvé'}), 404
        
        # Vérifier si l'élève a accès à cette ressource
        if resource.classe_id:
            # Si la ressource est pour une classe spécifique
            classe = Classe.query.get(resource.classe_id)
            if classe and student.code_classe != classe.code:
                return jsonify({'success': False, 'error': 'Accès refusé à cette ressource'}), 403
        
        # Vérifier si la ressource est générale (pas de classe spécifique)
        if not resource.classe_id:
            # Vérifier que l'enseignant est de la même école
            teacher = User.query.get(resource.teacher_id)
            if teacher and teacher.school_matricule != user.school_matricule:
                return jsonify({'success': False, 'error': 'Accès refusé à cette ressource'}), 403
        
        # Extraire le nom du fichier
        if not resource.fichier_url:
            return jsonify({'success': False, 'error': 'Fichier non disponible'}), 404
        
        filename = resource.fichier_url.split('/')[-1]
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'resources', filename)
        
        if not os.path.exists(filepath):
            return jsonify({'success': False, 'error': 'Fichier introuvable sur le serveur'}), 404
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=f"{resource.titre}_{filename}"
        )
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTE POUR AFFICHER RESSOURCES VISIBLES ====================
@app.route('/api/resources/visible', methods=['GET'])
@token_required
def get_visible_resources_for_all():
    """Récupérer les ressources visibles selon le rôle"""
    try:
        user = User.query.get(request.user_id)
        
        if user.role == 'super_admin':
            # Super admin voit toutes les ressources
            resources = Resource.query.order_by(Resource.date.desc()).all()
        elif user.role == 'school_admin':
            # Admin école voit les ressources de son école
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if school:
                teachers = User.query.filter_by(
                    role='teacher',
                    school_matricule=school.matricule
                ).all()
                teacher_ids = [t.id for t in teachers]
                resources = Resource.query.filter(Resource.teacher_id.in_(teacher_ids)).all()
            else:
                resources = []
        elif user.role == 'teacher':
            # Enseignant voit ses propres ressources
            resources = Resource.query.filter_by(teacher_id=user.id).all()
        elif user.role == 'student':
            # Élève voit les ressources de sa classe et générales de son école
            student = Student.query.filter_by(user_id=user.id).first()
            if student and student.code_classe:
                classe = Classe.query.filter_by(code=student.code_classe).first()
                if classe:
                    # Ressources pour la classe
                    class_resources = Resource.query.filter_by(classe_id=classe.id).all()
                    
                    # Ressources générales de l'école
                    school_teachers = User.query.filter_by(
                        school_matricule=user.school_matricule,
                        role='teacher'
                    ).all()
                    teacher_ids = [t.id for t in school_teachers]
                    
                    general_resources = Resource.query.filter(
                        Resource.teacher_id.in_(teacher_ids),
                        Resource.classe_id.is_(None)
                    ).all()
                    
                    resources = class_resources + general_resources
                else:
                    resources = []
            else:
                resources = []
        else:
            return jsonify({'success': False, 'error': 'Rôle non autorisé'}), 403
        
        # Éliminer les doublons
        seen_ids = set()
        unique_resources = []
        for resource in resources:
            if resource.id not in seen_ids:
                seen_ids.add(resource.id)
                unique_resources.append(resource)
        
        resources_list = []
        for resource in unique_resources:
            teacher = User.query.get(resource.teacher_id)
            resource_classe = Classe.query.get(resource.classe_id) if resource.classe_id else None
            
            resources_list.append({
                'id': resource.id,
                'titre': resource.titre,
                'description': getattr(resource, 'description', ''),
                'fichier_url': resource.fichier_url,
                'date': resource.date.strftime('%Y-%m-%d %H:%M') if resource.date else 'Date inconnue',
                'teacher': f"{teacher.prenom} {teacher.nom}" if teacher else "Inconnu",
                'classe': resource_classe.nom if resource_classe else "Toutes classes",
                'matiere': teacher.teacher_data[0].matiere if teacher and teacher.teacher_data else "Inconnue",
                'can_download': True if resource.fichier_url and resource.fichier_url != "#" else False
            })
        
        return jsonify({
            'success': True,
            'resources': resources_list,
            'count': len(resources_list),
            'user_role': user.role
        }), 200
        
    except Exception as e:
        log_error("Erreur récupération ressources visibles", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

# ==================== ROUTES SPÉCIFIQUES POUR LES RESSOURCES DES ÉLÈVES ====================

@app.route('/api/student/resources/all', methods=['GET'])
@token_required
@role_required('student')
def get_all_student_resources():
    """Récupérer toutes les ressources disponibles pour un élève"""
    try:
        user = User.query.get(request.user_id)
        student = Student.query.filter_by(user_id=user.id).first()
        
        if not student:
            return jsonify({'success': False, 'error': 'Profil étudiant non trouvé'}), 404
        
        # Ressources pour la classe de l'élève
        classe = Classe.query.filter_by(code=student.code_classe).first()
        
        if not classe:
            return jsonify({'success': True, 'resources': [], 'message': 'Aucune classe assignée'}), 200
        
        # Ressources spécifiques à la classe
        class_resources = Resource.query.filter_by(classe_id=classe.id).all()
        
        # Ressources générales (sans classe spécifique) de l'école
        school_teachers = User.query.filter_by(
            school_matricule=user.school_matricule,
            role='teacher'
        ).all()
        
        teacher_ids = [t.id for t in school_teachers]
        
        general_resources = Resource.query.filter(
            Resource.teacher_id.in_(teacher_ids),
            Resource.classe_id.is_(None)
        ).all()
        
        # Combiner les ressources
        all_resources = class_resources + general_resources
        
        resources_list = []
        for resource in all_resources:
            teacher = User.query.get(resource.teacher_id)
            resource_classe = Classe.query.get(resource.classe_id) if resource.classe_id else None
            
            # Obtenir la matière de l'enseignant
            matiere = ""
            if teacher and teacher.teacher_data:
                teacher_profile = Teacher.query.filter_by(user_id=teacher.id).first()
                if teacher_profile:
                    matiere = teacher_profile.matiere or ""
            
            resources_list.append({
                'id': resource.id,
                'titre': resource.titre,
                'description': getattr(resource, 'description', '') or "",
                'fichier_url': resource.fichier_url or "#",
                'date': resource.date.strftime('%Y-%m-%d %H:%M') if resource.date else 'Date inconnue',
                'enseignant': f"{teacher.prenom} {teacher.nom}" if teacher else "Inconnu",
                'classe': resource_classe.nom if resource_classe else "Toutes classes",
                'matiere': matiere,
                'can_download': True
            })
        
        return jsonify({
            'success': True,
            'resources': resources_list,
            'count': len(resources_list),
            'student_class': student.code_classe
        }), 200
        
    except Exception as e:
        log_error("Erreur récupération ressources élève", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500


# ==================== ROUTE POUR LES RESSOURCES VISIBLES ====================

@app.route('/api/resources/visible-all', methods=['GET'])
@token_required
def get_visible_resources_all():
    """Récupérer les ressources visibles selon le rôle (optimisé)"""
    try:
        user = User.query.get(request.user_id)
        
        if user.role == 'super_admin':
            # Super admin voit toutes les ressources
            resources = Resource.query.order_by(Resource.date.desc()).all()
        elif user.role == 'school_admin':
            # Admin école voit les ressources de son école
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if school:
                teachers = User.query.filter_by(
                    role='teacher',
                    school_matricule=school.matricule
                ).all()
                teacher_ids = [t.id for t in teachers]
                resources = Resource.query.filter(Resource.teacher_id.in_(teacher_ids)).all()
            else:
                resources = []
        elif user.role == 'teacher':
            # Enseignant voit ses propres ressources
            resources = Resource.query.filter_by(teacher_id=user.id).all()
        elif user.role == 'student':
            # Élève voit les ressources de sa classe et générales de son école
            student = Student.query.filter_by(user_id=user.id).first()
            if student and student.code_classe:
                classe = Classe.query.filter_by(code=student.code_classe).first()
                if classe:
                    # Ressources pour la classe
                    class_resources = Resource.query.filter_by(classe_id=classe.id).all()
                    
                    # Ressources générales de l'école
                    school_teachers = User.query.filter_by(
                        school_matricule=user.school_matricule,
                        role='teacher'
                    ).all()
                    teacher_ids = [t.id for t in school_teachers]
                    
                    general_resources = Resource.query.filter(
                        Resource.teacher_id.in_(teacher_ids),
                        Resource.classe_id.is_(None)
                    ).all()
                    
                    resources = class_resources + general_resources
                else:
                    resources = []
            else:
                resources = []
        else:
            return jsonify({'success': False, 'error': 'Rôle non autorisé'}), 403
        
        # Éliminer les doublons
        seen_ids = set()
        unique_resources = []
        for resource in resources:
            if resource.id not in seen_ids:
                seen_ids.add(resource.id)
                unique_resources.append(resource)
        
        resources_list = []
        for resource in unique_resources:
            teacher = User.query.get(resource.teacher_id)
            resource_classe = Classe.query.get(resource.classe_id) if resource.classe_id else None
            
            # Obtenir la matière de l'enseignant
            matiere = ""
            if teacher and teacher.teacher_data:
                teacher_profile = Teacher.query.filter_by(user_id=teacher.id).first()
                if teacher_profile:
                    matiere = teacher_profile.matiere or ""
            
            resources_list.append({
                'id': resource.id,
                'titre': resource.titre,
                'description': getattr(resource, 'description', '') or "",
                'fichier_url': resource.fichier_url or "#",
                'date': resource.date.strftime('%Y-%m-%d %H:%M') if resource.date else 'Date inconnue',
                'enseignant': f"{teacher.prenom} {teacher.nom}" if teacher else "Inconnu",
                'classe': resource_classe.nom if resource_classe else "Toutes classes",
                'matiere': matiere,
                'can_download': True if resource.fichier_url and resource.fichier_url != "#" else False
            })
        
        return jsonify({
            'success': True,
            'resources': resources_list,
            'count': len(resources_list),
            'user_role': user.role
        }), 200
        
    except Exception as e:
        log_error("Erreur récupération ressources visibles", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500


# ==================== ROUTE POUR CRÉER UN DOSSIER UPLOADS ====================

def ensure_upload_folders():
    """Créer les dossiers nécessaires pour les uploads"""
    folders = [
        'uploads',
        'uploads/resources',
        'uploads/exercises',
        'uploads/submissions',
        'uploads/profiles'
    ]
    
    for folder in folders:
        try:
            os.makedirs(folder, exist_ok=True)
            print(f"✅ Dossier créé: {folder}")
        except Exception as e:
            print(f"⚠️ Erreur création dossier {folder}: {e}")

@app.route('/api/debug/resources', methods=['GET'])
@token_required
def debug_resources():
    """Route de débogage pour vérifier les ressources"""
    try:
        user = User.query.get(request.user_id)
        all_resources = Resource.query.all()
        
        debug_info = {
            'user_id': user.id,
            'user_role': user.role,
            'total_resources': len(all_resources),
            'resources': []
        }
        
        for resource in all_resources:
            debug_info['resources'].append({
                'id': resource.id,
                'titre': resource.titre,
                'description': resource.description if hasattr(resource, 'description') else 'N/A',
                'fichier_url': resource.fichier_url,
                'teacher_id': resource.teacher_id,
                'classe_id': resource.classe_id,
                'has_description': hasattr(resource, 'description')
            })
        
        return jsonify({'success': True, 'debug': debug_info})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/debug/user-connections', methods=['GET'])
@token_required
def debug_user_connections():
    """Vérifier les connexions utilisateur"""
    try:
        user = User.query.get(request.user_id)
        
        connections = {
            'user': {
                'id': user.id,
                'matricule': user.matricule,
                'role': user.role,
                'school_matricule': user.school_matricule
            },
            'student_profile': None,
            'teacher_profile': None,
            'school': None,
            'classes': []
        }
        
        # Profil étudiant
        if user.role == 'student':
            student = Student.query.filter_by(user_id=user.id).first()
            if student:
                connections['student_profile'] = {
                    'code_classe': student.code_classe,
                    'nom_tuteur': student.nom_tuteur
                }
                
                # Classe de l'étudiant
                classe = Classe.query.filter_by(code=student.code_classe).first()
                if classe:
                    connections['classes'].append({
                        'id': classe.id,
                        'code': classe.code,
                        'nom': classe.nom,
                        'school_id': classe.school_id
                    })
        
        # Profil enseignant
        elif user.role == 'teacher':
            teacher = Teacher.query.filter_by(user_id=user.id).first()
            if teacher:
                connections['teacher_profile'] = {
                    'matiere': teacher.matiere,
                    'classes': json.loads(teacher.classes) if teacher.classes else []
                }
        
        # École
        if user.school_matricule:
            school = School.query.filter_by(matricule=user.school_matricule).first()
            if school:
                connections['school'] = {
                    'id': school.id,
                    'nom': school.nom,
                    'matricule': school.matricule
                }
        
        return jsonify({
            'success': True,
            'debug': connections,
            'message': 'Connexions utilisateur vérifiées'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ==================== INITIALISATION DE LA BASE DE DONNÉES ====================
def init_database():
    """Initialiser la base de données avec les données de démonstration"""
    with app.app_context():
        try:
            db.create_all()
            
            print("\n" + "="*70)
            print("🎓 INITIALISATION EDUCONGO - SYSTÈME COMPLET (CORRIGÉ)")
            print("="*70)
            
            # Super admins
            super_admins = [
                {
                    'matricule': 'SA-EDUCONGO-001',
                    'nom': 'Administrateur',
                    'prenom': 'Super',
                    'postnom': 'Principal',
                    'password': 'superadmin123',
                    'contact': 'admin1@educongo.cd'
                },
                {
                    'matricule': 'SA-EDUCONGO-002',
                    'nom': 'Manager',
                    'prenom': 'Système',
                    'postnom': 'Secondaire',
                    'password': 'superadmin123',
                    'contact': 'admin2@educongo.cd'
                }
            ]
            
            for admin_data in super_admins:
                if not User.query.filter_by(matricule=admin_data['matricule']).first():
                    admin = User(
                        matricule=admin_data['matricule'],
                        role='super_admin',
                        nom=admin_data['nom'],
                        prenom=admin_data['prenom'],
                        postnom=admin_data['postnom'],
                        contact_info=admin_data['contact'],
                        is_active=True,
                        language='fr'
                    )
                    admin.set_password(admin_data['password'])
                    db.session.add(admin)
                    print(f"✅ Super-Admin: {admin_data['matricule']} / {admin_data['password']}")
            
            # École
            if not School.query.filter_by(matricule='SK01-E0001').first():
                school = School(
                    matricule='SK01-E0001',
                    nom='Institut Primaire de Bukavu',
                    adresse='123 Avenue de la Paix, Bukavu',
                    contact='contact@institutbukavu.cd',
                    province_educationnelle='SUDKIVU-01',
                    province='Sud-Kivu',
                    ville='Bukavu',
                    telephone='+243 123 456 789',
                    email='info@institutbukavu.cd',
                    directeur='Dr. Jean Mukendi',
                    statut='Active'
                )
                db.session.add(school)
                print("✅ École: SK01-E0001")
            
            # Admin école
            if not User.query.filter_by(matricule='SK01-E0001-ADM').first():
                school_admin = User(
                    matricule='SK01-E0001-ADM',
                    role='school_admin',
                    nom='Admin',
                    prenom='École',
                    postnom='Bukavu',
                    contact_info='admin@institutbukavu.cd',
                    school_matricule='SK01-E0001',
                    nom_ecole='Institut Primaire de Bukavu',
                    province_educationnelle='SUDKIVU-01',
                    is_active=True,
                    language='fr'
                )
                school_admin.set_password('admin123')
                db.session.add(school_admin)
                print("✅ Admin École: SK01-E0001-ADM / admin123")
            
            # Classe
            if not Classe.query.filter_by(code='7A').first():
                classe = Classe(
                    code='7A',
                    nom='Classe 7ème A',
                    niveau='7ème',
                    school_id=1,
                    teacher_id=None  # Correction: enseignant_id -> teacher_id
                )
                db.session.add(classe)
                print("✅ Classe créée: 7A")
            
            # Enseignants
            teachers_data = [
                {
                    'matricule': 'SK01-E0001-T001',
                    'nom': 'Mubenga',
                    'prenom': 'Mireille',
                    'postnom': 'Nzita',
                    'matiere': 'Mathématiques',
                    'classes': '["7A", "8B"]',
                    'password': 'enseignant123'
                }
            ]
            
            for teacher_data in teachers_data:
                if not User.query.filter_by(matricule=teacher_data['matricule']).first():
                    teacher = User(
                        matricule=teacher_data['matricule'],
                        role='teacher',
                        nom=teacher_data['nom'],
                        prenom=teacher_data['prenom'],
                        postnom=teacher_data['postnom'],
                        contact_info=f"{teacher_data['prenom'].lower()}@institutbukavu.cd",
                        school_matricule='SK01-E0001',
                        nom_ecole='Institut Primaire de Bukavu',
                        province_educationnelle='SUDKIVU-01',
                        is_active=True,
                        language='fr'
                    )
                    teacher.set_password(teacher_data['password'])
                    db.session.add(teacher)
                    db.session.flush()
                    
                    teacher_profile = Teacher(
                        user_id=teacher.id,
                        matiere=teacher_data['matiere'],
                        classes=teacher_data['classes']
                    )
                    db.session.add(teacher_profile)
                    print(f"✅ Enseignant: {teacher_data['matricule']} / {teacher_data['password']}")
            
            # Élève
            if not User.query.filter_by(matricule='SK01-E0001-STU0001').first():
                student_user = User(
                    matricule='SK01-E0001-STU0001',
                    role='student',
                    nom='Test',
                    prenom='Élève',
                    postnom='Démo',
                    sexe='masculin',
                    date_naissance=datetime(2010, 1, 15).date(),
                    adresse='123 Rue Test, Bukavu',
                    contact_info='eleve@test.cd',
                    school_matricule='SK01-E0001',
                    nom_ecole='Institut Primaire de Bukavu',
                    province_territoire='Sud-Kivu',
                    province_educationnelle='SUDKIVU-01',
                    is_active=True,
                    language='fr'
                )
                student_user.set_password('eleve123')
                db.session.add(student_user)
                db.session.flush()
                
                student_profile = Student(
                    user_id=student_user.id,
                    code_regional='SK01',
                    code_local_ecole='E0001',
                    code_classe='7A',
                    annee_scolaire_code='2025',
                    identifiant_unique='EDU0001',
                    nom_tuteur='Parent Test',
                    annee_scolaire='2024-2025',
                    type_ecole='conventionne'
                )
                db.session.add(student_profile)
                print("✅ Élève: SK01-E0001-STU0001 / eleve123")

            
            # Données FAQ
            if FAQ.query.count() == 0:
                faqs = [
                    {
                        'question': 'Comment réinitialiser mon mot de passe ?',
                        'reponse': 'Cliquez sur "Mot de passe oublié" sur la page de connexion et suivez les instructions.',
                        'categorie': 'Compte'
                    },
                    {
                        'question': 'Comment consulter mes résultats ?',
                        'reponse': 'Allez dans la section "Résultats" de votre tableau de bord.',
                        'categorie': 'Résultats'
                    },
                    {
                        'question': 'Quand sont publiés les horaires ?',
                        'reponse': 'Les horaires sont mis à jour chaque début de trimestre.',
                        'categorie': 'Emploi du temps'
                    },
                    {
                        'question': 'Comment contacter le support ?',
                        'reponse': 'Utilisez la section "Support" dans votre tableau de bord.',
                        'categorie': 'Support'
                    }
                ]
                
                for i, faq_data in enumerate(faqs):
                    faq = FAQ(
                        question=faq_data['question'],
                        reponse=faq_data['reponse'],
                        categorie=faq_data['categorie'],
                        ordre=i
                    )
                    db.session.add(faq)
                print("✅ FAQ créées")
            
            # Données orientation
            if OrientationField.query.count() == 0:
                fields = [
                    {
                        'nom': 'Scientifique',
                        'description': 'Filière axée sur les mathématiques et les sciences',
                        'matieres_requises': '["Mathématiques", "Physique", "Chimie"]',
                        'note_minimale': 14.0
                    },
                    {
                        'nom': 'Littéraire',
                        'description': 'Filière axée sur les langues et les sciences humaines',
                        'matieres_requises': '["Français", "Anglais", "Histoire"]',
                        'note_minimale': 12.0
                    },
                    {
                        'nom': 'Commercial',
                        'description': 'Filière axée sur l\'économie et le commerce',
                        'matieres_requises': '["Mathématiques", "Économie", "Comptabilité"]',
                        'note_minimale': 11.0
                    }
                ]
                
                for field_data in fields:
                    field = OrientationField(
                        nom=field_data['nom'],
                        description=field_data['description'],
                        matieres_requises=field_data['matieres_requises'],
                        note_minimale=field_data['note_minimale']
                    )
                    db.session.add(field)
                print("✅ Filières d\'orientation créées")
            
            # Données test d'orientation
            if OrientationTest.query.count() == 0:
                questions = [
                    {
                        'question': 'Quelle matière préférez-vous ?',
                        'reponses': '["Mathématiques", "Langues", "Sciences", "Histoire"]',
                        'points': 5
                    },
                    {
                        'question': 'Que faites-vous pendant votre temps libre ?',
                        'reponses': '["Lire", "Expériences scientifiques", "Sport", "Art"]',
                        'points': 3
                    },
                    {
                        'question': 'Quel métier vous intéresse ?',
                        'reponses': '["Médecin", "Ingénieur", "Enseignant", "Commerçant"]',
                        'points': 4
                    }
                ]
                
                for q_data in questions:
                    question = OrientationTest(
                        question=q_data['question'],
                        reponses=q_data['reponses'],
                        points=q_data['points']
                    )
                    db.session.add(question)
                print("✅ Questions d\'orientation créées")
            
            # Annonces de démonstration
            if Announcement.query.count() == 0:
                school = School.query.filter_by(matricule='SK01-E0001').first()
                admin = User.query.filter_by(role='school_admin').first()
                
                if school and admin:
                    announcements = [
                        {
                            'titre': 'Bienvenue à la nouvelle année scolaire 2024-2025',
                            'contenu': 'Chers élèves, parents et enseignants, nous vous souhaitons une excellente année scolaire 2024-2025. Les cours commenceront le 2 septembre 2024.',
                            'school_id': school.id,
                            'author_id': admin.id
                        },
                        {
                            'titre': 'Réunion des parents d\'élèves',
                            'contenu': 'Une réunion générale des parents d\'élèves est prévue le 15 septembre 2024 à 10h dans la salle polyvalente.',
                            'school_id': school.id,
                            'author_id': admin.id
                        },
                        {
                            'titre': 'Vacances de Noël',
                            'contenu': 'Les vacances de Noël débuteront le 20 décembre 2024 et se termineront le 5 janvier 2025.',
                            'school_id': school.id,
                            'author_id': admin.id
                        }
                    ]
                    
                    for ann_data in announcements:
                        announcement = Announcement(**ann_data)
                        db.session.add(announcement)
                    print("✅ Annonces de démonstration créées")
            
            # Ressources de démonstration
            if Resource.query.count() == 0:
                teacher = User.query.filter_by(role='teacher').first()
                classe = Classe.query.filter_by(code='7A').first()
                
                if teacher and classe:
                    resources = [
                        {
                            'titre': 'Cours de Mathématiques - Chapitre 1: Algèbre',
                            'fichier_url': '/uploads/math_ch1_algebra.pdf',
                            'teacher_id': teacher.id,  # Correction: enseignant_id -> teacher_id
                            'classe_id': classe.id
                        },
                        {
                            'titre': 'Exercices de Français - Grammaire',
                            'fichier_url': '/uploads/french_grammar_exercises.pdf',
                            'teacher_id': teacher.id,  # Correction: enseignant_id -> teacher_id
                            'classe_id': classe.id
                        },
                        {
                            'titre': 'Cours de Sciences - Biologie',
                            'fichier_url': '/uploads/science_biology.pdf',
                            'teacher_id': teacher.id,  # Correction: enseignant_id -> teacher_id
                            'classe_id': classe.id
                        }
                    ]
                    
                    for res_data in resources:
                        resource = Resource(**res_data)
                        db.session.add(resource)
                    print("✅ Ressources de démonstration créées")
            
            # Exercices de démonstration
            if Exercise.query.count() == 0:
                teacher = User.query.filter_by(role='teacher').first()
                classe = Classe.query.filter_by(code='7A').first()
                
                if teacher and classe:
                    exercises = [
                        {
                            'titre': 'Devoir de Mathématiques - Algèbre',
                            'description': 'Résoudre les équations du premier degré',
                            'fichier_url': '/uploads/math_homework1.pdf',
                            'teacher_id': teacher.id,  # Correction: enseignant_id -> teacher_id
                            'classe_id': classe.id,
                            'points': 20,
                            'date_limite': datetime(2024, 10, 15)
                        },
                        {
                            'titre': 'Exercice de Français - Rédaction',
                            'description': 'Rédiger un texte de 200 mots sur le thème "Mon école"',
                            'teacher_id': teacher.id,  # Correction: enseignant_id -> teacher_id
                            'classe_id': classe.id,
                            'points': 15,
                            'date_limite': datetime(2024, 10, 20)
                        }
                    ]
                    
                    for ex_data in exercises:
                        exercise = Exercise(**ex_data)
                        db.session.add(exercise)
                    print("✅ Exercices de démonstration créés")
            
            # Événements calendrier
            if CalendarEvent.query.count() == 0:
                school = School.query.filter_by(matricule='SK01-E0001').first()
                
                if school:
                    events = [
                        {
                            'titre': 'Rentrée scolaire',
                            'date': datetime(2024, 9, 2).date(),
                            'type_evenement': 'Rentrée',
                            'school_id': school.id
                        },
                        {
                            'titre': 'Journée du sport',
                            'date': datetime(2024, 10, 10).date(),
                            'type_evenement': 'Sport',
                            'school_id': school.id
                        },
                        {
                            'titre': 'Vacances de Noël',
                            'date': datetime(2024, 12, 23).date(),
                            'type_evenement': 'Vacances',
                            'school_id': school.id
                        },
                        {
                            'titre': 'Fête de fin d\'année',
                            'date': datetime(2025, 6, 30).date(),
                            'type_evenement': 'Fête',
                            'school_id': school.id
                        }
                    ]
                    
                    for event_data in events:
                        event = CalendarEvent(**event_data)
                        db.session.add(event)
                    print("✅ Événements calendrier créés")
            
            # Résultats de démonstration
            if Result.query.count() == 0:
                teacher = User.query.filter_by(role='teacher').first()
                student = User.query.filter_by(role='student').first()
                classe = Classe.query.filter_by(code='7A').first()
                
                if teacher and student and classe:
                    results = [
                        {
                            'student_id': student.id,
                            'matiere': 'Mathématiques',
                            'note': 16.5,
                            'teacher_id': teacher.id,  # Correction: enseignant_id -> teacher_id
                            'classe_id': classe.id,
                            'date': datetime(2024, 9, 15)
                        },
                        {
                            'student_id': student.id,
                            'matiere': 'Français',
                            'note': 14.0,
                            'teacher_id': teacher.id,  # Correction: enseignant_id -> teacher_id
                            'classe_id': classe.id,
                            'date': datetime(2024, 9, 20)
                        },
                        {
                            'student_id': student.id,
                            'matiere': 'Sciences',
                            'note': 17.0,
                            'teacher_id': teacher.id,  # Correction: enseignant_id -> teacher_id
                            'classe_id': classe.id,
                            'date': datetime(2024, 9, 25)
                        }
                    ]
                    
                    for res_data in results:
                        result = Result(**res_data)
                        db.session.add(result)
                    print("✅ Résultats de démonstration créés")
            
            # Acceptations politique de confidentialité
            for user in User.query.all():
                if not PrivacyPolicyAcceptance.query.filter_by(user_id=user.id).first():
                    acceptance = PrivacyPolicyAcceptance(user_id=user.id)
                    db.session.add(acceptance)
            
            # Paramètres système
            if SystemSettings.query.count() == 0:
                settings = SystemSettings(
                    nom_plateforme='EduCongo',
                    email_contact='contact@educongo.cd',
                    edition_plateforme='Édition Standard',
                    validite_matricule=2,
                    activation_paiement=True,
                    force_mdp='moyen',
                    session_timeout=60
                )
                db.session.add(settings)
                print("✅ Paramètres système créés")
            
            db.session.commit()
            print("="*70)
            print("✅ Base de données initialisée avec succès!")
            print("="*70)
            
        except Exception as e:
            log_error("Erreur d'initialisation de la base", str(e))
            db.session.rollback()
            raise

# ==================== GESTION DES ERREURS ====================
@app.errorhandler(404)
def not_found(error):
    if request.path.startswith('/api/'):
        return jsonify({
            'success': False,
            'error': 'Ressource API non trouvée'
        }), 404
    else:
        return redirect('/')

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    if request.path.startswith('/api/'):
        return jsonify({
            'success': False,
            'error': 'Erreur interne du serveur'
        }), 500
    else:
        return redirect('/')

@app.errorhandler(Exception)
def handle_exception(error):
    log_error("Erreur non gérée", str(error))
    db.session.rollback()
    
    if request.path.startswith('/api/'):
        return jsonify({
            'success': False,
            'error': str(error),
            'message': 'Une erreur inattendue s\'est produite'
        }), 500
    else:
        return redirect('/')

@app.route('/api/school/support', methods=['POST'])
def submit_support():
    try:
        data = request.get_json()
        new_msg = SupportMessage(
            school_id=session.get('school_id'), # Récupère l'ID de l'école connectée
            subject=data.get('subject'),
            category=data.get('category'),
            message=data.get('message')
        )
        db.session.add(new_msg)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Demande envoyée avec succès !'}), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# ==================== LANCEMENT ====================
if __name__ == '__main__':
    try:
        # Création des dossiers (peut se faire deux fois sans risque)
        os.makedirs('uploads', exist_ok=True)
        os.makedirs('uploads/submissions', exist_ok=True)
        
        # ON VÉRIFIE SI ON EST DANS LE PROCESSUS DE RELOAD (WERKZEUG_RUN_MAIN)
        # Cela permet d'exécuter init_database() une seule fois
        if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
            init_database()
            
            print("🚀 BACKEND EDUCONGO - SERVEUR DÉMARRÉ")
            print("🌐 URL: http://localhost:5000")
            print("💚 Santé: http://localhost:5000/api/health")
            print("🔧 Diagnostic: http://localhost:5000/api/debug/school-data")
            print("\n🔐 COMPTES DE DÉMONSTRATION:")
            print("   Super Admin: SA-EDUCONGO-001 / superadmin123")
            print("   Admin École: SK01-E0001-ADM / admin123")
            print("   Enseignant: SK01-E0001-T001 / enseignant123")
            print("   Élève: SK01-E0001-STU0001 / eleve123")
            print("\n📁 DASHBOARDS DISPONIBLES:")
            print("   Élève: http://localhost:5000/Eleves.html")
            print("   Enseignant: http://localhost:5000/Enseignant.html")
            print("   Admin École: http://localhost:5000/Ecole.html")
            print("   Super Admin: http://localhost:5000/super admn.html")
            print("\n 📊 DONNÉES DE DÉMONSTRATION PRÉCHARGÉES:")
            print("   - Annonces, ressources, exercices, calendrier")
            print("  - Résultats, orientations, FAQ")
            print("\n✅ PRÊT À UTILISER!")
            print("="*70 + "\n")
        
        # On lance l'application
        app.run(debug=True, host='0.0.0.0', port=5000)
    
    except Exception as e:
        print(f"\n❌ ERREUR CRITIQUE: {e}")
        print(f"Traceback complet:\n{traceback.format_exc()}")
        sys.exit(1)
