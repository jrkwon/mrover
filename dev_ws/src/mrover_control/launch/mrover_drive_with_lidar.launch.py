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
            "driveWithlidar.rviz",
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
            ("/bicycle_steering_controller/reference_unstamped", "/cmd_vel"),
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

    # Run the camera Node
    camera_node_setup = Node(
        package='v4l2_camera',
        executable='v4l2_camera_node',
        # output='screen', 
        parameters=[{'video_device': "/dev/video2",
                     'camera_frame_id': 'camera_link_optical'}])
    # camera_node_setup = Node(
    #     package='usb_cam',
    #     executable='usb_cam_node_exe',
    #     name='usb_cam_node',
    #     parameters=[
    #         '/home/jesudara/Desktop/bimi/BMROVER/B-MROVER-pvt/dev_ws/src/mrover_control/config/camera_param.yaml'
    #     ],
    #     # output='screen'
    # )
    # Define the lidar node with the desired name

    lidar_config_file = os.path.join(
        get_package_share_directory("mrover"),
        'config',
        'ydlidar_params.yaml'
    )


    start_lidar_node = Node(
        package='ydlidar_ros2_driver',
        executable='ydlidar_ros2_driver_node',
        name='ydlidar_node',
        output='screen',
        parameters=[lidar_config_file],
    )
    
    # Define the depth node with the desired name
    
    joystick = IncludeLaunchDescription(
                PythonLaunchDescriptionSource([os.path.join(
                    get_package_share_directory(package_name),'launch','joystick.launch.py'
                )]), launch_arguments={'use_sim_time': 'true'}.items()
    )
    twist_mux_params = os.path.join(get_package_share_directory(package_name),'config/teleop','twist_mux.yaml')
    twist_mux = Node(
            package="twist_mux",
            executable="twist_mux",
            parameters=[twist_mux_params, {'use_sim_time': True}],
            remappings=[('/cmd_vel_out','/cmd_vel_mrover')]
    )

    
  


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
    ld.add_action(start_lidar_node)
    ld.add_action(camera_node_setup)
    ld.add_action(twist_mux)



    




    return ld