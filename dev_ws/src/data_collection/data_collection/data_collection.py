#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Sep 23 13:23:14 2017
History:
11/28/2020: modified for OSCAR 
2024: modified for ROS2

@author: jaerock
"""
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy
import cv2
import os
import numpy as np
import datetime
import time
import sys
from geometry_msgs.msg import Twist
from sensor_msgs.msg import Image
from nav_msgs.msg import Odometry
import math

import image_converter as ic
import const
from config import Config
import config 
from sensor_msgs.msg import Joy
from mrover_control.msg import Control

config = Config.data_collection
# if config['vehicle_name'] == 'mrover':
    
# else:
#     exit(config['vehicle_name'] + ' not supported vehicle.')

class DataCollection(Node):
    def __init__(self):
        super().__init__('data_collection')
        qos_profile = QoSProfile(
			reliability = QoSReliabilityPolicy.BEST_EFFORT,
			durability = QoSDurabilityPolicy.TRANSIENT_LOCAL,
			history = QoSHistoryPolicy.KEEP_LAST,
			depth = 1
		)
        self.vel = 0
        self.vel_x = self.vel_y = self.vel_z = 0
        self.ang_vel_x = self.ang_vel_y = self.ang_vel_z = 0
        self.pos_x = self.pos_y = self.pos_z = 0
        self.steering = self.throttle = self.brake = 0.0

        self.img_cvt = ic.ImageConverter()

        # Fetching parameter
        self.declare_parameter('path_to_e2e_data', './e2e-dataset')
        path = self.get_parameter('path_to_e2e_data').value + '/' + sys.argv[1] + '/' + str(datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")) + '/'
        
        if os.path.exists(path):
            self.get_logger().info('The path exists. continuing...')
        else:
            # self.get_logger().info(f'A new folder created: {path}')
            # self.get_logger().info(f'A new folder created: {path}')

            os.makedirs(path)

        self.text = open(str(path) + str(datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")) + const.DATA_EXT, "w+")
        self.text.write(const.DATA_HEADER)

        self.path = path

        # Subscriptions
        
        self.create_subscription(Odometry, config['base_pose_topic'], self.pos_vel_cb, 10)
        self.create_subscription(Control, config['vehicle_control_topic'], self.vehicle_contol_cb, qos_profile)
        self.create_subscription(Image, config['camera_image_topic'], self.recorder_cb, 10)

    def calc_velocity(self, x, y, z):
        return math.sqrt(x**2 + y**2 + z**2)

    def steering_throttle_cb(self, msg):
        self.throttle = msg.throttle
        self.steering = msg.steer
        self.brake = msg.steer_angle*-1

    def pos_vel_cb(self, value):
        self.pos_x = value.pose.pose.position.x 
        self.pos_y = value.pose.pose.position.y
        self.pos_z = value.pose.pose.position.z

        self.vel_x = value.twist.twist.linear.x 
        self.vel_y = value.twist.twist.linear.y
        self.vel_z = value.twist.twist.linear.z
        self.vel = self.calc_velocity(self.vel_x, self.vel_y, self.vel_z)

        self.ang_vel_x = value.twist.twist.angular.x 
        self.ang_vel_y = value.twist.twist.angular.y
        self.ang_vel_z = value.twist.twist.angular.z

    def vehicle_contol_cb(self, msg):
        self.throttle = msg.throttle
        self.steering = msg.steer
        self.brake = msg.steer_angle*-1

    def recorder_cb(self, data):
        img = self.img_cvt.imgmsg_to_opencv(data)
        rgb_image = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        unix_time = time.time()
        time_stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S-%f")
        file_full_path = str(self.path) + str(time_stamp) + const.IMAGE_EXT

        cv2.imwrite(file_full_path, rgb_image)
        sys.stdout.write(file_full_path + '\r')

        line = "{}{},{:.4f},{:.4f},{:.4f},{},{:.4f},{:.4f},{:.4f},{:.4f},{:.4f},{:.4f},{:.4f},{:.4f},{:.4f},{:.4f}\r\n".format(
                                                time_stamp, const.IMAGE_EXT, 
                                                self.steering, 
                                                self.throttle,
                                                self.brake,
                                                unix_time,
                                                self.vel,
                                                self.vel_x,
                                                self.vel_y,
                                                self.vel_z,
                                                self.ang_vel_x,
                                                self.ang_vel_y,
                                                self.ang_vel_z,
                                                self.pos_x,
                                                self.pos_y,
                                                self.pos_z)

        self.text.write(line)

def main():
    rclpy.init()
    dc = DataCollection()

    try:
        rclpy.spin(dc)
    except KeyboardInterrupt:
        pass
    finally:
        dc.text.close()
        rclpy.shutdown()
        print("\nBye...")    

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: ')
        exit('ros2 run data_collection data_collection.py your_data_id')

    main()
