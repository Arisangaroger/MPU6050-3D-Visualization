import serial
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.animation as animation
from matplotlib.patches import FancyArrowPatch
from mpl_toolkits.mplot3d.proj3d import proj_transform

# Configure serial port
SERIAL_PORT = 'COM3'  # Change to your Arduino port
BAUD_RATE = 115200

# Current orientation
pitch = 0
roll = 0
yaw = 0

class Arrow3D(FancyArrowPatch):
    def __init__(self, x, y, z, dx, dy, dz, *args, **kwargs):
        super().__init__((0, 0), (0, 0), *args, **kwargs)
        self._xyz = (x, y, z)
        self._dxdydz = (dx, dy, dz)

    def draw(self, renderer):
        x1, y1, z1 = self._xyz
        dx, dy, dz = self._dxdydz
        x2, y2, z2 = (x1 + dx, y1 + dy, z1 + dz)

        xs, ys, zs = proj_transform((x1, x2), (y1, y2), (z1, z2), self.axes.M)
        self.set_positions((xs[0], ys[0]), (xs[1], ys[1]))
        super().draw(renderer)
        
    def do_3d_projection(self, renderer=None):
        x1, y1, z1 = self._xyz
        dx, dy, dz = self._dxdydz
        x2, y2, z2 = (x1 + dx, y1 + dy, z1 + dz)

        xs, ys, zs = proj_transform((x1, x2), (y1, y2), (z1, z2), self.axes.M)
        self.set_positions((xs[0], ys[0]), (xs[1], ys[1]))
        
        return np.min(zs)

# Setup 3D plot
fig = plt.figure(figsize=(14, 10))
ax = fig.add_subplot(111, projection='3d')

# Define the board/sensor as a rectangular plane with full rotation
def create_board(pitch_deg, roll_deg, yaw_deg):
    # Convert to radians
    pitch_rad = np.radians(pitch_deg)
    roll_rad = np.radians(roll_deg)
    yaw_rad = np.radians(yaw_deg)
    
    # Board dimensions
    length = 2
    width = 1
    
    # Create corners of the board
    x = np.array([-length/2, length/2, length/2, -length/2, -length/2])
    y = np.array([-width/2, -width/2, width/2, width/2, -width/2])
    z = np.zeros(5)
    
    # Rotation matrix for yaw (rotation around Z-axis)
    rot_yaw = np.array([
        [np.cos(yaw_rad), -np.sin(yaw_rad), 0],
        [np.sin(yaw_rad), np.cos(yaw_rad), 0],
        [0, 0, 1]
    ])
    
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
    
    # Combined rotation: yaw -> pitch -> roll (ZYX Euler angles)
    rot_matrix = rot_yaw @ rot_pitch @ rot_roll
    
    # Apply rotation
    points = np.vstack([x, y, z])
    rotated = rot_matrix @ points
    
    return rotated[0], rotated[1], rotated[2]

# Initial board
x, y, z = create_board(0, 0, 0)
board_line, = ax.plot(x, y, z, 'b-', linewidth=3)
board_fill = ax.plot_surface(np.array([x[:-1]]), np.array([y[:-1]]), 
                              np.array([z[:-1]]), alpha=0.6, color='cyan')

# Draw orientation axes on the board
def draw_axes(pitch_deg, roll_deg, yaw_deg):
    pitch_rad = np.radians(pitch_deg)
    roll_rad = np.radians(roll_deg)
    yaw_rad = np.radians(yaw_deg)
    
    rot_yaw = np.array([
        [np.cos(yaw_rad), -np.sin(yaw_rad), 0],
        [np.sin(yaw_rad), np.cos(yaw_rad), 0],
        [0, 0, 1]
    ])
    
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
    
    rot_matrix = rot_yaw @ rot_pitch @ rot_roll
    
    # Define axis vectors
    x_axis = rot_matrix @ np.array([1.5, 0, 0])
    y_axis = rot_matrix @ np.array([0, 1.5, 0])
    z_axis = rot_matrix @ np.array([0, 0, 1.5])
    
    return x_axis, y_axis, z_axis

# Initial axes
x_axis, y_axis, z_axis = draw_axes(0, 0, 0)
x_arrow = ax.quiver(0, 0, 0, x_axis[0], x_axis[1], x_axis[2], 
                    color='r', arrow_length_ratio=0.2, linewidth=2.5, label='X (Roll)')
y_arrow = ax.quiver(0, 0, 0, y_axis[0], y_axis[1], y_axis[2], 
                    color='g', arrow_length_ratio=0.2, linewidth=2.5, label='Y (Pitch)')
z_arrow = ax.quiver(0, 0, 0, z_axis[0], z_axis[1], z_axis[2], 
                    color='b', arrow_length_ratio=0.2, linewidth=2.5, label='Z (Yaw)')

# Draw reference ground plane
xx, yy = np.meshgrid([-3, 3], [-3, 3])
zz = np.zeros_like(xx) - 0.1
ax.plot_surface(xx, yy, zz, alpha=0.1, color='gray')

# Draw reference axes
ax.quiver(0, 0, 0, 2, 0, 0, color='pink', alpha=0.3, linewidth=1, arrow_length_ratio=0.1)
ax.quiver(0, 0, 0, 0, 2, 0, color='lightgreen', alpha=0.3, linewidth=1, arrow_length_ratio=0.1)
ax.quiver(0, 0, 0, 0, 0, 2, color='lightblue', alpha=0.3, linewidth=1, arrow_length_ratio=0.1)

# Set plot properties
ax.set_xlim([-3, 3])
ax.set_ylim([-3, 3])
ax.set_zlim([-3, 3])
ax.set_xlabel('X (Forward)', fontsize=10, fontweight='bold')
ax.set_ylabel('Y (Left)', fontsize=10, fontweight='bold')
ax.set_zlabel('Z (Up)', fontsize=10, fontweight='bold')
ax.set_title('MPU6050 Full 3D Visualization (Pitch, Roll & Yaw)', 
             fontsize=14, fontweight='bold')
ax.legend(loc='upper left')

# Set viewing angle
ax.view_init(elev=20, azim=45)

# Text display
info_text = fig.text(0.02, 0.98, '', fontsize=12, verticalalignment='top',
                     family='monospace',
                     bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9))

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print(f"Connected to {SERIAL_PORT}")
except:
    print(f"Error: Could not open serial port {SERIAL_PORT}")
    exit(1)

def animate(frame):
    global pitch, roll, yaw, board_fill, x_arrow, y_arrow, z_arrow
    
    try:
        if ser.in_waiting:
            line_data = ser.readline().decode('utf-8').strip()
            values = line_data.split(',')
            
            if len(values) >= 3:
                pitch = float(values[0])
                roll = float(values[1])
                yaw = float(values[2])
                
                # Update board
                x, y, z = create_board(pitch, roll, yaw)
                board_line.set_data_3d(x, y, z)
                
                # Remove old surface and create new one
                board_fill.remove()
                xx, yy = np.meshgrid([x[0], x[1]], [y[0], y[3]])
                zz = np.array([[z[0], z[1]], [z[3], z[2]]])
                board_fill = ax.plot_surface(xx, yy, zz, alpha=0.6, color='cyan')
                
                # Update axes arrows
                x_axis, y_axis, z_axis = draw_axes(pitch, roll, yaw)
                x_arrow.remove()
                y_arrow.remove()
                z_arrow.remove()
                
                x_arrow = ax.quiver(0, 0, 0, x_axis[0], x_axis[1], x_axis[2], 
                                   color='r', arrow_length_ratio=0.2, linewidth=2.5)
                y_arrow = ax.quiver(0, 0, 0, y_axis[0], y_axis[1], y_axis[2], 
                                   color='g', arrow_length_ratio=0.2, linewidth=2.5)
                z_arrow = ax.quiver(0, 0, 0, z_axis[0], z_axis[1], z_axis[2], 
                                   color='b', arrow_length_ratio=0.2, linewidth=2.5)
                
                # Update text with detailed information
                info_text.set_text(
                    f'Pitch (Y-axis): {pitch:+7.2f}°\n'
                    f'Roll  (X-axis): {roll:+7.2f}°\n'
                    f'Yaw   (Z-axis): {yaw:+7.2f}°'
                )
                
    except Exception as e:
        print(f"Error: {e}")
    
    return board_line,

# Create animation
ani = animation.FuncAnimation(fig, animate, interval=50, cache_frame_data=False)

plt.tight_layout()
plt.show()

# Cleanup
ser.close()