from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime
import json

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend access

# Store latest sensor data (in-memory, resets on restart)
latest_data = {
    "pulse": 0,
    "soil_moisture": 0,
    "motion": False,
    "ambient_temp": 0.0,
    "object_temp": 0.0,
    "timestamp": None,
    "last_updated": None
}

# Store historical data (last 100 readings)
historical_data = []
MAX_HISTORY = 100

# Threshold values (should match ESP32)
THRESHOLDS = {
    "pulse_max": 100,
    "soil_min": 30,
    "temp_max": 38.0
}

@app.route('/')
def index():
    """Serve the main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/sensor-data', methods=['POST'])
def receive_sensor_data():
    """Receive sensor data from ESP32"""
    try:
        data = request.get_json()
        
        # Validate data
        if not data:
            return jsonify({"error": "No data received"}), 400
        
        # Add server timestamp
        data['last_updated'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Update latest data
        global latest_data
        latest_data = data
        
        # Add to historical data
        historical_data.append(data.copy())
        
        # Keep only last MAX_HISTORY readings
        if len(historical_data) > MAX_HISTORY:
            historical_data.pop(0)
        
        # Check for alerts
        alerts = check_alerts(data)
        
        print(f"[{data['last_updated']}] Data received:")
        print(f"  Pulse: {data['pulse']}")
        print(f"  Soil: {data['soil_moisture']}%")
        print(f"  Motion: {data['motion']}")
        print(f"  Ambient: {data['ambient_temp']}°C")
        print(f"  Object: {data['object_temp']}°C")
        
        if alerts:
            print(f"  ALERTS: {', '.join(alerts)}")
        
        return jsonify({
            "status": "success",
            "message": "Data received",
            "alerts": alerts
        }), 200
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/latest', methods=['GET'])
def get_latest_data():
    """Get the latest sensor readings"""
    return jsonify(latest_data), 200

@app.route('/api/history', methods=['GET'])
def get_historical_data():
    """Get historical sensor data"""
    # Optional: filter by count
    count = request.args.get('count', type=int, default=50)
    count = min(count, MAX_HISTORY)  # Cap at MAX_HISTORY
    
    return jsonify({
        "data": historical_data[-count:],
        "total": len(historical_data)
    }), 200

@app.route('/api/thresholds', methods=['GET', 'POST'])
def handle_thresholds():
    """Get or update threshold values"""
    global THRESHOLDS
    
    if request.method == 'GET':
        return jsonify(THRESHOLDS), 200
    
    elif request.method == 'POST':
        try:
            new_thresholds = request.get_json()
            THRESHOLDS.update(new_thresholds)
            print(f"Thresholds updated: {THRESHOLDS}")
            return jsonify({
                "status": "success",
                "thresholds": THRESHOLDS
            }), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 400

@app.route('/api/alerts', methods=['GET'])
def get_current_alerts():
    """Check current sensor data against thresholds"""
    alerts = check_alerts(latest_data)
    return jsonify({
        "alerts": alerts,
        "has_alerts": len(alerts) > 0
    }), 200

def check_alerts(data):
    """Check sensor data against thresholds and return list of alerts"""
    alerts = []
    
    if not data or data.get('timestamp') is None:
        return alerts
    
    # Check pulse
    if data.get('pulse', 0) > THRESHOLDS['pulse_max']:
        alerts.append(f"High pulse detected: {data['pulse']}")
    
    # Check soil moisture
    if data.get('soil_moisture', 100) < THRESHOLDS['soil_min']:
        alerts.append(f"Low soil moisture: {data['soil_moisture']}%")
    
    # Check temperature
    if data.get('object_temp', 0) > THRESHOLDS['temp_max']:
        alerts.append(f"High temperature: {data['object_temp']}°C")
    
    # Check motion
    if data.get('motion', False):
        alerts.append("Motion detected!")
    
    return alerts

@app.route('/api/stats', methods=['GET'])
def get_statistics():
    """Get statistical summary of sensor data"""
    if not historical_data:
        return jsonify({"error": "No data available"}), 404
    
    # Calculate statistics
    pulses = [d['pulse'] for d in historical_data if 'pulse' in d]
    soils = [d['soil_moisture'] for d in historical_data if 'soil_moisture' in d]
    amb_temps = [d['ambient_temp'] for d in historical_data if 'ambient_temp' in d]
    obj_temps = [d['object_temp'] for d in historical_data if 'object_temp' in d]
    
    stats = {
        "pulse": {
            "avg": sum(pulses) / len(pulses) if pulses else 0,
            "min": min(pulses) if pulses else 0,
            "max": max(pulses) if pulses else 0
        },
        "soil_moisture": {
            "avg": sum(soils) / len(soils) if soils else 0,
            "min": min(soils) if soils else 0,
            "max": max(soils) if soils else 0
        },
        "ambient_temp": {
            "avg": sum(amb_temps) / len(amb_temps) if amb_temps else 0,
            "min": min(amb_temps) if amb_temps else 0,
            "max": max(amb_temps) if amb_temps else 0
        },
        "object_temp": {
            "avg": sum(obj_temps) / len(obj_temps) if obj_temps else 0,
            "min": min(obj_temps) if obj_temps else 0,
            "max": max(obj_temps) if obj_temps else 0
        },
        "total_readings": len(historical_data)
    }
    
    return jsonify(stats), 200

if __name__ == '__main__':
    print("=" * 50)
    print("ESP32 Sensor Monitor - Flask Backend")
    print("=" * 50)
    print("\nServer starting on http://0.0.0.0:5000")
    print("\nAvailable endpoints:")
    print("  POST /api/sensor-data  - Receive data from ESP32")
    print("  GET  /api/latest       - Get latest readings")
    print("  GET  /api/history      - Get historical data")
    print("  GET  /api/alerts       - Check current alerts")
    print("  GET  /api/stats        - Get statistics")
    print("  GET  /api/thresholds   - Get/set thresholds")
    print("  GET  /                 - Dashboard webpage")
    print("\n" + "=" * 50 + "\n")
    
    # Run server (accessible from ESP32 on local network)
    app.run(host='0.0.0.0', port=5000, debug=True)