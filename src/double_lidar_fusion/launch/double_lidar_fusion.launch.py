# SIM VERSION of double_lidar_fusion.launch.py
# Same node and values as the robot. Changes: use_sim_time added, and the parameter
# names now match the ones lidar_fusion.cpp actually declares (the original launch
# used 'lidar1_rotate' etc., which the node ignored and fell back to the same defaults).
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        Node(
            package='double_lidar_fusion',
            executable='lidar_fusion',
            parameters=[{
                'use_sim_time': use_sim_time,
                'scan1_topic': '/scan1',
                'scan2_topic': '/scan2',
                'frame_id': 'laser',
                'fused_topic': 'scan',
                'lidar1_angle_deg': 45.0,
                'lidar1_x_offset_m': 0.3,
                'lidar1_y_offset_m': 0.235,
                'lidar2_angle_deg': -135.0,
                'lidar2_x_offset_m': -0.3,
                'lidar2_y_offset_m': -0.235,
                # drop points inside the robot footprint (0.74 x 0.60 m) + 4 cm margin,
                # so the robot never sees its own body as an obstacle
                'self_filter_x_min_m': -0.41,
                'self_filter_x_max_m': 0.41,
                'self_filter_y_min_m': -0.34,
                'self_filter_y_max_m': 0.34,
            }],
        ),
    ])
