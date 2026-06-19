import os

from ament_index_python.packages import get_package_share_directory


from launch import LaunchDescription

from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch.actions import RegisterEventHandler
from launch.event_handlers import OnProcessStart, OnProcessExit

from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    package_name='mrover' 
    ## Start robot description/joint state publisher
    # Get URDF via xacro
    robot_description_content = Command(
        [
            PathJoinSubstitution([FindExecutable(name="xacro")]),
            " ",
            PathJoinSubstitution(
                [FindPackageShare("mrover_control"), "description/ackermann", "robot.urdf.xacro"]
            ),
        ]
    )
    robot_description = {"robot_description": robot_description_content}

    robot_controllers = PathJoinSubstitution(
        [
            FindPackageShare("mrover_control"),
            "config",
            "carlikebot_controllers.yaml",
        ]
    )
    rviz_config_file = PathJoinSubstitution(
        [
            FindPackageShare("mrover"),
            "config/rviz",
            "driveWithRealsense.rviz",
        ]
    )
    robot_state_pub_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="both",
        parameters=[robot_description],
    )
    control_node_remapped = Node(
        package="controller_manager",
        executable="ros2_control_node",
        parameters=[robot_controllers],
        output="both",
        remappings=[
            ("~/robot_description", "/robot_description"),
            ("/bicycle_steering_controller/tf_odometry", "/tf"),
            # ("/bicycle_steering_controller/reference_unstamped", "/cmd_vel"),
        ],
    )
    
    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
    )

    robot_bicycle_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["bicycle_steering_controller", "--controller-manager", "/controller_manager"],
    )
    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="log",
        arguments=["-d", rviz_config_file]
    )

    # Delay rviz start after `joint_state_broadcaster`
    delay_rviz_after_joint_state_broadcaster_spawner = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[rviz_node],
        )
    )

    # Delay start of robot_controller after `joint_state_broadcaster`
    delay_robot_controller_spawner_after_joint_state_broadcaster_spawner = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[robot_bicycle_controller_spawner],
        )
    )

    # Start mavproxy Bridge
    mav_config_file = os.path.join(
        get_package_share_directory("mrover"),
        'config/mavlink',
        'mavlinkBridge.yaml'
    )

    start_mavproxy_bridge = Node(
		package="mrover",
		executable="mavproxy_bridge",
		name="mavproxy_bridge",
    parameters=[mav_config_file]
    )
    start_rover_bridge = Node(
		package="mrover_control",
		executable="encoder_mapping.py",
		name="rover_bridge",
    )
    start_rover_remap= Node(
		package="mrover_control",
		executable="rover_publisher_map.py",
		name="rover_publish_remap",
    )
 

    # Start Vehicle Control with joypad

    start_vehicle_ctrl_cmd = Node(
		package="mrover",
		executable="vehicle_ctrl",
		name="vehicle_ctrl",
        parameters=[mav_config_file]
    )

    # Start Velocity controller
    vel_config_file = os.path.join(
        get_package_share_directory('mrover'),
        'config',
        'velocity_control.yaml'
    )
    start_vel_ctrl_cmd = Node(
		package="mrover",
		executable="vel_ctrl",
		name="vel_ctrl",
    parameters=[vel_config_file])

    # Start odometry
    odom_config_file = os.path.join(
        get_package_share_directory("mrover"),
        'config',
        'odom_param.yaml'
    )
    start_odometry_cmd = Node(
		package="mrover",
		executable="odometry",
    name="odometry",
    parameters=[odom_config_file],
      # remappings=[('/wheel/odometry', '/odom')]
    )
    start_mrover_control_node = Node(
        package='mrover_control',
        executable='throttle_steering_hardware.py',
        name='mrover_control',
        output='screen',
    )

    
    # Define the depth node with the desired name
    
    realsense_node = Node(
        package='realsense2_camera',
        executable='realsense2_camera_node',
        name='realsense2_camera',
        # output='screen',
        parameters=[{'pointcloud.enable': True},
        # {'pointcloud.frame_id': 'camera_link_optical'},
        # {'color.frame_id': 'camera_link_optical'}
        ]
    )
    joystick = IncludeLaunchDescription(
                PythonLaunchDescriptionSource([os.path.join(
                    get_package_share_directory(package_name),'launch','joystick.launch.py'
                )]), launch_arguments={'use_sim_time': 'true'}.items()
    )
    
    camera_param_config = os.path.join(
        get_package_share_directory('depthimage_to_laserscan'), 'cfg', 'param.yaml')
    
    start_camera_scan_node = Node(
        package='depthimage_to_laserscan',
        executable='depthimage_to_laserscan_node',
        name='depthimage_to_laserscan',
        remappings=[('depth', '/camera/realsense2_camera/depth/image_rect_raw'),
                    ('depth_camera_info_optical', '/camera/realsense2_camera/depth/camera_info')],
        parameters=[camera_param_config])
    
    delayed_camera_node = TimerAction(period=5.0, actions=[start_camera_scan_node])

    
  


    ld = LaunchDescription([   
        joystick,
    ])
    # Declare the launch options
    # Add any actions
    # Adding Vehicle startup 
    ld.add_action(start_mavproxy_bridge)
    ld.add_action(start_rover_bridge)
    # ld.add_action(start_rover_remap)
    
    ld.add_action(control_node_remapped)
    ld.add_action(robot_state_pub_node)
    ld.add_action(joint_state_broadcaster_spawner)
    ld.add_action(delay_rviz_after_joint_state_broadcaster_spawner)
    ld.add_action(delay_robot_controller_spawner_after_joint_state_broadcaster_spawner)
    
    
    # ld.add_action(start_mrover_control_node)
    ld.add_action(start_vehicle_ctrl_cmd)
    ld.add_action(start_vel_ctrl_cmd)
    # Adding add-on Sensor setup
    ld.add_action(realsense_node)
    ld.add_action(delayed_camera_node)



    




    return ld