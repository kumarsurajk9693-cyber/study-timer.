from flask import Flask

app = Flask(__name__)

@app.route('/')
def pro_timer():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
        <title>Pro Study Timer</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                background: #000000;
                color: #ffffff;
                font-family: 'Inter', sans-serif;
                height: 100vh;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                overflow: hidden;
            }

            /* Timer Circle */
            .timer-display-area {
                position: relative;
                width: 280px;
                height: 280px;
                display: flex;
                justify-content: center;
                align-items: center;
                margin-bottom: 30px;
            }

            svg {
                position: absolute;
                transform: rotate(-90deg);
                width: 100%;
                height: 100%;
            }
            
            circle {
                fill: none;
                stroke-width: 8;
                stroke-linecap: round;
            }

            .bg-circle { stroke: rgba(255, 255, 255, 0.05); }

            .progress-circle {
                stroke: #00f2ff;
                stroke-dasharray: 880;
                stroke-dashoffset: 0;
                transition: stroke-dashoffset 0.5s linear, stroke 0.3s;
                filter: drop-shadow(0 0 12px #00f2ff);
            }

            /* Main Time/Status Text */
            #timer-text {
                font-size: 3rem;
                font-weight: 200;
                color: #ffffff;
                letter-spacing: -1px;
                transition: color 0.3s, font-size 0.3s;
            }

            /* Blink Animation */
            @keyframes blink {
                0% { opacity: 1; }
                50% { opacity: 0.3; }
                100% { opacity: 1; }
            }

            /* Class to apply when time is up */
            .time-up-text {
                color: #ff3e3e !important;
                font-size: 2.2rem !important; /* Thoda chhota taaki fit ho */
                letter-spacing: 2px !important;
                font-weight: 700 !important;
                text-shadow: 0 0 15px rgba(255, 62, 62, 0.7);
                animation: blink 0.8s infinite;
            }

            /* Red Circle class */
            .circle-red {
                stroke: #ff3e3e !important;
                filter: drop-shadow(0 0 15px #ff3e3e) !important;
            }

            /* Input Boxes */
            .inputs-row {
                display: flex;
                gap: 10px;
                margin-bottom: 30px;
            }

            .input-box {
                display: flex;
                flex-direction: column;
                align-items: center;
            }

            .input-box label {
                font-size: 0.55rem;
                color: #555;
                text-transform: uppercase;
                margin-bottom: 5px;
                letter-spacing: 1px;
            }

            input {
                background: #080808;
                border: 1px solid #1a1a1a;
                color: #00f2ff;
                padding: 12px;
                width: 70px;
                border-radius: 12px;
                text-align: center;
                font-size: 1.4rem;
                outline: none;
            }

            /* Buttons Container */
            .btn-container {
                display: flex;
                flex-direction: column;
                gap: 15px;
                width: 200px;
            }

            button {
                border: none;
                padding: 15px;
                border-radius: 50px;
                font-weight: 700;
                font-size: 0.9rem;
                letter-spacing: 2px;
                cursor: pointer;
                transition: 0.3s;
                text-transform: uppercase;
            }

            #mainBtn {
                background: #00f2ff;
                color: #000;
                box-shadow: 0 0 15px rgba(0, 242, 255, 0.2);
            }

            #resetBtn {
                background: transparent;
                color: #ff3e3e;
                border: 1px solid #ff3e3e;
            }

            button:active { transform: scale(0.95); }
            .stop-mode { background: #ff3e3e !important; color: white !important; box-shadow: 0 0 15px rgba(255, 62, 62, 0.2) !important; }
        </style>
    </head>
    <body>

        <div class="timer-display-area">
            <svg>
                <circle class="bg-circle" cx="140" cy="140" r="130"></circle>
                <circle id="progress" class="progress-circle" cx="140" cy="140" r="130"></circle>
            </svg>
            <div id="timer-text">00:00:00</div>
        </div>

        <div class="inputs-row" id="inputSection">
            <div class="input-box"><label>Hr</label><input type="number" id="hrs" placeholder="00"></div>
            <div class="input-box"><label>Min</label><input type="number" id="mins" placeholder="00"></div>
            <div class="input-box"><label>Sec</label><input type="number" id="secs" placeholder="00"></div>
        </div>
        
        <div class="btn-container">
            <button id="mainBtn" onclick="toggleTimer()">Start</button>
            <button id="resetBtn" onclick="resetTimer()">Reset</button>
        </div>

        <script>
            let countdown;
            let isRunning = false;
            let totalSeconds = 0;
            let initialTotal = 0;

            const progress = document.getElementById('progress');
            const timerText = document.getElementById('timer-text');
            const circumference = 2 * Math.PI * 130;
            progress.style.strokeDasharray = circumference;

            // Pre-load an audio object for better offline support (optional, if you want a sound)
            // const finishSound = new Audio('https://actions.google.com/sounds/v1/alarms/beep_short.ogg'); 

            function updateDisplay(s) {
                // If s is less than 0, it means the timer is just finished and blinking
                if(s < 0) return; 

                let h = Math.floor(s / 3600);
                let m = Math.floor((s % 3600) / 60);
                let sec = s % 60;
                
                timerText.innerText = 
                    `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}`;
                
                let offset = initialTotal > 0 ? circumference - (s / initialTotal) * circumference : 0;
                progress.style.strokeDashoffset = offset;
            }

            function toggleTimer() {
                const btn = document.getElementById('mainBtn');
                
                // If it's blinking "TIME'S UP", Reset first
                if (timerText.classList.contains('time-up-text')) {
                    resetTimer();
                    return;
                }

                if (!isRunning) {
                    // Start Logic
                    if (totalSeconds <= 0) {
                        let h = parseInt(document.getElementById('hrs').value) || 0;
                        let m = parseInt(document.getElementById('mins').value) || 0;
                        let s = parseInt(document.getElementById('secs').value) || 0;
                        totalSeconds = (h * 3600) + (m * 60) + s;
                        initialTotal = totalSeconds;
                    }

                    if (totalSeconds <= 0) {
                        // A quick visual shake to indicate input is needed, instead of alert
                        document.getElementById('inputSection').style.animation = "blink 0.3s 2";
                        setTimeout(() => document.getElementById('inputSection').style.animation = "", 600);
                        return;
                    }

                    isRunning = true;
                    btn.innerText = "Stop";
                    btn.classList.add('stop-mode');
                    
                    countdown = setInterval(() => {
                        totalSeconds--;
                        updateDisplay(totalSeconds);
                        
                        if (totalSeconds <= 0) {
                            clearInterval(countdown);
                            handleTimeUp();
                        }
                    }, 1000);
                } else {
                    // Stop Logic
                    clearInterval(countdown);
                    isRunning = false;
                    btn.innerText = "Start";
                    btn.classList.remove('stop-mode');
                }
            }

            function handleTimeUp() {
                // Change Text to blinking TIME'S UP
                timerText.innerText = "TIME'S UP!";
                timerText.classList.add('time-up-text');
                
                // Make circle red
                progress.classList.add('circle-red');
                progress.style.strokeDashoffset = circumference; // Ensure circle is "empty" but red

                // finishSound.play(); // Uncomment to play a short sound (requires user interaction first)

                // Update Main Button to "OK" or "RESET"
                const btn = document.getElementById('mainBtn');
                btn.innerText = "Done";
                btn.classList.remove('stop-mode');
                btn.style.background = "#ff3e3e"; // Red background
                btn.style.color = "white";

                isRunning = false;
            }

            function resetTimer() {
                clearInterval(countdown);
                totalSeconds = 0;
                initialTotal = 0;
                isRunning = false;
                
                // Reset Text & Classes
                timerText.classList.remove('time-up-text');
                timerText.innerText = "00:00:00";
                
                // Reset Circle
                progress.classList.remove('circle-red');
                progress.style.strokeDashoffset = 0;
                
                // Reset Button
                const btn = document.getElementById('mainBtn');
                btn.innerText = "Start";
                btn.classList.remove('stop-mode');
                btn.style.background = ""; // back to cyan gradient
                btn.style.color = "";

                // Clear Inputs
                document.getElementById('hrs').value = '';
                document.getElementById('mins').value = '';
                document.getElementById('secs').value = '';
            }
        </script>
    </body>
    </html>
    """

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
  
