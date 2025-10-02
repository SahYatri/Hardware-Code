import os
import time
import threading
import requests
import cv2
import numpy as np
from picamera2 import Picamera2
from datetime import datetime
from flask import Flask, Response, render_template_string
import json
try:
    from RPLCD.i2c import CharLCD
    LCD_AVAILABLE = True
except ImportError:
    print("[!] RPLCD library not installed. LCD features will be disabled.")
    print("[!] Install with: pip3 install RPLCD")
    LCD_AVAILABLE = False

# ========================
# Configuration
# ========================
API_URL = "http://192.168.1.8:8000/detect"  # Your Windows laptop IP
CAMERA_ID = "bus-1"
IMAGE_DIR = "/home/yasha/capi/images"
STREAM_PORT = 8001
MAX_RETRIES = 5
CAPTURE_INTERVAL = 5  # seconds
CLEANUP_AFTER_DAYS = 1  # Delete images older than this

# LCD Configuration
LCD_I2C_ADDRESS = 0x27  # Common addresses: 0x27 or 0x3F
LCD_COLS = 16
LCD_ROWS = 2

os.makedirs(IMAGE_DIR, exist_ok=True)

# ========================
# System State
# ========================
app = Flask(__name__)
picam2 = None
lcd = None
current_occupancy = 0
current_capacity = 40
last_update = "Not yet updated"
system_status = "Initializing"
camera_ready = False
api_available = False
capture_count = 0
error_count = 0

# ========================
# LCD Functions
# ========================
def initialize_lcd():
    """Initialize the I2C LCD display"""
    global lcd
   
    if not LCD_AVAILABLE:
        return None
   
    try:
        # Try common I2C addresses
        for address in [0x27, 0x3F]:
            try:
                lcd = CharLCD('PCF8574', address)
                lcd.clear()
                lcd.write_string("Bus Monitor")
                lcd.cursor_pos = (1, 0)
                lcd.write_string("Starting...")
                print(f"[+] LCD initialized at address 0x{address:02X}")
                time.sleep(2)
                return lcd
            except:
                continue
       
        print("[!] LCD not found at common addresses (0x27, 0x3F)")
        return None
       
    except Exception as e:
        print(f"[!] LCD initialization failed: {e}")
        return None

def update_lcd_display():
    """Update the LCD display with current status"""
    if not lcd:
        return
   
    try:
        lcd.clear()
       
        # First line: Occupancy info
        line1 = f"Occ: {current_occupancy}/{current_capacity}"
        if system_status == "FULL!":
            line1 += " FULL"
        elif system_status == "NEAR FULL":
            line1 += " WARN"
           
        # Ensure line1 fits in LCD width
        line1 = line1[:LCD_COLS]
       
        # Second line: Status and time
        if api_available:
            line2 = f"OK {last_update}"
        else:
            line2 = "API Error!"
       
        line2 = line2[:LCD_COLS]
       
        # Write to LCD
        lcd.cursor_pos = (0, 0)
        lcd.write_string(line1)
        lcd.cursor_pos = (1, 0)
        lcd.write_string(line2)
       
    except Exception as e:
        print(f"[!] LCD update error: {e}")

def lcd_scroll_message(message, duration=3):
    """Scroll a message on the LCD"""
    if not lcd:
        return
       
    try:
        if len(message) <= LCD_COLS:
            lcd.clear()
            lcd.write_string(message)
            time.sleep(duration)
        else:
            # Scroll long messages
            for i in range(len(message) - LCD_COLS + 1):
                lcd.clear()
                lcd.write_string(message[i:i+LCD_COLS])
                time.sleep(0.3)
    except Exception as e:
        print(f"[!] LCD scroll error: {e}")

# ========================
# Camera Functions
# ========================
def initialize_camera():
    global picam2, camera_ready
   
    for attempt in range(MAX_RETRIES):
        try:
            picam2 = Picamera2()
            video_config = picam2.create_video_configuration(
                main={"size": (640, 480)},
                controls={"FrameRate": 30}
            )
            picam2.configure(video_config)
            picam2.start()
            time.sleep(2)  # Camera warm-up
            camera_ready = True
            print("[+] Camera initialized successfully")
           
            # Update LCD
            if lcd:
                lcd_scroll_message("Camera Ready!")
               
            return picam2
        except Exception as e:
            print(f"[!] Camera init attempt {attempt+1} failed: {e}")
            if attempt == MAX_RETRIES - 1:
                raise
            time.sleep(2)

# ========================
# Core Functions
# ========================
def update_system_status(occupancy, capacity):
    global current_occupancy, current_capacity, last_update, system_status
    current_occupancy = occupancy
    current_capacity = capacity
    last_update = datetime.now().strftime("%H:%M:%S")
   
    if occupancy >= capacity:
        system_status = "FULL!"
    elif occupancy >= capacity * 0.8:
        system_status = "NEAR FULL"
    else:
        system_status = "OK"
   
    # Update LCD display
    update_lcd_display()

def cleanup_old_images():
    """Delete images older than CLEANUP_AFTER_DAYS"""
    try:
        cutoff_time = time.time() - (CLEANUP_AFTER_DAYS * 24 * 60 * 60)
        for filename in os.listdir(IMAGE_DIR):
            filepath = os.path.join(IMAGE_DIR, filename)
            if os.path.isfile(filepath) and os.path.getmtime(filepath) < cutoff_time:
                os.remove(filepath)
                print(f"[+] Cleaned up old image: {filename}")
    except Exception as e:
        print(f"[!] Cleanup error: {e}")

def capture_and_process_image():
    global capture_count, error_count
   
    if not camera_ready:
        return False
   
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{CAMERA_ID}_{timestamp}.jpg"
    image_path = os.path.join(IMAGE_DIR, filename)
   
    try:
        # Capture high-quality still image
        frame = picam2.capture_array()
        cv2.imwrite(image_path, cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
        print(f"[+] Captured {filename}")
        capture_count += 1
       
        # Send to API
        with open(image_path, "rb") as img_file:
            files = {"image": (filename, img_file, "image/jpeg")}
            params = {"camera_id": CAMERA_ID}
           
            try:
                response = requests.post(API_URL, files=files, params=params, timeout=10)
                response.raise_for_status()
               
                data = response.json()
                print(f"[+] Detection result: {data}")
                update_system_status(data["occupancy"], data["capacity"])
               
                # Delete image after successful processing
                os.remove(image_path)
                print(f"[+] Deleted processed image: {filename}")
               
                return True
               
            except requests.exceptions.RequestException as e:
                print(f"[!] API request failed: {e}")
                error_count += 1
               
                # Update LCD with error
                if lcd:
                    lcd.clear()
                    lcd.write_string("API Error!")
                    lcd.cursor_pos = (1, 0)
                    lcd.write_string(f"Err #{error_count}")
               
                return False
               
    except Exception as e:
        print(f"[!] Image capture/processing error: {e}")
        error_count += 1
        return False

# ========================
# Video Streaming
# ========================
def generate_frames():
    while True:
        if not camera_ready:
            time.sleep(1)
            continue
           
        try:
            # Capture frame
            frame = picam2.capture_array()
           
            # Convert color space
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
           
            # Add information overlay
            info_text = f"Occupancy: {current_occupancy}/{current_capacity}"
            status_text = f"Status: {system_status} | Last Update: {last_update}"
            stats_text = f"Captures: {capture_count} | Errors: {error_count}"
            camera_text = f"Camera: {CAMERA_ID}"
           
            cv2.putText(frame, info_text, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, status_text, (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(frame, stats_text, (10, 90),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(frame, camera_text, (frame.shape[1]-200, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
           
            # Add status indicator
            status_color = (0, 255, 0) if system_status == "OK" else (0, 165, 255) if system_status == "NEAR FULL" else (0, 0, 255)
            cv2.circle(frame, (frame.shape[1]-30, 60), 15, status_color, -1)
           
            # Encode frame
            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
           
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                   
        except Exception as e:
            print(f"[!] Frame generation error: {e}")
            time.sleep(1)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

# ========================
# System Monitoring
# ========================
def monitor_system():
    global api_available
   
    while True:
        try:
            # Check API availability
            try:
                response = requests.get(f"{API_URL.rsplit('/', 1)[0]}/health", timeout=5)
                api_available = response.status_code == 200
                print(f"[SYSTEM] API Status: {'Connected' if api_available else 'Disconnected'}")
            except:
                api_available = False
               
            # Check disk space
            stat = os.statvfs(IMAGE_DIR)
            free_gb = (stat.f_bavail * stat.f_frsize) / (1024**3)
            print(f"[SYSTEM] Disk Space: {free_gb:.2f}GB free")
           
            # Cleanup old images
            cleanup_old_images()
           
            # Update LCD status periodically
            update_lcd_display()
           
        except Exception as e:
            print(f"[!] System monitor error: {e}")
           
        time.sleep(30)

# ========================
# Web Dashboard (unchanged)
# ========================
@app.route('/')
def dashboard():
    """Web dashboard with live video and status"""
    status_class = system_status.lower().replace(" ", "-").replace("!", "")
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
   
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Bus Monitoring System - {{ camera_id }}</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            * { box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                margin: 0;
                padding: 0;
                background: #1a1a1a;
                color: #fff;
            }
            .header {
                background: #2d2d2d;
                padding: 15px 20px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.3);
            }
            .header h1 {
                margin: 0;
                font-size: 1.5em;
                font-weight: 500;
            }
            .container {
                display: grid;
                grid-template-columns: 1fr 350px;
                gap: 20px;
                padding: 20px;
                max-width: 1400px;
                margin: 0 auto;
            }
            .video-panel {
                background: #2d2d2d;
                border-radius: 10px;
                overflow: hidden;
                box-shadow: 0 4px 20px rgba(0,0,0,0.3);
            }
            .video-container {
                position: relative;
                padding-top: 56.25%;
                background: #000;
            }
            .video-stream {
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                object-fit: contain;
            }
            .status-panel {
                background: #2d2d2d;
                border-radius: 10px;
                padding: 25px;
                box-shadow: 0 4px 20px rgba(0,0,0,0.3);
            }
            .status-item {
                margin-bottom: 20px;
                padding-bottom: 20px;
                border-bottom: 1px solid #3d3d3d;
            }
            .status-item:last-child {
                border-bottom: none;
            }
            .status-label {
                font-size: 0.85em;
                color: #888;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                margin-bottom: 5px;
            }
            .status-value {
                font-size: 1.4em;
                font-weight: 600;
            }
            .occupancy-bar {
                width: 100%;
                height: 10px;
                background: #1a1a1a;
                border-radius: 5px;
                overflow: hidden;
                margin-top: 10px;
            }
            .occupancy-fill {
                height: 100%;
                background: #4CAF50;
                transition: all 0.3s ease;
            }
            .occupancy-fill.warning { background: #FFC107; }
            .occupancy-fill.danger { background: #F44336; }
            .ok { color: #4CAF50; }
            .near-full { color: #FFC107; }
            .full { color: #F44336; }
            .stats-grid {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 15px;
                margin-top: 20px;
            }
            .stat-box {
                background: #1a1a1a;
                padding: 15px;
                border-radius: 8px;
                text-align: center;
            }
            .stat-value {
                font-size: 1.8em;
                font-weight: bold;
                color: #4CAF50;
            }
            .stat-label {
                font-size: 0.75em;
                color: #888;
                margin-top: 5px;
            }
            .api-status {
                display: inline-block;
                padding: 5px 12px;
                border-radius: 20px;
                font-size: 0.85em;
                background: #4CAF50;
                color: white;
            }
            .api-status.offline {
                background: #F44336;
            }
            .timestamp {
                font-size: 0.85em;
                color: #666;
                margin-top: 20px;
                text-align: center;
            }
            @media (max-width: 768px) {
                .container {
                    grid-template-columns: 1fr;
                }
            }
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🚌 Bus Occupancy Monitor - {{ camera_id }}</h1>
        </div>
       
        <div class="container">
            <div class="video-panel">
                <div class="video-container">
                    <img src="/video_feed" class="video-stream" alt="Live Feed">
                </div>
            </div>
           
            <div class="status-panel">
                <h2 style="margin-top: 0; margin-bottom: 25px;">System Status</h2>
               
                <div class="status-item">
                    <div class="status-label">Current Occupancy</div>
                    <div class="status-value">{{ occupancy }} / {{ capacity }}</div>
                    <div class="occupancy-bar">
                        <div class="occupancy-fill {{ 'danger' if occupancy >= capacity else 'warning' if occupancy >= capacity * 0.8 else '' }}"
                             style="width: {{ (occupancy / capacity * 100) if capacity > 0 else 0 }}%"></div>
                    </div>
                </div>
               
                <div class="status-item">
                    <div class="status-label">Status</div>
                    <div class="status-value {{ status_class }}">{{ status }}</div>
                </div>
               
                <div class="status-item">
                    <div class="status-label">API Connection</div>
                    <div class="api-status {{ 'offline' if not api_available else '' }}">
                        {{ "ONLINE" if api_available else "OFFLINE" }}
                    </div>
                </div>
               
                <div class="status-item">
                    <div class="status-label">Last Update</div>
                    <div style="font-size: 1.1em;">{{ last_update }}</div>
                </div>
               
                <div class="stats-grid">
                    <div class="stat-box">
                        <div class="stat-value">{{ capture_count }}</div>
                        <div class="stat-label">CAPTURES</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-value" style="color: {{ '#F44336' if error_count > 0 else '#4CAF50' }}">{{ error_count }}</div>
                        <div class="stat-label">ERRORS</div>
                    </div>
                </div>
               
                <div class="timestamp">
                    System Time: {{ current_time }}
                </div>
            </div>
        </div>
       
        <script>
            // Auto-refresh every 10 seconds
            setTimeout(function() {
                location.reload();
            }, 10000);
        </script>
    </body>
    </html>
    ''',
    camera_id=CAMERA_ID,
    occupancy=current_occupancy,
    capacity=current_capacity,
    status=system_status,
    status_class=status_class,
    last_update=last_update,
    api_available=api_available,
    current_time=current_time,
    capture_count=capture_count,
    error_count=error_count)

# ========================
# Main Execution
# ========================
def main():
    global picam2, lcd
   
    try:
        # Initialize LCD first
        lcd = initialize_lcd()
       
        # Initialize hardware
        picam2 = initialize_camera()
       
        # Start system monitor thread
        threading.Thread(target=monitor_system, daemon=True).start()
       
        # Start periodic capture thread
        def capture_loop():
            while True:
                capture_and_process_image()
                time.sleep(CAPTURE_INTERVAL)
       
        threading.Thread(target=capture_loop, daemon=True).start()
       
        # Start web interface
        print(f"[+] Starting web interface on port {STREAM_PORT}")
        print(f"[+] Dashboard available at http://<raspberry-pi-ip>:{STREAM_PORT}")
       
        if lcd:
            lcd.clear()
            lcd.write_string("System Ready")
            lcd.cursor_pos = (1, 0)
            lcd.write_string(f"Port: {STREAM_PORT}")
            time.sleep(2)
            update_lcd_display()
       
        app.run(host='0.0.0.0', port=STREAM_PORT, threaded=True)
       
    except KeyboardInterrupt:
        print("\n[+] Shutting down...")
    except Exception as e:
        print(f"[!] Fatal error: {e}")
    finally:
        if picam2:
            picam2.close()
        if lcd:
            lcd.clear()
            lcd.write_string("System Shutdown")
            time.sleep(1)
            lcd.clear()
        print("[+] System shutdown complete")

if __name__ == "__main__":
    main()
