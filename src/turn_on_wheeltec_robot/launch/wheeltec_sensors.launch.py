# SIMULATION version of wheeltec_sensors.launch.py (robot + lidar fusion + camera info)
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    launch_dir = os.path.join(get_package_share_directory('turn_on_wheeltec_robot'), 'launch')
    inc = lambda f: IncludeLaunchDescription(PythonLaunchDescriptionSource(os.path.join(launch_dir, f)))
    return LaunchDescription([
        inc('turn_on_wheeltec_robot.launch.py'),
        inc('wheeltec_lidar.launch.py'),
        inc('wheeltec_camera.launch.py'),
    ])
