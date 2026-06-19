
from launch import LaunchDescription
import os
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        SetEnvironmentVariable(
            name='PYTHONPATH', 
            value=os.path.join(os.environ['CONDA_PREFIX'], 'lib/python3.8/site-packages')
        ),
        Node(
            package='run_neural',
            executable='run_neural_shift',
            output='screen',
            parameters=[{'weight_file_name': 'path/to/weight_file'}]
        )
    ])