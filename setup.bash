#!/bin/bash
unset GTK_PATH
####
## Assumption: you're at the 'oscar' directory.
# source ~/.bashrc
# conda activate mRos2
export OSCAR_PATH=$(pwd)
source dev_ws/install/setup.bash
# source carlike_ws/install/setup.bash
# source ../../cam_ws/install/setup.bash
# source controller_ws/install/setup.bash 
# conda activate mRos2

# sudo ufw allow proto udp from 141.215.211.243
# sudo ufw allow proto tcp from 141.215.211.243

##
# add neural_net folder to PYTHONPATH
export PYTHONPATH=$PYTHONPATH:$(pwd)/neural_net

# chmod 644 fastdds2.xml
# export FASTRTPS_DEFAULT_PROFILES_FILE=fastdds2.xml
# export ROS_INTERFACE=eth0
# export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
# export ROS_LOCALHOST_ONLY=0
# export ROS_DOMAIN_ID=10