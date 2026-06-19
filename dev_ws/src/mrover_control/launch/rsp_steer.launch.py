import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration, Command
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy


import xacro


def generate_launch_description():

    # Check if we're told to use sim time
    use_sim_time = LaunchConfiguration('use_sim_time')
    use_ros2_control = LaunchConfiguration('use_ros2_control')
    use_gx_sim = LaunchConfiguration('use_gx_sim')

    # Process the URDF file
    pkg_path = os.path.join(get_package_share_directory('mrover_control'))
    xacro_file = os.path.join(pkg_path,'description/ackermann','robot.urdf.xacro')
    # robot_description_config = xacro.process_file(xacro_file)
    robot_description_config = Command(['xacro ', xacro_file, ' use_gx_sim:=', use_gx_sim,' use_ros2_control:=', use_ros2_control, ' sim_mode:=', use_sim_time])
    
    # QoS Profile that is compatible with PX4 (Important!!)
    qos_profile = QoSProfile(
        reliability = QoSReliabilityPolicy.BEST_EFFORT,
        durability = QoSDurabilityPolicy.VOLATILE,
        history = QoSHistoryPolicy.KEEP_LAST,
        depth = 10
    )
    self_qos = QoSProfile(depth=10)
    # Create a robot_state_publisher node
    # params = {'robot_description': robot_description_config, 'use_sim_time': use_sim_time}
    params = {
        'robot_description': robot_description_config, 
        'use_sim_time': use_sim_time,
        # 'qos_overrides./robot_description': qos_profile, # QoS for robot_description topic
    }
    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[params],
        # arguments=['--qos', str(qos_profile)],
    )
    start_mrover_control_node = Node(
        package='mrover_control',
        executable='throttle_steering_hardware.py',
        name='mrover_control',
        output='screen',
    )
    # joint_state_publisher = Node(
    #     package="joint_state_publisher",
    #     executable="joint_state_publisher",
    #     output="screen",     
    #     # arguments=['--qos', str(qos_profile)],   
    # )
    # Launch!
    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use sim time if true'),
        DeclareLaunchArgument(
            'use_ros2_control',
            default_value='true',
            description='Use ros2_control if true'),
        DeclareLaunchArgument(
            'use_gx_sim',
            default_value='false',
            description='for gazebo env if true'),

        node_robot_state_publisher,
        # start_mrover_control_node,
        # joint_state_publisher
    ])
