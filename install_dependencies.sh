#!/usr/bin/env bash
# Installs everything the Wheeltec S300 Pro simulation needs on
# Ubuntu 22.04 + ROS 2 Humble (desktop). Safe to run more than once.
#
#   cd ~/wheeltec_sim_ws
#   bash install_dependencies.sh
set -e

echo "=== Wheeltec S300 Pro simulation: installing dependencies ==="

# ---------------------------------------------------------------- checks
if ! grep -q 'VERSION_ID="22.04"' /etc/os-release; then
  echo "WARNING: this is not Ubuntu 22.04. ROS 2 Humble + Gazebo Classic expect 22.04."
fi
if [ ! -f /opt/ros/humble/setup.bash ]; then
  echo "ERROR: /opt/ros/humble not found. Install ROS 2 Humble (desktop) first:"
  echo "  https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html"
  exit 1
fi

WS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ---------------------------------------------------------------- apt packages
sudo apt update
sudo apt install -y \
  python3-colcon-common-extensions python3-rosdep python3-vcstool \
  ros-humble-xacro \
  ros-humble-robot-state-publisher \
  ros-humble-joint-state-publisher ros-humble-joint-state-publisher-gui \
  ros-humble-gazebo-ros-pkgs \
  ros-humble-gazebo-ros2-control \
  ros-humble-ros2-control ros-humble-ros2-controllers \
  ros-humble-controller-manager \
  ros-humble-joint-state-broadcaster ros-humble-joint-trajectory-controller \
  ros-humble-rqt-joint-trajectory-controller \
  ros-humble-robot-localization ros-humble-diagnostic-updater \
  ros-humble-imu-filter-madgwick \
  ros-humble-slam-toolbox \
  ros-humble-cartographer-ros \
  ros-humble-navigation2 ros-humble-nav2-bringup ros-humble-nav2-mppi-controller \
  ros-humble-moveit ros-humble-tl-expected \
  ros-humble-rviz2 ros-humble-rqt-image-view ros-humble-tf2-tools

# optional: same IK solver as the real robot (not required, KDL is the default)
sudo apt install -y ros-humble-trac-ik-kinematics-plugin 2>/dev/null \
  && echo "trac_ik installed (optional)" \
  || echo "trac_ik not available from apt - fine, the simulation uses KDL"

# ---------------------------------------------------------------- rosdep
if [ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]; then
  sudo rosdep init
fi
rosdep update
# shellcheck disable=SC1091
source /opt/ros/humble/setup.bash
cd "$WS_DIR"
rosdep install --from-paths src --ignore-src -r -y || \
  echo "rosdep reported something it could not resolve - check the lines above"

# ---------------------------------------------------------------- ~/.bashrc
add_line() { grep -qxF "$1" ~/.bashrc || echo "$1" >> ~/.bashrc; }
add_line "# >>> wheeltec simulation >>>"
add_line "source /opt/ros/humble/setup.bash"
add_line "source /usr/share/gazebo/setup.sh"
add_line "[ -f $WS_DIR/install/setup.bash ] && source $WS_DIR/install/setup.bash"
add_line "export ROBOT_TYPE=s300_pro"
add_line "export ROS_LOCALHOST_ONLY=1   # keep the simulation off the network (no clash with a real robot)"
add_line "# <<< wheeltec simulation <<<"

echo
echo "=== Done. Next: ==="
echo "  cd $WS_DIR && colcon build --symlink-install"
echo "  then open a NEW terminal (so ~/.bashrc is reloaded)"
