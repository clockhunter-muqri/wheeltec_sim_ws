import os
import yaml
from launch import LaunchDescription
from launch.actions import TimerAction
from launch.actions import IncludeLaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition, UnlessCondition
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, TextSubstitution
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory
import xacro


def load_file(package_name, file_path):
    package_path = get_package_share_directory(package_name)
    absolute_file_path = os.path.join(package_path, file_path)

    try:
        with open(absolute_file_path, "r") as file:
            return file.read()
    except EnvironmentError:  # parent of IOError, OSError *and* WindowsError where available
        return None


def load_yaml(package_name, file_path):
    package_path = get_package_share_directory(package_name)
    absolute_file_path = os.path.join(package_path, file_path)

    try:
        with open(absolute_file_path, "r") as file:
            return yaml.safe_load(file)
    except EnvironmentError:  # parent of IOError, OSError *and* WindowsError where available
        return None

def get_robot_config():
    # 获取环境变量，如果未设置则默认为 'eco65'
    robot_type = os.getenv('ROBOT_TYPE', 's300_pro').lower()
    
    # 定义不同机器人型号对应的配置
    robot_configs = {
        'eco65': {
            'moveit2_package': 'rm_eco65_moveit2_config',
            'srdf_file': 'config/rm_eco65_description.srdf',

            'real_robot_package': 'rm_bringup',
            'launch_file': 'eco65_real_robot.launch.py'
        },
        's300_pro': {
            'moveit2_package': 's300_pro_moveit2_config',
            'srdf_file': 'config/s300_pro_description.srdf',

            'real_robot_package': 'rm_bringup',
            'launch_file': 's300_pro_real_robot.launch.py'
        },
        's300_mini': {
            'moveit2_package': 's300_mini_moveit2_config',
            'srdf_file': 'config/s300_mini_description.srdf',

            'real_robot_package': 'rm_bringup',
            'launch_file': 's300_mini_real_robot.launch.py'
        }
    }
    
    # 获取对应配置，如果不存在则使用默认配置
    config = robot_configs.get(robot_type)
    if config is None:
        print(f"Warning: Unknown robot type '{robot_type}', using default 'eco65' configuration")
        config = robot_configs['eco65']
    
    return config

def generate_launch_description():
   
 # 获取机器人配置
    robot_config = get_robot_config()
    
    # 使用对应的配置文件
    robot_description_semantic_config = load_file(
        robot_config['moveit2_package'],
        robot_config['srdf_file']
    )
    robot_description_semantic = {
        "robot_description_semantic": robot_description_semantic_config
    }

    # 启动对应的机器人
    realman = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare(robot_config['real_robot_package']),
                'launch',
                robot_config['launch_file']
            ])
        ])
    )



    moveit_cartesian_node = TimerAction(
        period=3.0,  # 3秒延时
        actions=[
            Node(
                package="arm_demo",  # 节点所在的软件包名
                executable="moveit_cartesian",  # 节点的可执行文件名
                name="arm_moveit_cartesian",  # 节点名称
                parameters=[  # 节点参数
                    robot_description_semantic,  # 机器人模型参数
                    {'use_sim_time': True},  # SIM
                ]
            )
        ]
    )

    return LaunchDescription([
            
            realman,#启动机械臂
            moveit_cartesian_node
    ])

    
