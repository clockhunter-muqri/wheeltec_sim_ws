# SIMULATION version of wheeltec_ekf.launch.py (same configs as the robot + use_sim_time).
# Note: on the robot the carto node was named 'carto_ekf_filter_node' while ekf_carto.yaml
# is keyed 'ekf_filter_node', so its settings were silently ignored. Here both nodes are
# named 'ekf_filter_node' so each YAML file is really applied.
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory('turn_on_wheeltec_robot')
    ekf_config = Path(share, 'config', 'ekf.yaml')
    ekf_carto_config = Path(share, 'config', 'ekf_carto.yaml')

    carto_slam = LaunchConfiguration('carto_slam', default='false')

    return LaunchDescription([
        DeclareLaunchArgument('carto_slam', default_value='false'),
        Node(
            condition=IfCondition(carto_slam),
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node',
            parameters=[ekf_carto_config, {'use_sim_time': True}],
            remappings=[('/odometry/filtered', 'odom_combined')]),
        Node(
            condition=UnlessCondition(carto_slam),
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node',
            parameters=[ekf_config, {'use_sim_time': True}],
            remappings=[('/odometry/filtered', 'odom_combined')]),
    ])
