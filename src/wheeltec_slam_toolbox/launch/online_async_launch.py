# SIMULATION version of online_async_launch.py
# Same as the robot: starts turn_on_wheeltec_robot + wheeltec_lidar + slam_toolbox (async).
# Only change: use_sim_time=true. Gazebo must already be running.
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import launch_ros.actions


def generate_launch_description():
    launch_dir = os.path.join(get_package_share_directory('turn_on_wheeltec_robot'), 'launch')

    wheeltec_robot = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(launch_dir, 'turn_on_wheeltec_robot.launch.py')))
    wheeltec_lidar = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(launch_dir, 'wheeltec_lidar.launch.py')))

    return LaunchDescription([
        wheeltec_robot, wheeltec_lidar,
        launch_ros.actions.Node(
            parameters=[
                get_package_share_directory('wheeltec_slam_toolbox') + '/config/mapper_params_online_async.yaml',
                {'use_sim_time': True},
            ],
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            remappings=[('odom', 'odom_combined')]),
    ])
