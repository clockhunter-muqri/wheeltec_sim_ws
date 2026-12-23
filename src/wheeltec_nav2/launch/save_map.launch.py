# SIMULATION version of save_map.launch.py
# Saves the current /map (from slam_toolbox or cartographer) as WHEELTEC.pgm/.yaml into:
#   1. src/wheeltec_nav2/map/                         (permanent copy, survives rebuilds)
#   2. install/wheeltec_nav2/share/wheeltec_nav2/map/  (what wheeltec_nav2.launch.py loads)
# (the robot's version pointed the backup at src/wheeltec_robot_nav2, which does not exist here)
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import RegisterEventHandler
from launch.event_handlers import OnProcessExit
import launch_ros.actions


def generate_launch_description():
    pkg_share = get_package_share_directory('wheeltec_nav2')
    # install/wheeltec_nav2/share/wheeltec_nav2 -> workspace root
    workspace_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(pkg_share))))

    install_map_path = os.path.join(pkg_share, 'map', 'WHEELTEC')
    src_map_path = os.path.join(workspace_root, 'src', 'wheeltec_nav2', 'map', 'WHEELTEC')
    print(f'Saving map to: {src_map_path}')
    print(f'          and: {install_map_path}')
    os.makedirs(os.path.dirname(install_map_path), exist_ok=True)
    os.makedirs(os.path.dirname(src_map_path), exist_ok=True)

    params = [{'save_map_timeout': 20000.0}, {'free_thresh_default': 0.196}, {'use_sim_time': True}]
    save_src = launch_ros.actions.Node(
        package='nav2_map_server', executable='map_saver_cli', name='map_saver_src',
        output='screen', arguments=['-f', src_map_path], parameters=params)
    save_install = launch_ros.actions.Node(
        package='nav2_map_server', executable='map_saver_cli', name='map_saver_install',
        output='screen', arguments=['-f', install_map_path], parameters=params)

    # run one after the other (with --symlink-install both may point to the same file)
    return LaunchDescription([
        save_src,
        RegisterEventHandler(OnProcessExit(target_action=save_src, on_exit=[save_install])),
    ])
