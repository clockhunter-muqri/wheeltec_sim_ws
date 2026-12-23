# SIMULATION version of real_robot_moveit.launch.py  (starts move_group)
# Same move_group settings as the robot. Differences:
#   * robot_description = the Gazebo URDF (same arm, plus sensor frames) so MoveIt and
#     robot_state_publisher describe exactly the same robot
#   * use_sim_time = true
# Trajectories go to /rm_group_controller/follow_joint_trajectory, served by Gazebo's
# ros2_control (on the robot, rm_control serves the same action).
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.parameter_descriptions import ParameterValue
from moveit_configs_utils import MoveItConfigsBuilder
from moveit_configs_utils.launch_utils import DeclareBooleanLaunchArg, add_debuggable_node


def sim_moveit_config():
    sim_urdf = os.path.join(get_package_share_directory('wheeltec_gazebo'),
                            'urdf', 's300_pro_gazebo.urdf.xacro')
    return (MoveItConfigsBuilder('s300_pro_description', package_name='s300_pro_moveit2_config')
            .robot_description(file_path=sim_urdf)
            .to_moveit_configs())


def generate_launch_description():
    moveit_config = sim_moveit_config()
    ld = LaunchDescription()

    ld.add_action(DeclareBooleanLaunchArg('debug', default_value=False))
    ld.add_action(DeclareBooleanLaunchArg('allow_trajectory_execution', default_value=True))
    ld.add_action(DeclareBooleanLaunchArg('publish_monitored_planning_scene', default_value=True))
    ld.add_action(DeclareLaunchArgument('capabilities', default_value=''))
    ld.add_action(DeclareLaunchArgument('disable_capabilities', default_value=''))
    ld.add_action(DeclareBooleanLaunchArg('monitor_dynamics', default_value=False))

    should_publish = LaunchConfiguration('publish_monitored_planning_scene')

    move_group_configuration = {
        'publish_robot_description_semantic': True,
        'allow_trajectory_execution': LaunchConfiguration('allow_trajectory_execution'),
        'capabilities': ParameterValue(LaunchConfiguration('capabilities'), value_type=str),
        'disable_capabilities': ParameterValue(LaunchConfiguration('disable_capabilities'), value_type=str),
        'publish_planning_scene': should_publish,
        'publish_geometry_updates': should_publish,
        'publish_state_updates': should_publish,
        'publish_transforms_updates': should_publish,
        'monitor_dynamics': False,
    }

    trajectory_execution = {
        'moveit_manage_controllers': False,
        'trajectory_execution.allowed_execution_duration_scaling': 1.2,
        'trajectory_execution.allowed_goal_duration_margin': 0.5,
        'trajectory_execution.allowed_start_tolerance': 0.15,
    }

    add_debuggable_node(
        ld,
        package='moveit_ros_move_group',
        executable='move_group',
        commands_file=str(moveit_config.package_path / 'launch' / 'gdb_settings.gdb'),
        output='screen',
        parameters=[moveit_config.to_dict(), move_group_configuration, trajectory_execution,
                    {'use_sim_time': True}],
        extra_debug_args=['--debug'],
    )
    return ld
