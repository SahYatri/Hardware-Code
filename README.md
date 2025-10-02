# 🔧 Team SahYatri - Hardware Code

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-2.3.3-green.svg)](https://flask.palletsprojects.com)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8.1-red.svg)](https://opencv.org)
[![Raspberry Pi](https://img.shields.io/badge/Raspberry%20Pi-Compatible-c51a4a.svg)](https://raspberrypi.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Smart Bus Monitoring System** - Hardware interface code for real-time bus occupancy detection using computer vision and IoT integration.

## 🎯 Overview

This repository contains the hardware interface code for **Team SahYatri's** Smart Bus Monitoring System. It captures video feeds from cameras (webcam/Pi camera), processes images for person detection, displays results on a virtual LCD, and provides a web dashboard for real-time monitoring.

## ✨ Features

- **📹 Real-time Video Capture**: Webcam/Pi Camera integration
- **🖥️ Virtual LCD Display**: OpenCV-based LCD simulation
- **🌐 Web Dashboard**: Flask-based real-time monitoring interface
- **📍 GPS Integration**: Live location tracking and coordinates display
- **🔄 API Integration**: Seamless connection with YOLOv8 detection API
- **📊 System Monitoring**: Health checks, disk usage, and performance stats
- **🎨 Professional UI**: Modern web interface with Team SahYatri branding
- **🔧 Cross-platform**: Windows, Linux, and Raspberry Pi support
- **📱 Mobile Responsive**: Dashboard works on all devices

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Camera Feed   │───▶│  Hardware Code   │───▶│ Detection API   │
│ (Webcam/Pi Cam) │    │   (This Repo)    │    │   (YOLOv8)      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │                          │
                              ▼                          ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │  Virtual LCD     │    │   Bus API       │
                       │  (OpenCV Window) │    │ (Occupancy DB)  │
                       └──────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌──────────────────┐
                       │  Web Dashboard   │
                       │ (Flask + HTML)   │
                       └──────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+**
- **Webcam or Raspberry Pi Camera**
- **4GB RAM minimum** (8GB recommended for Pi)
- **Internet connection** for API communication
- **Modern web browser** for dashboard

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/SahYatri/Hardware-Code.git
   cd Hardware-Code
   ```

2. **Create virtual environment**
   ```bash
   python -m venv hardware_env
   
   # Windows
   hardware_env\Scripts\activate
   
   # Linux/Mac/Raspberry Pi
   source hardware_env/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure settings** (Optional)
   ```python
   # Edit configuration in index.py
   API_URL = "http://localhost:8000/detect"  # Detection API URL
   CAMERA_ID = "your-camera-id"              # Unique camera identifier
   STREAM_PORT = 8001                        # Web dashboard port
   ```

5. **Run the hardware code**
   ```bash
   python index.py
   ```

6. **Access the dashboard**
   - **Web Dashboard**: `http://localhost:8001`
   - **Virtual LCD**: Opens automatically in OpenCV window

## 🖥️ Interface Overview

### Web Dashboard Features
- **📊 Real-time Occupancy**: Live passenger count display
- **📹 Video Stream**: Live camera feed with overlay information
- **📍 GPS Coordinates**: Current location with accuracy
- **🔋 System Status**: API connectivity and health monitoring
- **📱 Virtual LCD View**: Embedded LCD display stream
- **⚡ Auto-refresh**: Updates every 10 seconds

### Virtual LCD Display
```
┌─────────────────────────────────────┐
│ Occ: 15/40 OK                      │
│ API: Connected                      │
└─────────────────────────────────────┘
```

## 📋 API Integration

### Detection API Communication

The hardware code communicates with the YOLOv8 Detection API:

```python
# Image capture and processing flow
1. Capture frame from camera
2. Save temporary image file
3. Send POST request to Detection API
4. Process response (occupancy data)
5. Update display and web dashboard
6. Clean up temporary files
```

### API Request Format
```python
# POST /detect
files = {"image": (filename, image_file, "image/jpeg")}
params = {"camera_id": "bus-1"}
response = requests.post(API_URL, files=files, params=params)
```

### API Response Format
```json
{
  "camera_id": "bus-1",
  "occupancy": 15,
  "capacity": 40,
  "occupancy_percentage": 37.5,
  "status": "OK",
  "timestamp": "2025-10-02T10:30:00Z"
}
```

## ⚙️ Configuration

### Camera Settings
```python
# Camera configuration
WEBCAM_INDEX = 0              # Camera index (0, 1, 2...)
CAPTURE_INTERVAL = 5          # Seconds between captures
MAX_RETRIES = 5              # Connection retry attempts

# Camera properties
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)
```

### System Settings
```python
# System configuration
IMAGE_DIR = "images"          # Temporary image storage
CLEANUP_AFTER_DAYS = 1       # Auto-cleanup old images
MAX_CAPACITY = 40            # Bus capacity for calculations
```

### LCD Display Settings
```python
# Virtual LCD configuration
LCD_WIDTH = 400              # LCD width in pixels
LCD_HEIGHT = 100             # LCD height in pixels
LCD_FONT_SCALE = 0.6         # Text size
LCD_COLOR = (0, 255, 0)      # Green text
```

## 🔧 Hardware Setup

### For Laptop/Desktop
```bash
# Use default webcam
WEBCAM_INDEX = 0
```

### For Raspberry Pi
```python
# Install Pi-specific packages
pip install RPi.GPIO picamera gpiozero

# Update camera configuration
# Use Pi camera instead of USB webcam
import picamera
```

### Network Configuration
```python
# For local testing
API_URL = "http://localhost:8000/detect"

# For production (replace with your server)
API_URL = "http://your-detection-server:8000/detect"
```

## 📱 Web Dashboard

### Dashboard Sections

1. **📹 Live Video Feed**
   - Real-time camera stream
   - Overlay information (occupancy, status, stats)
   - Status indicator (green/yellow/red circle)

2. **📊 Status Panel**
   - Current occupancy with progress bar
   - System status (OK/NEAR FULL/FULL)
   - API connection status
   - Virtual LCD display embedded view

3. **📍 Location Section**
   - GPS coordinates (latitude/longitude)
   - Location accuracy information
   - Auto-updated every page refresh

### Mobile Responsiveness
- **📱 Responsive Design**: Works on phones, tablets, desktops
- **🎨 Modern UI**: Dark theme with professional styling
- **⚡ Fast Loading**: Optimized for low-bandwidth connections

## 🔍 Monitoring & Debugging

### System Logs
```python
# Log levels available
print("[+]")  # Success/Info messages
print("[!]")  # Error messages  
print("[SYSTEM]")  # System status updates
```

### Health Monitoring
- **Camera Status**: Connection and frame capture success
- **API Status**: Detection API connectivity
- **Disk Usage**: Available storage space
- **Memory Usage**: System resource monitoring

### Debug Commands
```bash
# Test camera connection
python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.read()[0])"

# Check API connectivity  
curl http://localhost:8000/health

# View system status
# Check web dashboard at http://localhost:8001
```

## 🚨 Troubleshooting

### Common Issues

#### 1. **Camera Not Found**
```
[!] Could not open webcam
```
**Solutions:**
- Check camera index (try 0, 1, 2...)
- Verify camera permissions
- Test camera with other applications
- For Pi: Enable camera interface in `raspi-config`

#### 2. **API Connection Failed**
```
[!] API request failed: Connection refused
```
**Solutions:**
- Verify Detection API is running
- Check API URL configuration
- Test network connectivity
- Verify firewall settings

#### 3. **Virtual LCD Window Issues**
```
[!] Virtual LCD window error
```
**Solutions:**
- Install OpenCV with GUI support
- Check display environment (especially on headless systems)
- For SSH: Enable X11 forwarding

#### 4. **Web Dashboard Not Loading**
```
Address already in use
```
**Solutions:**
- Change STREAM_PORT to different value
- Kill existing Flask processes
- Check port availability: `netstat -an | grep 8001`

### Performance Optimization

1. **Reduce Image Size**
   ```python
   # Resize images before sending to API
   frame = cv2.resize(frame, (640, 480))
   ```

2. **Adjust Capture Interval**
   ```python
   # Increase interval for slower systems
   CAPTURE_INTERVAL = 10  # Every 10 seconds
   ```

3. **Memory Management**
   ```python
   # Clean up old images more frequently
   CLEANUP_AFTER_DAYS = 0.5  # Every 12 hours
   ```

## 📊 System Requirements

### Minimum Requirements
| Component | Specification |
|-----------|---------------|
| **CPU** | ARM Cortex-A7 (Pi 2+) / Intel Core i3 |
| **RAM** | 4GB |
| **Storage** | 8GB available |
| **Camera** | USB Webcam / Pi Camera |
| **Network** | WiFi/Ethernet |

### Recommended Requirements
| Component | Specification |
|-----------|---------------|
| **CPU** | ARM Cortex-A72 (Pi 4) / Intel Core i5 |
| **RAM** | 8GB |
| **Storage** | 32GB Class 10 SD Card / SSD |
| **Camera** | 1080p Webcam / Pi HQ Camera |
| **Network** | Gigabit Ethernet |

## 🔐 Security Considerations

1. **Network Security**
   - Use HTTPS for production API endpoints
   - Implement API authentication
   - Secure WiFi connections

2. **Data Privacy**
   - Images are automatically deleted after processing
   - No persistent storage of personal data
   - Local processing when possible

3. **Device Security**
   - Change default passwords
   - Keep system updated
   - Use firewall for network protection

## 🌐 Deployment Options

### Option 1: Local Development
```bash
# Run on laptop for testing
python index.py
```

### Option 2: Raspberry Pi Deployment
```bash
# Install on Pi for production
sudo apt update && sudo apt install python3-opencv
pip install -r requirements.txt
python index.py
```

### Option 3: Docker Deployment
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "index.py"]
```

## 📚 Code Structure

```
hardware-code/
├── index.py              # Main application file
├── requirements.txt      # Python dependencies
├── .gitignore           # Git ignore rules
├── README.md            # This documentation
├── images/              # Temporary image storage (auto-created)
└── .git/               # Git repository data
```

### Key Functions

- `initialize_camera()`: Set up camera connection
- `capture_and_process_image()`: Main image processing loop
- `update_virtual_lcd()`: Refresh LCD display
- `generate_frames()`: Video streaming for web dashboard
- `monitor_system()`: System health monitoring
- `dashboard()`: Web interface route handler

## 🤝 Integration with Other Components

### With Detection API
```python
# Send images for person detection
response = requests.post(API_URL, files=files, params=params)
data = response.json()
occupancy = data["occupancy"]
```

### With Bus Management System
```python
# Detection API forwards data to Bus API
# Hardware code receives processed results
# No direct communication needed
```

### With Mobile App (Future)
```python
# Expose additional endpoints for mobile integration
@app.route('/api/status')
def mobile_status():
    return jsonify({
        "occupancy": current_occupancy,
        "status": system_status
    })
```

## 📈 Performance Metrics

### Typical Performance
- **Image Capture**: ~50ms
- **API Request**: ~200-500ms  
- **LCD Update**: ~10ms
- **Web Refresh**: 10 seconds
- **Memory Usage**: ~100-200MB

### Optimization Tips
1. Use smaller image sizes for faster uploads
2. Adjust capture intervals based on bus speed
3. Enable hardware acceleration when available
4. Monitor system resources regularly

## 🛠️ Development

### Adding New Features

1. **Additional Sensors**
   ```python
   # Add temperature, humidity sensors
   import adafruit_dht
   dht = adafruit_dht.DHT22(board.D18)
   ```

2. **Enhanced Logging**
   ```python
   # Add structured logging
   import logging
   logging.basicConfig(level=logging.INFO)
   ```

3. **Database Storage**
   ```python
   # Store historical data
   import sqlite3
   # Add database operations
   ```

### Testing
```bash
# Run basic tests
python -m pytest tests/

# Test camera functionality
python -c "from index import initialize_camera; initialize_camera()"

# Test web interface
curl http://localhost:8001/health
```

## 📚 References

- [OpenCV Documentation](https://opencv.org/documentation/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Raspberry Pi Camera Guide](https://www.raspberrypi.org/documentation/hardware/camera/)
- [Team SahYatri Detection API](https://github.com/yasharth-0910/bus-api-sih)

## 👥 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🏆 Team SahYatri

Developed with ❤️ by **Team SahYatri** for Smart Transportation Solutions.

**Members:**
- Hardware Integration Team
- Computer Vision Team  
- Web Development Team
- IoT Systems Team

**Contact**: [team@sahyatri.com](mailto:team@sahyatri.com)

---

### 🚀 **Ready to monitor buses? Start capturing in real-time!**

```bash
python index.py
```

**Dashboard available at**: `http://localhost:8001` 🎉  
**Virtual LCD**: Opens automatically in OpenCV window 📺