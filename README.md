# Wheeltec S300 Pro + ECO65 arm: Gazebo simulation (ROS 2 Humble)

A simulated copy of the real robot. It uses the **same package names, launch commands,
topics, frames and config files** as the robot, so what you learn here works on the
real S300 Pro. The only extra step is starting Gazebo first, which replaces switching
the robot on.

---

## 1. Install (once per SSD)

Requirements: Ubuntu 22.04 with ROS 2 Humble desktop already installed.

```bash
# put the workspace in your home folder
cd ~
tar xzf ~/Downloads/wheeltec_sim_ws.tar.gz      # creates ~/wheeltec_sim_ws

# install all libraries (asks for your password, takes 5-15 min)
cd ~/wheeltec_sim_ws
bash install_dependencies.sh
```

The installer also adds these lines to `~/.bashrc`:
`source /opt/ros/humble/setup.bash`, `source /usr/share/gazebo/setup.sh`,
the workspace `setup.bash`, `ROBOT_TYPE=s300_pro` and `ROS_LOCALHOST_ONLY=1`.

## 2. Build

```bash
cd ~/wheeltec_sim_ws
colcon build --symlink-install
```

Then **close the terminal and open a new one**. All 12 packages should report
`Finished`. If one fails, copy the error and look at the troubleshooting section.

---

## 3. Use it

Each command below runs in **its own terminal** (Ctrl+Alt+T). Stop everything with
Ctrl+C in each terminal before starting a different scenario.

### 3.0 Settings: arm on or off

File: `~/wheeltec_sim_ws/src/wheeltec_gazebo/config/robot_settings.yaml`

```yaml
enable_arm: false      # default: arm parked, no MoveIt, no wrist camera
start_moveit: true     # (arm on) also start move_group
moveit_rviz: false     # (arm on) also open the MoveIt RViz GUI
arm_camera: true       # (arm on) wrist camera
gui: true              # Gazebo window
```

- `enable_arm: false` (default): the arm is parked: its controller holds it still in
  the zero pose, like the real robot with `ENABLE_ARM=false`. No MoveIt, no wrist
  camera. Lighter; use it for SLAM and Nav2.
- `enable_arm: true`: **MoveIt (move_group) and the wrist camera start together with
  the robot**, so the arm can be moved. Set `moveit_rviz: true` to also open
  the arm GUI automatically.

Edit, save, restart the simulation. No rebuild needed. For one run only, override on
the command line instead: `ros2 launch wheeltec_gazebo wheeltec_gazebo.launch.py enable_arm:=true`

### 3.1 Switch the robot on (always first)

```bash
ros2 launch wheeltec_gazebo wheeltec_gazebo.launch.py
```

Wait for `Robot is ON (arm DISABLED ...)` or `Robot is ON (arm ENABLED)`
(30-90 s the first time). The robot spawns at (0, 0) facing +x in a 12 x 10 m room
with obstacles and a small table with three coloured cubes.

Command-line options: `gui:=false`, `enable_arm:=true`, `arm_camera:=false`,
`x:=1.0 y:=0.5 yaw:=1.57` (other start pose).

### 3.2 Drive with the keyboard

```bash
ros2 run wheeltec_robot_keyboard wheeltec_keyboard
```
Keep this terminal focused. `i` forward, `,` back, `j`/`l` turn, `k` or space stop,
`q`/`z` faster/slower.

### 3.3 SLAM: build a new map

| Terminal | Command |
|---|---|
| 1 | `ros2 launch wheeltec_gazebo wheeltec_gazebo.launch.py` |
| 2 | `ros2 launch wheeltec_slam_toolbox online_async_launch.py` |
| 3 | `ros2 launch wheeltec_rviz2 wheeltec_rviz.launch.py` |
| 4 | `ros2 run wheeltec_robot_keyboard wheeltec_keyboard` |

Terminal 2 alternative: `ros2 launch wheeltec_cartographer cartographer.launch.py`.

1. In RViz the grey map grows as you drive. If RViz shows "No map received", wait a
   few seconds after the first movement.
2. Drive slowly around the whole room (speed `z` a few times if too fast); turn on
   the spot near walls and corners so every wall is seen.
3. When the map is complete (all walls closed, no big grey holes), **save it**
   in a 5th terminal while SLAM is still running:
   ```bash
   ros2 launch wheeltec_nav2 save_map.launch.py
   ```
   It writes `WHEELTEC.pgm/.yaml` to `src/wheeltec_nav2/map/` (and the install
   folder). This replaces the map Nav2 loads.
4. Ctrl+C **all** terminals, including Gazebo.

Do not also run `turn_on_wheeltec_robot.launch.py`: the SLAM launch files already
include it (and the lidar fusion), same as on the real robot.

### 3.4 Nav2: navigate on the map

A map of the simulated room is already included, so this works before any mapping.

| Terminal | Command |
|---|---|
| 1 | `ros2 launch wheeltec_gazebo wheeltec_gazebo.launch.py` (fresh start: robot at 0, 0) |
| 2 | `ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py` |
| 3 | `ros2 launch wheeltec_rviz2 wheeltec_rviz.launch.py` |

1. Wait until terminal 2 prints `Managed nodes are active` (about 10-20 s).
2. AMCL starts with the robot at (0, 0, 0), which is where Gazebo spawns it and where
   SLAM put the map origin, so the green laser points should lie on the map walls.
   If they do not, click **2D Pose Estimate** and drag an arrow where the robot is.
3. Click **Nav2 Goal** and drag an arrow on a free spot. The robot plans (green line)
   and drives there.
4. Several goals in a row: Nav2 panel (left) > **Waypoint / Nav Through Poses Mode**,
   place goals, then **Start Waypoint Following**.

Notes:
- **Start Gazebo fresh before Nav2.** After mapping the robot is no longer at (0, 0);
  if you keep the old Gazebo running, use 2D Pose Estimate first.
- Speed is 0.1 m/s because that is the value in the robot's
  `nav_param_s300_pro.yaml`. For faster tests change `vx_max` (and `wz_max`) in
  `src/wheeltec_nav2/param/nav_param_s300_pro.yaml` and restart terminal 2.
- Footprint 0.74 x 0.60 m. Nav2 does not know about the arm: keep `enable_arm: false`,
  or fold the arm, while navigating.
- Another map: `ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py map:=/full/path/my_map.yaml`

### 3.5 Arm with MoveIt (main arm GUI)

Set `enable_arm: true` in `robot_settings.yaml` (3.0). Then:
```bash
ros2 launch wheeltec_gazebo wheeltec_gazebo.launch.py          # terminal 1 (also starts move_group)
ros2 launch s300_pro_moveit2_config moveit_rviz.launch.py      # terminal 2: arm GUI
```
(or set `moveit_rviz: true` and only run terminal 1.)

In RViz (MotionPlanning panel): drag the marker at the gripper or choose a
**Goal State** (`zero`, `look`, `place`, `right_side_look_vert`), then **Plan & Execute**.

`ros2 launch rm_bringup s300_pro_real_robot.launch.py` is the robot's command for
move_group. In simulation, use it only if you set `start_moveit: false`; otherwise
move_group would run twice.

### 3.6 Arm with sliders (no MoveIt)

Needs `enable_arm: true`.
```bash
ros2 launch wheeltec_gazebo arm_gui.launch.py
```
Choose controller manager `/controller_manager`, controller `rm_group_controller`,
click the power button, move the sliders. No collision checking.

### 3.7 Arm demo programs

Needs `enable_arm: true` and move_group running (`start_moveit: true`, the default).
```bash
ros2 launch arm_demo fk_demo.launch.py
ros2 launch arm_demo ik_demo.launch.py
ros2 launch arm_demo move_circle.launch.py
ros2 launch arm_demo moveit_cartesian.launch.py
```

### 3.8 Cameras

```bash
ros2 run rqt_image_view rqt_image_view
```
`/camera/color/image_raw` (chassis, always on), `/camera_arm/color/image_raw`
(wrist, only with the arm enabled). Depth: `/camera/depth/image_raw`,
point cloud: `/camera/depth/points`.

### 3.9 Navigation and arm together

Set `enable_arm: true` and `moveit_rviz: true`. Run 3.4 (Gazebo, Nav2, RViz). Drive
to the table (near x = -2, y = -3) with Nav2, then move the arm in the MoveIt RViz.
Return the arm to `zero` before driving again.

---

## 4. Real robot vs. simulation: same commands

| What | Command (identical on both) | Simulation note |
|---|---|---|
| Start the robot | *(power switch)* | `ros2 launch wheeltec_gazebo wheeltec_gazebo.launch.py` |
| Base + EKF | `ros2 launch turn_on_wheeltec_robot turn_on_wheeltec_robot.launch.py` | driver replaced by Gazebo |
| Keyboard | `ros2 run wheeltec_robot_keyboard wheeltec_keyboard` | unchanged |
| slam_toolbox | `ros2 launch wheeltec_slam_toolbox online_async_launch.py` | |
| Cartographer | `ros2 launch wheeltec_cartographer cartographer.launch.py` | |
| Save map | `ros2 launch wheeltec_nav2 save_map.launch.py` | |
| Nav2 | `ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py` | |
| Arm bringup | `ros2 launch rm_bringup s300_pro_real_robot.launch.py` | automatic with `enable_arm: true` |
| Arm GUI | `ros2 launch s300_pro_moveit2_config moveit_rviz.launch.py` | |
| Cameras | `gemini_car` / `gemini_arm` launches | always on in Gazebo, no launch needed |
| gmapping | `ros2 launch slam_gmapping slam_gmapping.launch.py` | **not included yet** |
| Colour grab | `grab_demo color_grab.launch.py` | **not included yet** |

Topics and frames are the same as the robot: `/cmd_vel`, `/odom`, `/odom_combined`,
`/imu/data_raw`, `/scan1`, `/scan2`, `/scan`, `/camera/...`, `/camera_arm/...`,
`/joint_states`, `/rm_group_controller/follow_joint_trajectory`;
`map -> odom_combined -> base_footprint -> base_link -> Link1..Link6 -> gripper`.

## 5. What is different from the real robot

- **Hardware drivers** (STM32 serial, lslidar, astra_camera, rm_driver, rm_control)
  are replaced by Gazebo plugins with the same topics.
- **Chassis motion**: two invisible drive wheels with the `diff_drive` plugin (wheel size approximate); odometry comes from the true Gazebo pose, so it never drifts.
- **Chassis collision** is a box (0.74 x 0.60 m, 0.04-0.17 m high) on two frictionless caster balls, instead of the detailed mesh.
- **Wrist camera frame** is `camera_arm_link` (attached to `gripper` with the robot's
  hand-eye calibration). On the robot the hand-eye TF names it `camera_link`, which
  would clash with the chassis camera here.
- **IK solver**: KDL instead of trac_ik (see `config/kinematics.yaml` to switch).
- **No gripper fingers**: `gripper` and `grasp_point` are frames only.
- Small fixes to the robot's own files (parameter names that were ignored, missing
  dependencies) are commented at the top of each changed file.

## 6. Troubleshooting

| Problem | Fix |
|---|---|
| `Package 'xxx' not found` | open a new terminal, or `source ~/wheeltec_sim_ws/install/setup.bash` |
| Gazebo window black / very slow | add `gui:=false`, keep `enable_arm: false`; use RViz instead |
| Arm does not respond to MoveIt | `enable_arm` must be true; check `ros2 control list_controllers` |
| Nav2: robot in wrong place on the map | restart Gazebo before Nav2, or use 2D Pose Estimate |
| Nav2 goal rejected / "no valid path" | goal too close to an obstacle (inflation); pick a spot in open space |
| SLAM map smeared | drive slower, turn slower; the map should be built with `z` reduced speed |
| Gazebo hangs at start | `killall -9 gzserver gzclient` then try again |
| Robot model grey / no meshes in Gazebo | rebuild, open a new terminal; check `ls ~/wheeltec_sim_ws/install/rm_description/share/rm_description/meshes` |
| Arm does not move | `ros2 control list_controllers` must show `rm_group_controller active` |
| No `/scan` | the fusion runs inside the SLAM/Nav2 launch; check `ros2 topic hz /scan1` |
| RViz: "Message Filter dropping" / TF too old | every node must use sim time; restart everything starting with Gazebo |
| Nav2 does not start | check the terminal for `nav2_mppi_controller` errors; run `install_dependencies.sh` again |
| Laptop also on the robot's Wi-Fi | `ROS_LOCALHOST_ONLY=1` (set by the installer) keeps them apart |

Useful checks:
```bash
ros2 topic list
ros2 run tf2_tools view_frames            # TF tree as PDF
ros2 control list_controllers
```

## 7. Changing the world

Edit the obstacle list in `src/wheeltec_gazebo/tools/generate_world_and_map.py`, then:
```bash
cd ~/wheeltec_sim_ws/src/wheeltec_gazebo
python3 tools/generate_world_and_map.py
cp maps/wheeltec_room.pgm ../wheeltec_nav2/map/WHEELTEC.pgm   # use it as the Nav2 map
```
The script writes the Gazebo world and a matching map together.

## 8. Packages in this workspace

| Package | Origin |
|---|---|
| `wheeltec_gazebo` | new: Gazebo model, world, sensors, arm control, sim launch |
| `turn_on_wheeltec_robot` | sim version (EKF + IMU filter, same configs) |
| `double_lidar_fusion` | robot source, dependencies fixed |
| `wheeltec_slam_toolbox`, `wheeltec_cartographer` | robot configs, sim time |
| `wheeltec_nav2` | robot params, sim time, map of the sim room |
| `wheeltec_robot_keyboard`, `wheeltec_rviz2` | robot copies |
| `rm_description` | robot copy incl. meshes |
| `s300_pro_moveit2_config` | robot copy, sim launch files, KDL |
| `rm_bringup` | sim version (move_group only) |
| `arm_demo` | robot copy, sim time in launch files |
