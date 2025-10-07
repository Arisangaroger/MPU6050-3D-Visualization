import serial
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.animation as animation

# Configure serial port
SERIAL_PORT = 'COM3'  # Change to your Arduino port
BAUD_RATE = 115200

# Current orientation
pitch = 0
roll = 0

# Setup 3D plot
fig = plt.figure(figsize=(12, 8))
ax = fig.add_subplot(111, projection='3d')

# Define the board/sensor as a rectangular plane
def create_board(pitch_deg, roll_deg):
    # Convert to radians
    pitch_rad = np.radians(pitch_deg)
    roll_rad = np.radians(roll_deg)
    
    # Board dimensions
    length = 2
    width = 1
    
    # Create corners of the board
    x = np.array([-length/2, length/2, length/2, -length/2, -length/2])
    y = np.array([-width/2, -width/2, width/2, width/2, -width/2])
    z = np.zeros(5)
    
    # Rotation matrix for pitch (rotation around Y-axis)
    rot_pitch = np.array([
        [np.cos(pitch_rad), 0, np.sin(pitch_rad)],
        [0, 1, 0],
        [-np.sin(pitch_rad), 0, np.cos(pitch_rad)]
    ])
    
    # Rotation matrix for roll (rotation around X-axis)
    rot_roll = np.array([
        [1, 0, 0],
        [0, np.cos(roll_rad), -np.sin(roll_rad)],
        [0, np.sin(roll_rad), np.cos(roll_rad)]
    ])
    
    # Combined rotation (roll then pitch)
    rot_matrix = rot_pitch @ rot_roll
    
    # Apply rotation
    points = np.vstack([x, y, z])
    rotated = rot_matrix @ points
    
    return rotated[0], rotated[1], rotated[2]

# Initial board
x, y, z = create_board(0, 0)
board_line, = ax.plot(x, y, z, 'b-', linewidth=3)
board_fill = ax.plot_surface(np.array([x[:-1]]), np.array([y[:-1]]), 
                              np.array([z[:-1]]), alpha=0.6, color='cyan')

# Draw axes on the board
def draw_axes(pitch_deg, roll_deg):
    pitch_rad = np.radians(pitch_deg)
    roll_rad = np.radians(roll_deg)
    
    rot_pitch = np.array([
        [np.cos(pitch_rad), 0, np.sin(pitch_rad)],
        [0, 1, 0],
        [-np.sin(pitch_rad), 0, np.cos(pitch_rad)]
    ])
    
    rot_roll = np.array([
        [1, 0, 0],
        [0, np.cos(roll_rad), -np.sin(roll_rad)],
        [0, np.sin(roll_rad), np.cos(roll_rad)]
    ])
    
    rot_matrix = rot_pitch @ rot_roll
    
    # Define axis vectors
    x_axis = rot_matrix @ np.array([1, 0, 0])
    y_axis = rot_matrix @ np.array([0, 1, 0])
    z_axis = rot_matrix @ np.array([0, 0, 1])
    
    return x_axis, y_axis, z_axis

x_axis, y_axis, z_axis = draw_axes(0, 0)
x_arrow = ax.quiver(0, 0, 0, x_axis[0], x_axis[1], x_axis[2], 
                    color='r', arrow_length_ratio=0.3, linewidth=2, label='X')
y_arrow = ax.quiver(0, 0, 0, y_axis[0], y_axis[1], y_axis[2], 
                    color='g', arrow_length_ratio=0.3, linewidth=2, label='Y')
z_arrow = ax.quiver(0, 0, 0, z_axis[0], z_axis[1], z_axis[2], 
                    color='b', arrow_length_ratio=0.3, linewidth=2, label='Z')

# Set plot properties
ax.set_xlim([-2, 2])
ax.set_ylim([-2, 2])
ax.set_zlim([-2, 2])
ax.set_xlabel('X')
ax.set_ylabel('Y')
ax.set_zlabel('Z')
ax.set_title('MPU6050 3D Visualization (Pitch & Roll)', fontsize=14, fontweight='bold')
ax.legend()

# Text display
info_text = fig.text(0.02, 0.98, '', fontsize=11, verticalalignment='top',
                     bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print(f"Connected to {SERIAL_PORT}")
except:
    print(f"Error: Could not open serial port {SERIAL_PORT}")
    exit(1)

def animate(frame):
    global pitch, roll, board_fill, x_arrow, y_arrow, z_arrow
    
    try:
        if ser.in_waiting:
            line_data = ser.readline().decode('utf-8').strip()
            values = line_data.split(',')
            
            if len(values) >= 3:
                pitch = float(values[0])
                roll = float(values[1])
                
                # Update board
                x, y, z = create_board(pitch, roll)
                board_line.set_data_3d(x, y, z)
                
                # Remove old surface and create new one
                board_fill.remove()
                xx, yy = np.meshgrid([x[0], x[1]], [y[0], y[3]])
                zz = np.array([[z[0], z[1]], [z[3], z[2]]])
                board_fill = ax.plot_surface(xx, yy, zz, alpha=0.6, color='cyan')
                
                # Update axes arrows
                x_axis, y_axis, z_axis = draw_axes(pitch, roll)
                x_arrow.remove()
                y_arrow.remove()
                z_arrow.remove()
                
                x_arrow = ax.quiver(0, 0, 0, x_axis[0], x_axis[1], x_axis[2], 
                                   color='r', arrow_length_ratio=0.3, linewidth=2)
                y_arrow = ax.quiver(0, 0, 0, y_axis[0], y_axis[1], y_axis[2], 
                                   color='g', arrow_length_ratio=0.3, linewidth=2)
                z_arrow = ax.quiver(0, 0, 0, z_axis[0], z_axis[1], z_axis[2], 
                                   color='b', arrow_length_ratio=0.3, linewidth=2)
                
                # Update text
                info_text.set_text(f'Pitch: {pitch:.2f}°\nRoll: {roll:.2f}°')
                
    except Exception as e:
        print(f"Error: {e}")
    
    return board_line,

# Create animation
ani = animation.FuncAnimation(fig, animate, interval=50, cache_frame_data=False)

plt.tight_layout()
plt.show()

# Cleanup
ser.close()