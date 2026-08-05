// frontend/script.js
class SkyMateCoPilot {
    constructor() {
        this.recognition = null;
        this.listening = false;
        this.wakeWord = 'skymate';
        this.starsContainer = document.getElementById('stars');

        // UI Elements
        this.startBtn = document.getElementById('startBtn');
        this.stopBtn = document.getElementById('stopBtn');
        this.userText = document.getElementById('userText');
        this.botText = document.getElementById('botText');
        this.userStatus = document.getElementById('userStatus');
        this.botStatus = document.getElementById('botStatus');
        this.wakeWordSelect = document.getElementById('wakeWord');
        this.wakeStatus = document.getElementById('wakeStatus');
        this.commStatus = document.getElementById('commStatus');
        this.systemStatus = document.getElementById('systemStatus');

        this.init();
    }

    init() {
        this.createStars();
        this.setupVoiceRecognition();
        this.attachEventListeners();
        this.loadSettings();
        this.startInstrumentUpdates();
        console.log("🚀 SkyMate AI Co-pilot initialized!");
    }

    createStars() {
        // Create animated stars background
        for (let i = 0; i < 150; i++) {
            const star = document.createElement('div');
            star.className = 'star';

            const size = Math.random() * 3;
            const posX = Math.random() * 100;
            const posY = Math.random() * 100;
            const delay = Math.random() * 5;
            const duration = 3 + Math.random() * 4;

            star.style.width = `${size}px`;
            star.style.height = `${size}px`;
            star.style.left = `${posX}%`;
            star.style.top = `${posY}%`;
            star.style.animationDelay = `${delay}s`;
            star.style.animationDuration = `${duration}s`;

            this.starsContainer.appendChild(star);
        }
    }

    setupVoiceRecognition() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

        if (!SpeechRecognition) {
            this.showError("Voice recognition not supported. Please use Chrome or Edge.");
            return;
        }

        this.recognition = new SpeechRecognition();
        this.recognition.continuous = true;
        this.recognition.interimResults = true;
        this.recognition.lang = 'en-US';

        this.recognition.onstart = () => {
            this.listening = true;
            this.updateUI();
            this.botText.textContent = "Listening continuously... Say 'SkyMate' to activate!";
            this.wakeStatus.textContent = "MONITORING";
            this.wakeStatus.style.color = "var(--warning)";
            this.commStatus.textContent = "ACTIVE";
        };

        this.recognition.onend = () => {
            this.listening = false;
            this.updateUI();
            this.wakeStatus.textContent = "STANDBY";
            this.wakeStatus.style.color = "var(--success)";
            this.commStatus.textContent = "READY";
            // Auto-restart listening
            setTimeout(() => {
                if (!this.listening && this.recognition) {
                    this.recognition.start();
                }
            }, 100);
        };

        this.recognition.onresult = (event) => {
            let finalTranscript = '';
            let interimTranscript = '';

            for (let i = event.resultIndex; i < event.results.length; i++) {
                const transcript = event.results[i][0].transcript;
                if (event.results[i].isFinal) {
                    finalTranscript += transcript;
                } else {
                    interimTranscript += transcript;
                }
            }

            // Show interim results (what you're currently saying)
            if (interimTranscript) {
                this.userText.textContent = `"${interimTranscript}"`;
                this.userText.style.color = "var(--primary)";
            }

            // Process final results (when you stop speaking)
            if (finalTranscript) {
                this.userText.textContent = `"${finalTranscript}"`;
                this.userText.style.color = "var(--text)";
                this.handlePilotTransmission(finalTranscript);
            }
        };

        this.recognition.onerror = (event) => {
            if (event.error !== 'no-speech') {
                console.log('Voice error:', event.error);
                this.botText.textContent = "Audio system recalibrating...";
            }
        };
    }

    attachEventListeners() {
        this.startBtn.addEventListener('click', () => this.startListening());
        this.stopBtn.addEventListener('click', () => this.stopListening());

        this.wakeWordSelect.addEventListener('change', (e) => {
            this.wakeWord = e.target.value;
            this.saveSettings();
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            if (e.key === ' ' && !this.listening) {
                e.preventDefault();
                this.startListening();
            } else if (e.key === 'Escape' && this.listening) {
                this.stopListening();
            } else if (e.key === '1') {
                quickMessage('SkyMate systems check');
            } else if (e.key === '2') {
                quickMessage('SkyMate flight status');
            } else if (e.key === '3') {
                quickMessage('SkyMate weather update');
            }
        });
    }

    loadSettings() {
        const savedWakeWord = localStorage.getItem('skymate_wakeword') || 'skymate';
        this.wakeWordSelect.value = savedWakeWord;
        this.wakeWord = savedWakeWord;
    }

    saveSettings() {
        localStorage.setItem('skymate_wakeword', this.wakeWord);
    }

    startListening() {
        if (this.recognition && !this.listening) {
            this.recognition.start();
        }
    }

    stopListening() {
        if (this.recognition && this.listening) {
            this.recognition.stop();
        }
    }

    updateUI() {
        this.startBtn.disabled = this.listening;
        this.stopBtn.disabled = !this.listening;

        if (this.listening) {
            this.startBtn.classList.add('listening');
            this.startBtn.textContent = "🎤 LISTENING...";
            this.systemStatus.textContent = "ACTIVE";
            this.systemStatus.style.color = "var(--success)";
        } else {
            this.startBtn.classList.remove('listening');
            this.startBtn.textContent = "🎤 ENGAGE VOICE COMM";
            this.systemStatus.textContent = "ONLINE";
            this.systemStatus.style.color = "var(--primary)";
        }
    }

    async handlePilotTransmission(text) {
        this.userText.textContent = `"${text}"`;
        this.userText.style.color = "var(--text)";

        this.botText.textContent = "Processing transmission...";
        this.animateInstruments();

        // Check for wake word with visual feedback
        const hasWakeWord = text.toLowerCase().includes(this.wakeWord);
        if (hasWakeWord) {
            this.userStatus.classList.add('wake-active');
            setTimeout(() => this.userStatus.classList.remove('wake-active'), 2000);
        }

        try {
            const response = await this.sendToCoPilot(text);
            this.botText.textContent = response.response;
            this.speakCoPilotResponse(response.response);
            this.updateInstrumentsBasedOnIntent(response.intent);
        } catch (error) {
            console.error('Communication error:', error);
            this.botText.textContent = "Communication system recalibrating...";
        }
    }

    async sendToCoPilot(text) {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: text })
        });

        if (!response.ok) {
            throw new Error(`Communication error: ${response.status}`);
        }

        return await response.json();
    }

    speakCoPilotResponse(text) {
        if (!('speechSynthesis' in window)) return;

        speechSynthesis.cancel();

        const utterance = new SpeechSynthesisUtterance(text);

        // Use default voice settings
        utterance.rate = 0.85;
        utterance.pitch = 1.0;
        utterance.volume = 0.8;

        utterance.onstart = () => {
            this.botStatus.classList.add('radio-effect');
        };

        utterance.onend = () => {
            this.botStatus.classList.remove('radio-effect');
        };

        speechSynthesis.speak(utterance);
    }

    startInstrumentUpdates() {
        setInterval(() => {
            this.updateInstruments();
        }, 3000);
    }

    animateInstruments() {
        document.querySelectorAll('.instrument').forEach(instrument => {
            instrument.style.transform = 'scale(1.05)';
            setTimeout(() => {
                instrument.style.transform = 'scale(1)';
            }, 300);
        });
    }

    updateInstruments() {
        const statusValues = ['STANDBY', 'MONITORING', 'READY', 'ACTIVE'];
        this.wakeStatus.textContent = statusValues[Math.floor(Math.random() * statusValues.length)];
    }

    updateInstrumentsBasedOnIntent(intent) {
        switch(intent) {
            case 'wake':
                this.wakeStatus.textContent = "ACTIVATED";
                this.wakeStatus.style.color = "var(--warning)";
                setTimeout(() => {
                    this.wakeStatus.textContent = "MONITORING";
                    this.wakeStatus.style.color = "var(--success)";
                }, 3000);
                break;
        }
    }

    showError(message) {
        this.botText.textContent = message;
        this.botText.style.color = 'var(--danger)';
    }
}

// Quick message function
function quickMessage(text) {
    if (window.skyMateCoPilot) {
        window.skyMateCoPilot.handlePilotTransmission(text);
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.skyMateCoPilot = new SkyMateCoPilot();
});

// Add loading message
window.addEventListener('load', () => {
    console.log("✈️ SkyMate AI Co-pilot fully operational!");
});