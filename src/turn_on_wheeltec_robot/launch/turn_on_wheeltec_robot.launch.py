# SIMULATION version of turn_on_wheeltec_robot.launch.py
#
# Real robot starts:                          Simulation starts:
#   base_serial (STM32 driver)          ->    nothing (Gazebo planar_move plugin does it)
#   robot_mode_description (static TFs) ->    nothing (frames are in the Gazebo URDF)
#   base_footprint->base_link static TF ->    nothing (fixed joint in the Gazebo URDF)
#   wheeltec_ekf (robot_localization)   ->    SAME, with use_sim_time
#   imu_filter_madgwick                 ->    SAME, with use_sim_time
#
# Gazebo must already be running:  ros2 launch wheeltec_gazebo wheeltec_gazebo.launch.py
import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, LogInfo
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
import launch_ros.actions


def generate_launch_description():
    bringup_dir = get_package_share_directory('turn_on_wheeltec_robot')
    launch_dir = os.path.join(bringup_dir, 'launch')
    imu_config = Path(bringup_dir, 'config', 'imu.yaml')

    carto_slam = LaunchConfiguration('carto_slam', default='false')
    carto_slam_dec = DeclareLaunchArgument('carto_slam', default_value='false')

    robot_ekf = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(launch_dir, 'wheeltec_ekf.launch.py')),
        launch_arguments={'carto_slam': carto_slam}.items())

    # Named explicitly so the 'imu_filter_madgwick:' section of imu.yaml is applied
    imu_filter_node = launch_ros.actions.Node(
        package='imu_filter_madgwick',
        executable='imu_filter_madgwick_node',
        name='imu_filter_madgwick',
        parameters=[imu_config, {'use_sim_time': True}])

    return LaunchDescription([
        carto_slam_dec,
        LogInfo(msg='[SIM] turn_on_wheeltec_robot: EKF + IMU filter (driver is Gazebo)'),
        robot_ekf,
        imu_filter_node,
    ])
