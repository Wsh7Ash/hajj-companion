from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
from datetime import datetime, timedelta
import os
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'hajj-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///hajj.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'hajj-jwt-secret-2024'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")
jwt = JWTManager(app)
bcrypt = Bcrypt(app)
db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(200))
    phone = db.Column(db.String(20))
    emergency_contact = db.Column(db.String(200))
    current_location = db.Column(db.String(100))
    is_pilgrim = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reports = db.relationship('DensityReport', backref='user', lazy=True, cascade='all, delete-orphan')
    alerts = db.relationship('EmergencyAlert', backref='user', lazy=True, cascade='all, delete-orphan')

class DensityReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    density_level = db.Column(db.String(20))  # low, medium, high
    location = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class EmergencyAlert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    alert_type = db.Column(db.String(50))  # medical, lost, crowd_crush, other
    message = db.Column(db.Text)
    location = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    is_resolved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Zone(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    max_capacity = db.Column(db.Integer)
    current_density = db.Column(db.String(20))  # low, medium, high
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Authentication Routes
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        full_name=data.get('full_name', ''),
        phone=data.get('phone', ''),
        emergency_contact=data.get('emergency_contact', ''),
        is_pilgrim=data.get('is_pilgrim', True),
        password_hash=bcrypt.generate_password_hash(data['password']).decode('utf-8')
    )
    
    db.session.add(user)
    db.session.commit()
    
    access_token = create_access_token(identity=user.id)
    
    return jsonify({
        'message': 'User registered successfully',
        'access_token': access_token,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'full_name': user.full_name
        }
    }), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not bcrypt.check_password_hash(user.password_hash, data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    access_token = create_access_token(identity=user.id)
    
    return jsonify({
        'message': 'Login successful',
        'access_token': access_token,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'full_name': user.full_name,
            'emergency_contact': user.emergency_contact
        }
    })

# Density Report Routes
@app.route('/api/reports', methods=['POST'])
@jwt_required()
def create_report():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    report = DensityReport(
        user_id=user_id,
        density_level=data['density_level'],
        location=data.get('location', ''),
        latitude=data.get('latitude'),
        longitude=data.get('longitude')
    )
    
    db.session.add(report)
    
    # Update user's current location
    user = User.query.get(user_id)
    if data.get('location'):
        user.current_location = data['location']
    
    # Aggregate and update zone density
    update_zone_density(data.get('latitude'), data.get('longitude'), data['density_level'])
    
    db.session.commit()
    
    # Broadcast to connected clients via WebSocket
    socketio.emit('new_report', {
        'density_level': data['density_level'],
        'location': data.get('location'),
        'timestamp': report.created_at.isoformat()
    }, broadcast=True)
    
    return jsonify({
        'message': 'Report created',
        'id': report.id,
        'created_at': report.created_at.isoformat()
    }), 201

@app.route('/api/reports', methods=['GET'])
@jwt_required()
def get_reports():
    user_id = get_jwt_identity()
    
    reports = DensityReport.query.order_by(DensityReport.created_at.desc()).limit(20).all()
    
    return jsonify([{
        'id': r.id,
        'density_level': r.density_level,
        'location': r.location,
        'latitude': r.latitude,
        'longitude': r.longitude,
        'created_at': r.created_at.isoformat(),
        'author': r.user.username
    } for r in reports])

@app.route('/api/reports/aggregated', methods=['GET'])
def get_aggregated_reports():
    """Get aggregated density data for all zones"""
    zones = Zone.query.all()
    
    return jsonify([{
        'id': z.id,
        'name': z.name,
        'current_density': z.current_density,
        'latitude': z.latitude,
        'longitude': z.longitude
    } for z in zones])

# Emergency Alert Routes
@app.route('/api/alerts', methods=['POST'])
@jwt_required()
def create_alert():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    alert = EmergencyAlert(
        user_id=user_id,
        alert_type=data['alert_type'],
        message=data.get('message', ''),
        location=data.get('location', ''),
        latitude=data.get('latitude'),
        longitude=data.get('longitude')
    )
    
    db.session.add(alert)
    
    # Update user's current location
    user = User.query.get(user_id)
    if data.get('location'):
        user.current_location = data['location']
    
    db.session.commit()
    
    # Broadcast emergency alert immediately
    socketio.emit('emergency_alert', {
        'alert_type': data['alert_type'],
        'message': data.get('message', ''),
        'location': data.get('location', ''),
        'user': user.full_name,
        'timestamp': alert.created_at.isoformat()
    }, broadcast=True)
    
    return jsonify({
        'message': 'Emergency alert created',
        'id': alert.id,
        'created_at': alert.created_at.isoformat()
    }), 201

@app.route('/api/alerts', methods=['GET'])
@jwt_required()
def get_alerts():
    alerts = EmergencyAlert.query.filter_by(is_resolved=False).order_by(EmergencyAlert.created_at.desc()).limit(10).all()
    
    return jsonify([{
        'id': a.id,
        'alert_type': a.alert_type,
        'message': a.message,
        'location': a.location,
        'latitude': a.latitude,
        'longitude': a.longitude,
        'user': a.user.full_name,
        'created_at': a.created_at.isoformat()
    } for a in alerts])

@app.route('/api/alerts/<int:id>/resolve', methods=['POST'])
@jwt_required()
def resolve_alert(id):
    alert = EmergencyAlert.query.get_or_404(id)
    alert.is_resolved = True
    db.session.commit()
    
    socketio.emit('alert_resolved', {
        'id': alert.id,
        'resolved_at': datetime.utcnow().isoformat()
    }, broadcast=True)
    
    return jsonify({'message': 'Alert resolved'})

# Zone Management
@app.route('/api/zones', methods=['GET'])
def get_zones():
    zones = Zone.query.all()
    
    return jsonify([{
        'id': z.id,
        'name': z.name,
        'description': z.description,
        'max_capacity': z.max_capacity,
        'current_density': z.current_density,
        'latitude': z.latitude,
        'longitude': z.longitude
    } for z in zones])

@app.route('/api/zones', methods=['POST'])
@jwt_required()
def create_zone():
    data = request.get_json()
    
    zone = Zone(
        name=data['name'],
        description=data.get('description', ''),
        max_capacity=data.get('max_capacity'),
        current_density='low',
        latitude=data.get('latitude'),
        longitude=data.get('longitude')
    )
    
    db.session.add(zone)
    db.session.commit()
    
    return jsonify({
        'message': 'Zone created',
        'id': zone.id,
        'name': zone.name
    }), 201

# User Location Update
@app.route('/api/user/location', methods=['PUT'])
@jwt_required()
def update_location():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    data = request.get_json()
    
    user.current_location = data.get('location', '')
    
    db.session.commit()
    
    return jsonify({'message': 'Location updated'})

# P2P Mesh Network (WebSocket)
@socketio.on('connect')
def handle_connect():
    emit('connected', {'data': 'Connected to Hajj Companion network'})

@socketio.on('join_zone')
def handle_join_zone(data):
    room = data.get('zone', 'global')
    join_room(room)
    emit('joined_zone', {'zone': room})

@socketio.on('leave_zone')
def handle_leave_zone(data):
    room = data.get('zone', 'global')
    leave_room(room)
    emit('left_zone', {'zone': room})

@socketio.on('peer_report')
def handle_peer_report(data):
    """Handle reports from P2P peers"""
    emit('peer_report_received', data, broadcast=True)

# Helper Functions
def update_zone_density(latitude, longitude, density_level):
    """Update zone density based on new report"""
    if not latitude or not longitude:
        return
    
    # Find nearest zone
    zones = Zone.query.all()
    nearest_zone = None
    min_distance = float('inf')
    
    for zone in zones:
        if zone.latitude and zone.longitude:
            distance = ((zone.latitude - latitude)**2 + (zone.longitude - longitude)**2)**0.5
            if distance < min_distance:
                min_distance = distance
                nearest_zone = zone
    
    if nearest_zone and min_distance < 0.01:  # Within ~1km
        # Aggregate recent reports for this zone
        recent_reports = DensityReport.query.filter(
            DensityReport.created_at > datetime.utcnow() - timedelta(minutes=10)
        ).all()
        
        high_count = sum(1 for r in recent_reports if r.density_level == 'high')
        medium_count = sum(1 for r in recent_reports if r.density_level == 'medium')
        
        if high_count >= 3:
            nearest_zone.current_density = 'high'
        elif medium_count >= 2 or high_count >= 1:
            nearest_zone.current_density = 'medium'
        else:
            nearest_zone.current_density = 'low'

@app.route('/api/user/profile')
@jwt_required()
def api_user_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'full_name': user.full_name,
        'phone': user.phone,
        'emergency_contact': user.emergency_contact,
        'current_location': user.current_location,
        'is_pilgrim': user.is_pilgrim
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    socketio.run(app, debug=True, host='0.0.0.0', port=5007)
