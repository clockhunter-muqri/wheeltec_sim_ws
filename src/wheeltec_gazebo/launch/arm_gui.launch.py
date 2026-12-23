# Simple arm control GUI: one slider per joint, sends trajectories to rm_group_controller.
# Needs the arm ENABLED (enable_arm: true). Works without MoveIt. In the window pick
#   controller manager: /controller_manager   controller: rm_group_controller
# then press the red power button to enable the sliders.
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='rqt_joint_trajectory_controller',
            executable='rqt_joint_trajectory_controller',
            output='screen',
            parameters=[{'use_sim_time': True}]),
    ])
