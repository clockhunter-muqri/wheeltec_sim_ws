#!/usr/bin/env python3
# SIMULATION version of wheeltec_nav2.launch.py
# Same as the robot: turn_on_wheeltec_robot + wheeltec_lidar + Nav2 bringup with
# param/nav_param_${ROBOT_TYPE}.yaml (default s300_pro) and map/WHEELTEC.yaml.
# Differences: use_sim_time defaults to true; nav2_waypoint_cycle and the ultrasonic
# layer are not started (those packages are robot-only).
# Gazebo must already be running.
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    robot_type = os.getenv('ROBOT_TYPE', 's300_pro').lower()

    wheeltec_nav_dir = get_package_share_directory('wheeltec_nav2')
    wheeltec_launch_dir = os.path.join(get_package_share_directory('turn_on_wheeltec_robot'), 'launch')
    wheeltec_nav_launch_dir = os.path.join(wheeltec_nav_dir, 'launch')

    param_file_path = os.path.join(wheeltec_nav_dir, 'param', f'nav_param_{robot_type}.yaml')
    map_file = LaunchConfiguration('map', default=os.path.join(wheeltec_nav_dir, 'map', 'WHEELTEC.yaml'))
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    params = LaunchConfiguration('params', default=param_file_path)

    return LaunchDescription([
        DeclareLaunchArgument('map', default_value=map_file, description='Full path to map file to load'),
        DeclareLaunchArgument('params', default_value=param_file_path, description='Full path to param file'),
        DeclareLaunchArgument('use_sim_time', default_value='true', description='Use simulation (Gazebo) clock'),

        IncludeLaunchDescription(PythonLaunchDescriptionSource(
            [wheeltec_launch_dir, '/turn_on_wheeltec_robot.launch.py'])),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(
            [wheeltec_launch_dir, '/wheeltec_lidar.launch.py'])),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([wheeltec_nav_launch_dir, '/bringup_launch.py']),
            launch_arguments={'map': map_file, 'use_sim_time': use_sim_time,
                              'params_file': params}.items()),
    ])
