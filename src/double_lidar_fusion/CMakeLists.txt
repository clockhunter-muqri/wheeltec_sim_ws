cmake_minimum_required(VERSION 3.8)
project(double_lidar_fusion)
set(CMAKE_CXX_STANDARD 14)
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(message_filters REQUIRED)
find_package(sensor_msgs REQUIRED)
# (PCL removed: it was found but never used by lidar_fusion.cpp)

add_executable(lidar_fusion src/lidar_fusion.cpp)
ament_target_dependencies(lidar_fusion rclcpp message_filters sensor_msgs)
target_include_directories(lidar_fusion PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)

install(TARGETS lidar_fusion DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})
ament_package()
