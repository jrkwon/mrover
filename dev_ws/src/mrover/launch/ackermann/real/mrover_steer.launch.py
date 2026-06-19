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
    robot_description_content = Command(
        [
            PathJoinSubstitution([FindExecutable(name="xacro")]),
            " ",
            PathJoinSubstitution(
                [FindPackageShare(package_name), "description/ackermann", "robot.urdf.xacro"]
            ),
        ]
    )
    # robot_description = {"robot_description": robot_description_content}
    
    # node_robot_state_publisher = Node(
    #     package="robot_state_publisher",
    #     executable="robot_state_publisher",
    #     output="screen",
    #     parameters=[robot_description],
        
    # )
    joint_state_publisher = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher",
        output="screen",        
    )
    config_file = os.path.join(
        get_package_share_directory(package_name),
        'config',
        'ydlidar_params.yaml'
    )
    mav_config_file = os.path.join(
        get_package_share_directory(package_name),
        'config/mavlink',
        'mavlinkBridge.yaml'
    )

    # Define the lidar node with the desired name
    start_lidar_node = Node(
        package='ydlidar_ros2_driver',
        executable='ydlidar_ros2_driver_node',
        name='ydlidar_node',
        # output='screen',
        parameters=[config_file],
    )
    
    # Run the camera Node
    camera_node_setup = Node(
        package='v4l2_camera',
        executable='v4l2_camera_node',
        # output='screen', 
        parameters=[{'video_device': "/dev/video0",
                     'camera_frame_id': 'camera_link_optical'}])
   
   
    
    rviz_show = Node(package='rviz2',executable='rviz2',name='rviz2',arguments=['-d', 'dev_ws/src/mrover/config/rviz/movement_mrover.rviz'],output='screen')

    # delayed_rviz_show= RegisterEventHandler(
    #     event_handler=OnProcessExit(
    #         target_action=start_lidar_node,
    #         on_exit=[rviz_show],
    #     )
    # )

    # delayed_joint_node = RegisterEventHandler(
    #     event_handler=OnProcessExit(
    #         target_action=joint_state_publisher,
    #         on_exit=[node_robot_state_publisher],
    #     )
    # )

    

    
    ## Start joystick 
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
            # remappings=[('/cmd_vel_out','/diff_cont/cmd_vel_unstamped')]
        )
    
    ## Robot control/controller
    robot_localization_config = os.path.join(
		get_package_share_directory(package_name), 
		"config",
		"ekf.yaml")

    ## Robot control/controller
    robot_localization_config = os.path.join(
		get_package_share_directory(package_name), 
		"config",
		"ekf.yaml")
        
    
    # Start MAVLink Bridge
    start_mavlink_bridge = Node(
		package="mrover",
		executable="mavlink_bridge",
		name="mavlink_bridge"
	)
    # Start mavproxy Bridge
    start_mavproxy_bridge = Node(
		package="mrover",
		executable="mavproxy_bridge",
		name="mavproxy_bridge",
        parameters=[mav_config_file]
	)
    # Start odometry
    start_odometry_cmd = Node(
		package="mrover",
		executable="odometry",
		name="odometry",
        # parameters=[mav_config_file],
        # remappings=[('/wheel/odometry', '/odom')]
        )
    
    # Start Velocity controller
    start_vel_ctrl_cmd = Node(
		package="mrover",
		executable="vel_ctrl",
		name="vel_ctrl"
	)
    # Start Position controller

    start_pos_ctrl_cmd = Node(
		package="mrover",
		executable="pos_ctrl",
		name="pos_ctrl"
	)
    # Start Keyboard Control 

    start_keyboard_ctrl_cmd = Node(
		package="mrover",
		executable="keyboard_ctrl",
		name="keyboard_ctrl"
	)
    # Start joypad Control 

    start_joypad_ctrl_cmd = Node(
		package="mrover",
		executable="vehicle_ctrl",
		name="vehicle_ctrl",
        # parameters=[mav_config_file]
	)
    # Start message translation 

    start_msg_trans_cmd = Node(
		package="mrover",
		executable="msg_trans",
		name="msg_trans"
	)
    
    ## Start px4_offboard
    
    # Start px4_offboard visualizer  

    start_px4_offboard2_cmd = Node(
		package="mrover",
        namespace='mrover',
		executable="visualizer",
		name="visualizer"
	)

    # delayed_odom = RegisterEventHandler(
    #     event_handler=OnProcessExit(
    #         target_action=rsp,
    #         on_exit=[start_odometry_cmd],
    #     )
    # )
    # Start px4_offboard visualizer  

    start_px4_offboard_control = Node(
		package="mrover",
        namespace='mrover',
		executable="offboard_control",
		name='control',
        parameters= [{'radius': 10.0},{'altitude': 5.0},{'omega': 0.5}]
	)
    
    # Start robot localization using an Extended Kalman filter

    start_robot_localization_local_cmd = Node(
		package="robot_localization",
		executable="ekf_node",
		name="ekf_filter_node",
		output="screen",
		parameters=[robot_localization_config],
		remappings=[('odometry/filtered', 'odometry/local')])
    # Start the navsat transform node which converts GPS data into the world coordinate frame

    start_navsat_transform_cmd = Node(
		package='robot_localization',
		executable='navsat_transform_node',
		name='navsat_transform',
		output='screen',
		parameters=[robot_localization_config],
		remappings=[('imu', 'imu/data'),
					('odometry/filtered', 'odometry/global')])
    # Start robot localization using an Extended Kalman filter...map->odom transform

    start_robot_localization_global_cmd = Node(
		package='robot_localization',
		executable='ekf_node',
		name='ekf_filter_node_map',
		output='screen',
		parameters=[robot_localization_config],
		remappings=[('odometry/filtered', 'odometry/global')])
		# remappings=[('odometry/filtered', 'odom')])
    
            # Create the launch description and populate
    
    

    ld = LaunchDescription([
        rsp,   
        # joystick,  

    ])
    
    # Declare the launch options
    # Add any actions
    # ld.add_action(node_robot_state_publisher)
    # ld.add_action(joint_state_publisher)
    

    

    # ld.add_action(start_mavproxy_bridge)
    # ld.add_action(start_joypad_ctrl_cmd)
    # ld.add_action(start_vel_ctrl_cmd)
    
    # ld.add_action(start_odometry_cmd)
    # ld.add_action(camera_node_setup)
    # ld.add_action(start_lidar_node)
    

    # ld.add_action(start_mavlink_bridge)
    # ld.add_action(start_pos_ctrl_cmd)

    
    

    
    # ld.add_action(start_keyboard_ctrl_cmd)
    # ld.add_action(start_msg_trans_cmd)
    # ld.add_action(start_robot_localization_local_cmd)
    # ld.add_action(start_navsat_transform_cmd)
    
    # ld.add_action(delayed_rviz_show)
    # ld.add_action(start_robot_localization_global_cmd)
    return ld


