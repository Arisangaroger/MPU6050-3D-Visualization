import serial
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque

# Configure serial port (adjust COM port as needed)
SERIAL_PORT = 'COM3'  # Change to your Arduino port (e.g., '/dev/ttyUSB0' on Linux)
BAUD_RATE = 115200

# Data storage
max_points = 100
pitch_data = deque([0] * max_points, maxlen=max_points)
time_data = deque(range(max_points), maxlen=max_points)

# Setup plot
fig, ax = plt.subplots(figsize=(10, 6))
line, = ax.plot(time_data, pitch_data, 'b-', linewidth=2)
ax.set_ylim(-90, 90)
ax.set_xlim(0, max_points)
ax.set_xlabel('Time (samples)', fontsize=12)
ax.set_ylabel('Pitch (degrees)', fontsize=12)
ax.set_title('MPU6050 Pitch Visualization (2D)', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)
ax.axhline(y=0, color='r', linestyle='--', alpha=0.5)

# Text display for current value
pitch_text = ax.text(0.02, 0.95, '', transform=ax.transAxes, 
                     fontsize=12, verticalalignment='top',
                     bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print(f"Connected to {SERIAL_PORT}")
except:
    print(f"Error: Could not open serial port {SERIAL_PORT}")
    exit(1)

def animate(frame):
    try:
        if ser.in_waiting:
            line_data = ser.readline().decode('utf-8').strip()
            values = line_data.split(',')
            
            if len(values) >= 3:
                pitch = float(values[0])
                
                # Update data
                pitch_data.append(pitch)
                
                # Update plot
                line.set_ydata(pitch_data)
                pitch_text.set_text(f'Pitch: {pitch:.2f}°')
                
    except Exception as e:
        print(f"Error: {e}")
    
    return line, pitch_text

# Create animation
ani = animation.FuncAnimation(fig, animate, interval=20, blit=True, cache_frame_data=False)

plt.tight_layout()
plt.show()

# Cleanup
ser.close()