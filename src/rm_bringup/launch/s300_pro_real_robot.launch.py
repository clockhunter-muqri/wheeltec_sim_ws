# SIMULATION version of s300_pro_real_robot.launch.py
# (file name kept so the usual command still works:
#    ros2 launch rm_bringup s300_pro_real_robot.launch.py)
#
# Real robot starts:                              Simulation:
#   rm_driver (arm over TCP)               ->     Gazebo ros2_control (already running)
#   rm_description s300_pro_display (RSP)  ->     robot_state_publisher in wheeltec_gazebo
#   rm_control (FollowJointTrajectory)     ->     rm_group_controller in Gazebo (same action name)
#   hand-eye static TF gripper->camera     ->     fixed joint gripper->camera_arm_link in the URDF
#   s300_pro_moveit2_config move_group     ->     SAME (real_robot_moveit.launch.py)
#
# NOTE: needs the arm ENABLED (enable_arm: true in wheeltec_gazebo/config/robot_settings.yaml).
# With enable_arm: true and start_moveit: true, wheeltec_gazebo.launch.py ALREADY starts
# move_group, so you do not need this file. Use it only with start_moveit: false.
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, LogInfo
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    moveit_launch = os.path.join(get_package_share_directory('s300_pro_moveit2_config'),
                                 'launch', 'real_robot_moveit.launch.py')
    return LaunchDescription([
        LogInfo(msg='[SIM] rm_bringup: starting move_group. The arm must be enabled '
                    '(enable_arm: true) and move_group must not already be running.'),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(moveit_launch)),
    ])
