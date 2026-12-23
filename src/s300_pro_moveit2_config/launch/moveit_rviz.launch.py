# SIMULATION version of moveit_rviz.launch.py  (the arm control GUI)
# Opens RViz with the MotionPlanning panel: drag the gripper marker, then Plan / Execute.
# Same as the robot's version, plus use_sim_time and the Gazebo URDF.
# Needs: wheeltec_gazebo running + rm_bringup s300_pro_real_robot.launch.py (move_group).
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():
    sim_urdf = os.path.join(get_package_share_directory('wheeltec_gazebo'),
                            'urdf', 's300_pro_gazebo.urdf.xacro')
    moveit_config = (MoveItConfigsBuilder('s300_pro_description', package_name='s300_pro_moveit2_config')
                     .robot_description(file_path=sim_urdf)
                     .to_moveit_configs())

    rviz_config = LaunchConfiguration('rviz_config')
    return LaunchDescription([
        DeclareLaunchArgument('rviz_config',
                              default_value=str(moveit_config.package_path / 'config' / 'moveit.rviz')),
        Node(
            package='rviz2',
            executable='rviz2',
            output='log',
            arguments=['-d', rviz_config],
            parameters=[
                moveit_config.robot_description,
                moveit_config.robot_description_semantic,
                moveit_config.planning_pipelines,
                moveit_config.robot_description_kinematics,
                moveit_config.joint_limits,
                {'use_sim_time': True},
            ]),
    ])
