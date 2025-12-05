# Child Health Monitor

IoT sensor monitoring system for child health - 12th grade science project

## Project Structure
- `flask_backend/` - Python Flask web server and dashboard
- `arduino_code/` - ESP32 microcontroller code

## Setup

### Flask Backend
1. Navigate to flask_backend
2. Create virtual environment: `python -m venv venv`
3. Activate: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Mac/Linux)
4. Install dependencies: `pip install -r requirements.txt`
5. Run: `python app.py`
6. Open: http://localhost:5000

### Arduino/ESP32
1. Open Arduino IDE
2. Open `arduino_code/ESP32_Sensor_Monitor/ESP32_Sensor_Monitor.ino`
3. Install required libraries (see comments in code)
4. Update WiFi credentials and Flask server IP
5. Upload to ESP32

## Hardware
- ESP32 microcontroller
- Pulse sensor
- Soil moisture sensor
- PIR motion sensor
- MLX90614 temperature sensor
- 16x4 LCD display
- Buzzer
