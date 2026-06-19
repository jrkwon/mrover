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
    rsp = IncludeLaunchDescription(
                PythonLaunchDescriptionSource([os.path.join(
                    get_package_share_directory(package_name),'launch/ackermann','rsp_steer.launch.py'
                )]), launch_arguments={'use_sim_time': 'true','use_gx_sim': 'false', 'use_ros2_control': 'true'}.items()
    )
    joystick = IncludeLaunchDescription(
                PythonLaunchDescriptionSource([os.path.join(
                    get_package_share_directory(package_name),'launch','joystick.launch.py'
                )]), launch_arguments={'use_sim_time': 'true'}.items())

    # Start mavproxy Bridge
    mav_config_file = os.path.join(
        get_package_share_directory(package_name),
        'config/mavlink',
        'mavlinkBridge.yaml'
    )

    start_mavproxy_bridge = Node(
        package="mrover",
        executable="mavproxy_bridge",
        name="mavproxy_bridge",
        parameters=[mav_config_file]
    )

    # Start Vehicle Control with joypad

    start_vehicle_ctrl_cmd = Node(
		package="mrover",
		executable="vehicle_ctrl",
		name="vehicle_ctrl",
    parameters=[mav_config_file])

    # Start Velocity controller
    vel_config_file = os.path.join(
        get_package_share_directory(package_name),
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
        get_package_share_directory(package_name),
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

    # Run the camera Node
    # camera_node_setup = Node(
    #     package='v4l2_camera',
    #     executable='v4l2_camera_node',
    #     # output='screen', 
    #     parameters=[{'video_device': "/dev/video2",
    #                  'camera_frame_id': 'camera_link_optical'}])
    # Define the lidar node with the desired name

    lidar_config_file = os.path.join(
        get_package_share_directory(package_name),
        'config',
        'ydlidar_params.yaml'
    )


    start_lidar_node = Node(
        package='ydlidar_ros2_driver',
        executable='ydlidar_ros2_driver_node',
        name='ydlidar_node',
        # output='screen',
        parameters=[lidar_config_file],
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
    
    camera_param_config = os.path.join(
        get_package_share_directory('depthimage_to_laserscan'), 'cfg', 'param.yaml')
    
    start_camera_scan_node = Node(
        package='depthimage_to_laserscan',
        executable='depthimage_to_laserscan_node',
        name='depthimage_to_laserscan',
        remappings=[('depth', '/camera/realsense2_camera/depth/image_rect_raw'),
                    ('depth_camera_info_optical', '/camera/realsense2_camera/depth/camera_info')],
        parameters=[camera_param_config])
    
    delayed_camera_node = TimerAction(period=10.0, actions=[start_camera_scan_node])

    
  


    ld = LaunchDescription([
        rsp,   
        joystick,  

    ])
    # Declare the launch options
    # Add any actions
    # Adding Vehicle startup 
    ld.add_action(start_mavproxy_bridge)
    # ld.add_action(start_mrover_control_node)
    ld.add_action(start_vehicle_ctrl_cmd)
    ld.add_action(start_vel_ctrl_cmd)
    # ld.add_action(start_odometry_cmd)
    # ld.add_action(realsense_node)
    # ld.add_action(delayed_camera_node)

    # Adding Sensor setup
    # ld.add_action(camera_node_setup)
    # ld.add_action(start_lidar_node)

    




    return ld