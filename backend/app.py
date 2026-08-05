# backend/app.py
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import random
import json
from datetime import datetime

app = Flask(__name__, static_folder='../frontend')
CORS(app)


WAKE_WORDS = ['', 'sky mate', 'co-pilot', 'copilot', 'first officer']


RESPONSES = {
    "wake": [
        "Yes captain? I'm listening!",
        " here! How can I assist?",
        "Co-pilot online! Your commands?",
        "First Officer reporting! What do you need?",
        " activated! Ready for your instructions!",
        "I'm here captain! How can I help?",
        "Systems green! What's our next move?",
        " standing by! Your orders?"
    ],
    "greeting": [
        "Hey there pilot! Ready for takeoff? This is your co-pilot !",
        "Hello captain!  here, systems are green across the board!",
        "Welcome aboard! First Officer  ready to assist with your flight!",
        "Good day pilot!  checking in, all systems nominal!",
        "Co-pilot  reporting! Ready to navigate the friendly skies with you!"
    ],
    "flight_status": [
        " to pilot: Flight systems active! I can track any commercial flight!",
        "Radar is online captain!  has real-time tracking worldwide!",
        "Air traffic control standing by! Which flight should  monitor?",
        " flight tracking engaged! Provide the flight number for real-time status!",
        "I'm plugged into the global flight network! Which flight are we checking, captain?"
    ],
    "weather": [
        " weather radar shows clear skies ahead! Perfect flying conditions!",
        "METAR report from : Clear visibility, light winds!",
        "Weather briefing from your co-pilot: CAVOK conditions today!",
        " atmospheric data: Stable air masses, minimal turbulence!",
        "Flight conditions from : VFR rules apply. Beautiful day for flying!"
    ],
    "navigation": [
        " navigation computer online! Ready to plot our course!",
        "GPS systems locked captain! Where shall  set our heading?",
        " flight planning active! Destination coordinates, please!",
        "Navigation ready!  can help with waypoints and routes!",
        " avionics nominal! Ready for course plotting!"
    ],
    "altitude": [
        "  Flight Level 350. Climbing smoothly!",
        "  shows we're maintaining 30,000 feet!",
        "Vertical navigation:  holding at Flight Level 280!",
        "Altitude check from : 25,000 feet and stable!",
        "  Climbing through 10,000 feet!"
    ],
    "speed": [
        " airspeed: Mach 0.82. Right on schedule!",
        "Ground speed from : 480 knots with tailwind!",
        "Velocity check:  shows 550 miles per hour!",
        "Speed parameters:  maintaining 450 knots cruise!",
        " performance data: Optimal cruise velocity maintained!"
    ],
    "fuel": [
        "  Tanks at 65%. More than enough!",
        "  shows burn rate normal!",
        " Consumption optimal!",
        "  reports all pumps operating!",
        "  Jet-A levels adequate!"
    ],
    "systems_check": [
        " systems report: All green! Engines, hydraulics, electrical!",
        " pre-flight complete: All systems optimal!",
        "System diagnostic from : No anomalies detected!",
        " avionics check: All instruments calibrated!",
        " flight control systems: Responsive and ready!"
    ],
    "emergency": [
        " emergency protocols engaged! What's the situation?",
        " crisis management active! Describe the issue!",
        " emergency response ready! Report the situation!",
        " contingency procedures activated! What assistance?",
        " running emergency checklist! What's happening?"
    ],
    "joke": [
        "  Why did the pilot bring a map to the party? In case they needed to find the runway!",
        " What's a pilot's favorite candy? Airheads, of course!",
        "  Why do airplanes make terrible secret agents? They always spill their flight plans!",
        " fun fact: How do you know when a pilot is at your party? They never stop talking about their altitude!",
        " aviation humor: Why was the math book sad? It had too many problems with its airspeed vector!"
    ],
    "help": [
        " can help with: flight status, weather, navigation, systems checks, altitude, speed, fuel, and emergencies!",
        "As your co-pilot , I handle flight monitoring, weather, navigation, diagnostics, and aviation support!",
        " commands: Check flight status, weather, navigation, systems, altitude, speed, fuel, or just say ''!",
        " capabilities: Flight tracking, weather data, course plotting, system diagnostics, and friendly conversation!"
    ],
    "thanks": [
        "You're welcome captain! Happy to assist!",
        "Anytime pilot! That's what  is here for!",
        "My pleasure captain! Always ready to help!",
        "No problem!  is always monitoring!",
        "Glad to help! Your co-pilot is always here!"
    ],
    "default": [
        "copy! Could you rephrase? Your co-pilot is listening!",
        "  negative, didn't catch that. Try: flight status, weather, or systems check!",
        " please clarify! Ready for your next command!",
        " roger, but could you be more specific?",
        " didn't understand. Try saying '' followed by your command!"
    ]
}

def detect_intent_and_wake_word(user_message):
    """Detect if wake word is used and determine intent"""
    message_lower = user_message.lower()

    
    wake_word_detected = any(wake_word in message_lower for wake_word in WAKE_WORDS)

    
    clean_message = user_message
    if wake_word_detected:
        for wake_word in WAKE_WORDS:
            clean_message = clean_message.lower().replace(wake_word, '').strip()

    
    clean_lower = clean_message.lower()

    if wake_word_detected and not clean_message.strip():
        return 'wake', wake_word_detected

    if any(word in clean_lower for word in ['hello', 'hi', 'hey', 'greetings', 'good morning']):
        intent = 'greeting'
    elif any(word in clean_lower for word in ['thank', 'thanks', 'appreciate']):
        intent = 'thanks'
    elif any(word in clean_lower for word in ['flight', 'status', 'track', 'radar']):
        intent = 'flight_status'
    elif any(word in clean_lower for word in ['weather', 'wind', 'temperature', 'visibility', 'metar']):
        intent = 'weather'
    elif any(word in clean_lower for word in ['navigate', 'direction', 'where', 'go', 'course', 'heading']):
        intent = 'navigation'
    elif any(word in clean_lower for word in ['altitude', 'height', 'feet', 'flight level']):
        intent = 'altitude'
    elif any(word in clean_lower for word in ['speed', 'velocity', 'knots', 'mach', 'airspeed']):
        intent = 'speed'
    elif any(word in clean_lower for word in ['fuel', 'tank', 'gas', 'energy', 'consumption']):
        intent = 'fuel'
    elif any(word in clean_lower for word in ['system', 'check', 'diagnostic', 'status', 'engine']):
        intent = 'systems_check'
    elif any(word in clean_lower for word in ['emergency', 'help', 'problem', 'issue', 'mayday']):
        intent = 'emergency'
    elif any(word in clean_lower for word in ['joke', 'funny', 'laugh', 'humor']):
        intent = 'joke'
    elif any(word in clean_lower for word in ['help', 'what can you do', 'commands', 'assist']):
        intent = 'help'
    else:
        intent = 'default'

    return intent, wake_word_detected

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()

        print(f"Pilot transmission: '{user_message}'")

        # Detect intent and wake word
        intent, wake_word_detected = detect_intent_and_wake_word(user_message)

        # If wake word detected but no specific command, use wake responses
        if intent == 'wake':
            response = random.choice(RESPONSES['wake'])
        else:
            response = random.choice(RESPONSES.get(intent, RESPONSES['default']))

        # Add wake word acknowledgment if used
        if wake_word_detected and intent != 'wake':
            response = f" here! {response}"

        return jsonify({
            'response': response,
            'intent': intent,
            'wake_word_detected': wake_word_detected
        })

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({
            'response': "⚠️  systems offline! Please try again!",
            'intent': 'error',
            'wake_word_detected': False
        })

@app.route('/voices', methods=['GET'])
def get_available_voices():
    """Return available voice options"""
    voices = [
        {'id': 'default', 'name': 'Standard Co-pilot', 'description': 'Clear aviation voice'},
        {'id': 'deep', 'name': 'Deep Commander', 'description': 'Authoritative command voice'},
        {'id': 'british', 'name': 'British ATC', 'description': 'Professional British accent'},
        {'id': 'robotic', 'name': 'AI Assistant', 'description': 'Futuristic robotic tone'},
        {'id': 'calm', 'name': 'Calm Controller', 'description': 'Soothing and reassuring'}
    ]
    return jsonify(voices)

@app.route('/')
def serve_frontend():
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('../frontend', path)

if __name__ == '__main__':
    print("🚀  Aerospace Co-pilot Started!")
    print("📍 Access at: http://localhost:8080")
    print("🎯 Wake words: '', 'Co-pilot', 'First Officer'")
    print("🎙️ Say '' followed by any command!")
    app.run(host='0.0.0.0', port=8080, debug=True)