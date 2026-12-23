# SIMULATION version of wheeltec_lidar.launch.py
# Real: lslidar_double_launch.py (2 drivers -> /scan1 /scan2) + double_lidar_fusion -> /scan
# Sim : the two lidars are Gazebo sensors (always on); only the SAME fusion node is started.
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    fusion_dir = get_package_share_directory('double_lidar_fusion')
    return LaunchDescription([
        IncludeLaunchDescription(PythonLaunchDescriptionSource(
            os.path.join(fusion_dir, 'launch', 'double_lidar_fusion.launch.py'))),
    ])
