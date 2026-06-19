from setuptools import find_packages, setup
import os
from glob import glob
from setuptools import setup

package_name = 'run_neural'


launch_dir = 'launch'

launch_files = glob(os.path.join(launch_dir, '**', '*.py'), recursive=True) + glob(os.path.join(launch_dir, '**', '*.launch.[pxy][yma]*'), recursive=True)
# Create a data_files list that includes the subfolder structure for xacro files
data_files = []
for launch_file in launch_files:
    relative_path = os.path.relpath(launch_file, start=launch_dir)
    subfolder = os.path.dirname(relative_path)
    share_path = os.path.join('share', package_name, 'launch', subfolder)
    data_files.append((share_path, [launch_file]))

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        *data_files,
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
            'run_neural = run_neural.run_neural:main',
            'run_neural_shift = run_neural.run_neural_rn:main'

        ],
    },
)
