#!/usr/bin/env python3
"""
STEP 0 of every session: "switch the robot on".

Starts Gazebo Classic with the room world, spawns the S300 Pro + ECO65 arm and
starts everything the real hardware would provide:
  * robot_state_publisher (full TF tree incl. lidar / camera / IMU frames)
  * chassis motion  (/cmd_vel -> /odom)          [replaces STM32 driver]
  * IMU             (/imu/data_raw)
  * 2 lidars        (/scan1, /scan2)
  * chassis camera  (/camera/...)
  * arm controllers (joint_state_broadcaster + rm_group_controller): always,
    so the arm is held still in its zero pose
  * ARM features (only if enable_arm is true in config/robot_settings.yaml):
      wrist camera (/camera_arm/...), move_group (MoveIt), optional MoveIt RViz

Settings: src/wheeltec_gazebo/config/robot_settings.yaml (default: arm disabled).
Each setting can be overridden for one run, e.g.  enable_arm:=true  gui:=false

After this is running, use the normal Wheeltec commands in other terminals, e.g.
  ros2 launch wheeltec_slam_toolbox online_async_launch.py
  ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py
"""
import os

import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription, LogInfo,
                            OpaqueFunction, RegisterEventHandler, SetEnvironmentVariable)
from launch.conditions import IfCondition, UnlessCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
import xacro
from xml.dom import minidom

DEFAULT_SETTINGS = {
    'enable_arm': False,
    'start_moveit': True,
    'moveit_rviz': False,
    'arm_camera': True,
    'gui': True,
}


def load_settings(path):
    settings = dict(DEFAULT_SETTINGS)
    try:
        with open(path) as f:
            loaded = yaml.safe_load(f) or {}
        settings.update({k: v for k, v in loaded.items() if k in DEFAULT_SETTINGS})
    except (OSError, yaml.YAMLError) as e:
        print(f'[wheeltec_gazebo] could not read {path} ({e}), using defaults')
    return {k: str(bool(v)).lower() for k, v in settings.items()}


def build_robot_description(xacro_file, enable_arm, arm_camera):
    """Run xacro and strip every XML comment.

    gazebo_ros2_control hands the robot description to ROS as a command-line argument;
    long comments in it make rcl's argument parser fail ("arguments.c:343") and the
    controller manager never starts. Without comments the model is identical.
    """
    doc = xacro.process_file(xacro_file, mappings={'enable_arm': enable_arm,
                                                   'arm_camera': arm_camera})
    dom = minidom.parseString(doc.toxml())

    def strip(node):
        for child in list(node.childNodes):
            if child.nodeType == child.COMMENT_NODE:
                node.removeChild(child)
            else:
                strip(child)
    strip(dom)
    return dom.documentElement.toxml()


def both(a, b):
    """IfCondition that is true only when both launch configurations are 'true'."""
    return IfCondition(PythonExpression(["'", a, "' == 'true' and '", b, "' == 'true'"]))


def generate_launch_description():
    pkg_share = get_package_share_directory('wheeltec_gazebo')
    gazebo_ros_share = get_package_share_directory('gazebo_ros')
    rm_description_share = get_package_share_directory('rm_description')

    settings_file = os.path.join(pkg_share, 'config', 'robot_settings.yaml')
    settings = load_settings(settings_file)

    # Let Gazebo find package://rm_description/meshes/... (needs the folder that CONTAINS rm_description)
    paths = [os.path.dirname(rm_description_share), '/usr/share/gazebo-11/models']
    if os.environ.get('GAZEBO_MODEL_PATH'):
        paths.append(os.environ['GAZEBO_MODEL_PATH'])
    model_path = os.pathsep.join(paths)

    world = LaunchConfiguration('world')
    gui = LaunchConfiguration('gui')
    enable_arm = LaunchConfiguration('enable_arm')
    start_moveit = LaunchConfiguration('start_moveit')
    moveit_rviz = LaunchConfiguration('moveit_rviz')
    arm_camera = LaunchConfiguration('arm_camera')
    x, y, yaw = LaunchConfiguration('x'), LaunchConfiguration('y'), LaunchConfiguration('yaw')

    xacro_file = os.path.join(pkg_share, 'urdf', 's300_pro_gazebo.urdf.xacro')

    gzserver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gazebo_ros_share, 'launch', 'gzserver.launch.py')),
        launch_arguments={'world': world, 'verbose': 'false'}.items())

    gzclient = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gazebo_ros_share, 'launch', 'gzclient.launch.py')),
        condition=IfCondition(gui))

    def make_robot_state_publisher(context):
        description = build_robot_description(
            xacro_file,
            enable_arm.perform(context).lower(),
            arm_camera.perform(context).lower())
        return [Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': description, 'use_sim_time': True}])]

    robot_state_publisher = OpaqueFunction(function=make_robot_state_publisher)

    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_s300_pro',
        output='screen',
        arguments=['-topic', 'robot_description', '-entity', 's300_pro',
                   '-x', x, '-y', y, '-z', '0.02', '-Y', yaw,
                   '-timeout', '120'])

    # ------------------------------------------------------------ arm (only if enabled)
    # Always started: they hold the arm in place (a free arm would flop under gravity)
    joint_state_broadcaster = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager',
                   '--controller-manager-timeout', '120'],
        output='screen')

    arm_controller = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['rm_group_controller', '--controller-manager', '/controller_manager',
                   '--controller-manager-timeout', '120'],
        output='screen')

    moveit_share = get_package_share_directory('s300_pro_moveit2_config')
    move_group = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(moveit_share, 'launch', 'real_robot_moveit.launch.py')),
        condition=both(enable_arm, start_moveit))

    moveit_rviz_gui = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(moveit_share, 'launch', 'moveit_rviz.launch.py')),
        condition=both(enable_arm, moveit_rviz))

    return LaunchDescription([
        DeclareLaunchArgument('world', default_value=os.path.join(pkg_share, 'worlds', 'wheeltec_room.world')),
        DeclareLaunchArgument('gui', default_value=settings['gui']),
        DeclareLaunchArgument('enable_arm', default_value=settings['enable_arm'],
                              description='true: arm usable (MoveIt, wrist camera); false: arm parked'),
        DeclareLaunchArgument('start_moveit', default_value=settings['start_moveit']),
        DeclareLaunchArgument('moveit_rviz', default_value=settings['moveit_rviz']),
        DeclareLaunchArgument('arm_camera', default_value=settings['arm_camera']),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('yaw', default_value='0.0'),

        SetEnvironmentVariable('GAZEBO_MODEL_PATH', model_path),
        # work fully offline: never try to download models from the internet
        SetEnvironmentVariable('GAZEBO_MODEL_DATABASE_URI', ''),

        LogInfo(msg=['[wheeltec_gazebo] settings: ', settings_file]),
        LogInfo(msg=['[wheeltec_gazebo] Starting simulated S300 Pro. enable_arm=', enable_arm]),
        gzserver,
        gzclient,
        robot_state_publisher,
        spawn_robot,

        RegisterEventHandler(OnProcessExit(
            target_action=spawn_robot,
            on_exit=[joint_state_broadcaster])),
        RegisterEventHandler(OnProcessExit(
            target_action=joint_state_broadcaster,
            on_exit=[arm_controller])),
        RegisterEventHandler(OnProcessExit(
            target_action=arm_controller,
            on_exit=[
                LogInfo(condition=UnlessCondition(enable_arm),
                        msg='[wheeltec_gazebo] Robot is ON (arm DISABLED: parked, no MoveIt). '
                            'Now run the normal Wheeltec launch files.'),
                LogInfo(condition=IfCondition(enable_arm),
                        msg='[wheeltec_gazebo] Robot is ON (arm ENABLED). '
                            'Now run the normal Wheeltec launch files.'),
                move_group,
                moveit_rviz_gui,
            ])),
    ])
