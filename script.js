// ================== UNIFIED REAL-TIME UPDATE ==================
function updateUI() {
    fetch('/drowsiness_status')
        .then(res => res.json())
        .then(data => {
            // Metrics
            document.getElementById('ear').innerText = data.ear.toFixed(2);
            document.getElementById('mar').innerText = data.mar.toFixed(2);
            document.getElementById('gaze').innerText = data.gaze;

            // System status
            const statusEl = document.getElementById('status');
            if (!data.detection_enabled) {
                statusEl.innerText = 'DETECTION OFF';
                statusEl.style.color = 'orange';
            } else if (data.drowsy) {
                statusEl.innerText = 'DROWSY ⚠️';
                statusEl.style.color = 'red';
            } else {
                statusEl.innerText = 'ACTIVE ✅';
                statusEl.style.color = 'lime';
            }

            // Alarm status
            document.getElementById('alarm').innerText =
                data.alarm_on ? 'ON' : 'OFF';

            // Date & Time
            const now = new Date();
            document.getElementById('time').innerText = now.toLocaleTimeString();
            document.getElementById('date').innerText = now.toLocaleDateString();
        })
        .catch(err => console.error(err));
}

// ================== BUTTON ACTIONS ==================
function toggleAlarm() {
    fetch('/toggle_alarm', { method: 'POST' });
}

function toggleDetection() {
    fetch('/toggle_detection', { method: 'POST' });
}

// Update every second
setInterval(updateUI, 1000);
