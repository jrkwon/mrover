cmake_minimum_required(VERSION 3.5)
project(mrover_control)

# Default to C99
if(NOT CMAKE_C_STANDARD)
  set(CMAKE_C_STANDARD 99)
endif()

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Specify message files
set(msg_files
  "msg/MyMessage.msg"
  "msg/Control.msg"
  "msg/BoardControl.msg"
)

# Find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rosidl_default_generators REQUIRED)

# Generate messages
rosidl_generate_interfaces(${PROJECT_NAME}
  ${msg_files}
)

# Install launch files if any
install(DIRECTORY launch config description
  DESTINATION share/${PROJECT_NAME}/
)

# Install Python scripts
install(
  PROGRAMS
  scripts/rover_subscriber.py
  scripts/rover_publisher.py
  scripts/rover_publisher_map.py
  scripts/throttle_steering_hardware.py
  scripts/encoder_mapping.py
  DESTINATION lib/${PROJECT_NAME}
)

# Export dependencies and package
ament_export_dependencies(rosidl_default_runtime)

ament_package()
