
#!/home/jesudara/anaconda3/envs/mRos3/bin/python3.8

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Sep 23 13:23:14 2017
History:
11/28/2020: modified for OSCAR 

@author: jaerock
"""

import threading 
import cv2
import time
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
from sensor_msgs.msg import Image
from nav_msgs.msg import Odometry
import math
import numpy as np
import sys
import os

import const
from image_converter import ImageConverter
from config import Config
from image_process import ImageProcess
from drive_run import DriveRun

if Config.data_collection['vehicle_name'] == 'mrover':
    from mrover_control.msg import Control
else:
    exit(Config.data_collection['vehicle_name'] + ' not supported vehicle.')

dc_config = Config.data_collection
nn_config = Config.neural_net
rn_config = Config.run_neural
velocity = 0

class NeuralControl(Node):
    def __init__(self, weight_file_name, weight_file_name2=None):
        super().__init__('run_neural')
        try:
            # teleop_twist_joy scaling parameters
            prefix = dc_config['teleop_twist_node_prefix']
            self.scale_linear = self.get_parameter_or(prefix + 'scale_linear', 0.4).value
            self.scale_angular = self.get_parameter_or(prefix + 'scale_angular', 0.6).value

            self.image_processed = False
            self.ic = ImageConverter()
            self.image_process = ImageProcess()
            self.rate = self.create_rate(30)

            self.drive = DriveRun(weight_file_name)
            if weight_file_name2 is not None:
                self.drive2 = DriveRun(weight_file_name2)  # For multiple network models
            else:
                self.drive2 = None

            # Subscriptions
            self.camera_subscriber = self.create_subscription(
                Image, dc_config['camera_image_topic'], self._controller_cb, 10
            )
            self.odom_subscriber = self.create_subscription(
                Odometry, dc_config['base_pose_topic'], self.pos_vel_cb, 10
            )

            # Publishers
            self.joy_pub = self.create_publisher(Control, dc_config['vehicle_control_topic'], 10)
            self.joy_data = Control()
            # self.joy_data.gearshift = Control.FORWARD
            self.braking = False

            # Output messages
            self.get_logger().info('Start running. Vroom. Vroom. Vroooooom...')
            print('steering \tthrottle: \tbrake \tvelocity')

        except Exception as e:
            self.get_logger().error(f"Exception during initialization: {e}")

    def _controller_cb(self, image): 
        img = self.ic.imgmsg_to_opencv(image)
        cropped = img[nn_config['image_crop_y1']:nn_config['image_crop_y2'],
                      nn_config['image_crop_x1']:nn_config['image_crop_x2']]
                      
        img = cv2.resize(cropped, (nn_config['input_image_width'], nn_config['input_image_height']))
                                  
        self.image = self.image_process.process(img)

        if nn_config['lstm']:
            self.image = np.array(self.image).reshape(
                1, nn_config['input_image_height'], nn_config['input_image_width'], nn_config['input_image_depth']
            )
        self.image_processed = True

    def _timer_cb(self):
        self.braking = False

    def apply_brake(self):
        self.braking = True
        timer = threading.Timer(rn_config['brake_apply_sec'], self._timer_cb) 
        timer.start()

    def pos_vel_cb(self, value):
        global velocity

        vel_x = value.twist.twist.linear.x 
        vel_y = value.twist.twist.linear.y
        vel_z = value.twist.twist.linear.z
        
        velocity = math.sqrt(vel_x**2 + vel_y**2 + vel_z**2)

    def main_loop(self):
        use_predicted_throttle = nn_config['num_outputs'] == 2
        self.image_processed = False

        while rclpy.ok():
            if not self.image_processed:
                continue
            
            if nn_config['num_inputs'] == 2:
                prediction = self.drive.run((self.image, velocity))
                if self.drive2:
                    prediction2 = self.drive2.run((self.image, velocity))
                
                self.joy_data.steering = prediction[0][0] * self.scale_angular
                self.joy_data.throttle = prediction[0][1] * self.scale_linear if use_predicted_throttle else rn_config['throttle_default'] * self.scale_linear

            else:  # num_inputs is 1
                prediction = self.drive.run((self.image,))
                if self.drive2:
                    prediction2 = self.drive2.run((self.image,))
                
                self.joy_data.steering = prediction[0][0] * self.scale_angular
                if nn_config['num_outputs'] == 2:
                    self.joy_data.throttle = prediction[0][1] * self.scale_linear
            
            is_sharp_turn = abs(self.joy_data.steering) > rn_config['sharp_turn_min']
            
            if not self.braking:
                if velocity < rn_config['velocity_0']:
                    self.joy_data.throttle = rn_config['throttle_default'] * self.scale_linear 
                    self.joy_data.brake = 0
                elif is_sharp_turn or velocity > rn_config['max_vel']:
                    self.joy_data.throttle = rn_config['throttle_sharp_turn'] * self.scale_linear
                    self.joy_data.brake = rn_config['brake_val'] * self.scale_linear
                    self.apply_brake()
                else:
                    self.joy_data.brake = 0 if use_predicted_throttle else rn_config['throttle_default'] * self.scale_linear

            self.joy_pub.publish(self.joy_data)

            # Output steering, throttle, brake, and velocity
            cur_output = f"{self.joy_data.steering:.3f} \t\t{self.joy_data.throttle:.3f} \t\t{self.joy_data.brake:.3f} \t{velocity:.3f}\r"
            sys.stdout.write(cur_output)
            sys.stdout.flush()
            
            self.image_processed = False
            self.rate.sleep()

def main(args=None):
    rclpy.init(args=args)
    
    if len(sys.argv) == 2:
        node = NeuralControl(sys.argv[1])
    elif len(sys.argv) == 3:
        node = NeuralControl(sys.argv[1], sys.argv[2])
    else:
        print('Usage:\n$ ros2 run package_name run_neural weight_file_name [weight_file_name2]')
        return

    try:
        node.main_loop()
    except KeyboardInterrupt:
        node.get_logger().info('Shutdown requested. Exiting...')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
