# SIMULATION version of wheeltec_camera.launch.py
# The chassis Gemini camera is a Gazebo sensor and is always on:
#   /camera/color/image_raw  /camera/depth/image_raw  /camera/depth/points
from launch import LaunchDescription
from launch.actions import LogInfo


def generate_launch_description():
    return LaunchDescription([
        LogInfo(msg='[SIM] Chassis camera is simulated by Gazebo and already running '
                    '(/camera/color/image_raw, /camera/depth/image_raw, /camera/depth/points).'),
    ])
