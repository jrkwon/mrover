from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='ackdrive_px4_mrover',  # Replace with your actual package name
            executable='ackdrive_hardware_node',  # Replace with your compiled executable name
            name='ackdrive_mrover_node',
            parameters=[
                {
                    'encoder_topic': 'encoder_values',
                    'pid_topic': 'pid_values',
                    'timeout_ms': 1000,
                    'pid_p': 1.0,
                    'pid_d': 0.1,
                    'pid_i': 0.01,
                    'pid_o': 0.0,
                }
            ],
            output='screen',
        )
    ])
