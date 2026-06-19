from setuptools import find_packages, setup
import os
from glob import glob
from setuptools import setup

package_name = 'mrover'
# Define directories for xacro and config files
xacro_dir = 'description'
config_dir = 'config'
launch_dir = 'launch'
worlds_dir = 'worlds'


# Collect all xacro files and organize them into subfolders
xacro_files = glob(os.path.join(xacro_dir, '**', '*.xacro'), recursive=True)

# Collect all config files and organize them into subfolders
config_files = glob(os.path.join(config_dir, '**', '*.*'), recursive=True)
launch_files = glob(os.path.join(launch_dir, '**', '*.py'), recursive=True) + glob(os.path.join(launch_dir, '**', '*.launch.[pxy][yma]*'), recursive=True)
worlds_files = glob(os.path.join(worlds_dir,'**', '*.*'), recursive=True)


# Create a data_files list that includes the subfolder structure for xacro files
data_files = []
for xacro_file in xacro_files:
    relative_path = os.path.relpath(xacro_file, start=xacro_dir)
    subfolder = os.path.dirname(relative_path)
    share_path = os.path.join('share', package_name, 'description', subfolder)
    
    data_files.append((share_path, [xacro_file]))
    
for worlds_file in worlds_files:
    relative_path = os.path.relpath(worlds_file, start=worlds_dir)
    subfolder = os.path.dirname(relative_path)
    share_path = os.path.join('share', package_name, 'worlds', subfolder)
    
    data_files.append((share_path, [worlds_file]))

# Create a data_files list that includes the subfolder structure for config files
for config_file in config_files:
    relative_path = os.path.relpath(config_file, start=config_dir)
    subfolder = os.path.dirname(relative_path)
    share_path = os.path.join('share', package_name, 'config', subfolder)
    data_files.append((share_path, [config_file]))
    
for launch_file in launch_files:
    relative_path = os.path.relpath(launch_file, start=launch_dir)
    subfolder = os.path.dirname(relative_path)
    share_path = os.path.join('share', package_name, 'launch', subfolder)
    data_files.append((share_path, [launch_file]))
    

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        *data_files,
        # (os.path.join('share', package_name, 'description/*'), glob('description/**/*.xacro', recursive=False)),
        # (os.path.join('share', package_name), glob('launch/*.launch.[pxy][yma]*')),
        # (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jesudara',
    maintainer_email='jesudaraomidokun@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'mavlink_bridge = mrover.mavlink_bridge:main',
			'mavproxy_bridge = mrover.mavproxy_bridge:main',
            'mavforward = mrover.mavlink_forward:main',
			'msg_trans = mrover.message_translation:main',
            'odometry = mrover.odometry:main',
            'vel_ctrl = mrover.velocity_controller:main',
			'keyboard_ctrl = mrover.keyboard_control:main',
            'joypad_ctrl = mrover.joystick_control:main',
            'pos_ctrl = mrover.position_controller:main',
            'vehicle_ctrl = mrover.vehicle_control:main',
            'offboard_control = mrover.offboard_control:main',
            'visualizer = mrover.visualizer:main',
        ],
    },
)
