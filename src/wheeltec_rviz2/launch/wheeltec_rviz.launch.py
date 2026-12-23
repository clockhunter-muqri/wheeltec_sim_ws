# SIMULATION version of wheeltec_rviz.launch.py (same RViz config, use_sim_time on)
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    package_dir = get_package_share_directory('wheeltec_rviz2')
    rviz_config_file = LaunchConfiguration('rviz_config')
    return LaunchDescription([
        DeclareLaunchArgument(
            'rviz_config',
            default_value=os.path.join(package_dir, 'rviz', 'wheeltec.rviz'),
            description='Full path to the RVIZ config file to use'),
        Node(
            package='rviz2',
            executable='rviz2',
            output='screen',
            arguments=['-d', rviz_config_file],
            parameters=[{'use_sim_time': True}]),
    ])
