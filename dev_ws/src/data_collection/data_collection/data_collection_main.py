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
import csv  # 

config = Config.data_collection
if config['vehicle_name'] == 'mrover':
    from mrover_control.msg import Control
else:
    exit(config['vehicle_name'] + ' not supported vehicle.')

class DataCollection(Node):
    def __init__(self):
        super().__init__('data_collection')

        self.steering = 0
        self.throttle = 0
        self.brake = 0

        self.vel = 0
        self.vel_x = self.vel_y = self.vel_z = 0
        self.ang_vel_x = self.ang_vel_y = self.ang_vel_z = 0
        self.pos_x = self.pos_y = self.pos_z = 0

        self.img_cvt = ic.ImageConverter()

        # Fetching parameter
        self.declare_parameter('path_to_e2e_data', './e2e-dataset')
        path = self.get_parameter('path_to_e2e_data').value + '/' + sys.argv[1] + '/' + str(datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")) + '/'
        
        if os.path.exists(path):
            self.get_logger().info('The path exists. continuing...')
        else:
            self.get_logger().info(f'A new folder created: {path}')
            os.makedirs(path)

        self.csv_file = open(str(path) + str(datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")) + const.DATA_EXT, "w+")
        self.csv_writer = csv.writer(self.csv_file)
        self.csv_writer.writerow(const.DATA_HEADER)

        self.path = path

        # Subscriptions
        self.create_subscription(Control, config['vehicle_control_topic'], self.steering_throttle_cb, 10)
        self.create_subscription(Odometry, config['base_pose_topic'], self.pos_vel_cb, 10)
        self.create_subscription(Image, config['camera_image_topic'], self.recorder_cb, 10)

    def calc_velocity(self, x, y, z):
        return math.sqrt(x**2 + y**2 + z**2)

    def steering_throttle_cb(self, value):
        self.throttle = value.throttle
        self.steering = value.steering
        self.brake = value.brake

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

        self.csv_writer.write(line)

def main():
    rclpy.init()
    dc = DataCollection()

    try:
        rclpy.spin(dc)
    except KeyboardInterrupt:
        pass
    finally:
        dc.csv_file.close()
        rclpy.shutdown()
        print("\nBye...")    

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: ')
        exit('ros2 run data_collection data_collection.py your_data_id')

    main()


















import os
import sys
import time
import datetime
import math
import cv2
import numpy as np
from mrover_control.msg import Control 
from geometry_msgs.msg import Twist
from sensor_msgs.msg import Image
from std_msgs.msg import String
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from cv_bridge import CvBridge
from config import Config  # Import your config file
import csv  # Import csv module



config = Config.data_collection

class ConfigMain:
    vehicle_name = config['vehicle_name']  # or 'rover', adjust as needed
    path_to_e2e_data = config['path_to_e2e_data']  # default path to end-to-end data
    vehicle_control_topic = config['vehicle_control_topic']
    base_pose_topic = config['base_pose_topic']
    camera_image_topic = config['camera_image_topic']
    image_crop = config['image_crop_x1']  # whether to crop images
    image_crop_x1 = config['image_crop_x1']
    image_crop_y1 = config['image_crop_y1']
    image_crop_x2 = config['image_crop_x2']
    image_crop_y2 = config['image_crop_y2']
    image_width = config['image_width']
    image_height = config['image_height']
    version = config['version']  # dataset version

class DataCollection(Node):
    def __init__(self):
        super().__init__('data_collection')

        self.steering = 0
        self.steer_angle = 0
        self.throttle = 0
        self.brake = 0

        self.vel_x = self.vel_y = self.vel_z = 0
        self.vel = self.ang_z = 0
        self.pos_x = self.pos_y = self.pos_z = 0

        self.bridge = CvBridge()

        # self.vehicle_name = ConfigMain.vehicle_name
        # if self.vehicle_name == 'fusion':
        #     from fusion.msg import Control
        # elif self.vehicle_name == 'mrover':
        #     from mrover_control.msg import Control
        # else:
        #     exit(config['vehicle_name'] + ' not supported vehicle.')

        
        self.base_pose_topic = ConfigMain.base_pose_topic
        self.vehicle_control_topic = ConfigMain.vehicle_control_topic
        self.camera_image_topic = ConfigMain.camera_image_topic
        self.image_crop = ConfigMain.image_crop
        self.image_crop_x1 = ConfigMain.image_crop_x1
        self.image_crop_x2 = ConfigMain.image_crop_x2
        self.image_crop_y1 = ConfigMain.image_crop_y1
        self.image_crop_y2 = ConfigMain.image_crop_y2
        self.version = ConfigMain.version

        data_id = sys.argv[1] if len(sys.argv) > 1 else 'default_data_id'
        path_to_e2e_data = self.declare_parameter('path_to_e2e_data', ConfigMain.path_to_e2e_data).value
        path = os.path.join(path_to_e2e_data, data_id, datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S'))

        if not os.path.exists(path):
            os.makedirs(path)
            self.get_logger().info(f'New folder created: {path}')

        self.csv_file = open(os.path.join(path, f'{datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S")}.csv'), 'w+', newline='')
        self.csv_writer = csv.writer(self.csv_file)
        
        # Write the header for the CSV file
        if self.version >= 0.92:
            self.csv_writer.writerow(['image', 'steering', 'throttle', 'brake', 'unix_time', 'velocity', 'vel_x', 'vel_y', 'vel_z', 'pos_x', 'pos_y', 'pos_z'])
        else:
            self.csv_writer.writerow(['image', 'steering', 'steer_angle', 'throttle', 'unix_time', 'ang_z', 'velocity', 'vel_x', 'vel_y', 'vel_z', 'pos_x', 'pos_y', 'pos_z'])

        self.path = path

        self.create_subscription(Control, self.vehicle_control_topic, self.steering_throttle_cb, 20)
        self.create_subscription(Odometry, self.base_pose_topic, self.pos_vel_cb, 10)
        self.create_subscription(Image, self.camera_image_topic, self.recorder_cb, 10)

    def calc_velocity(self, x, y, z):
        return math.sqrt(x ** 2 + y ** 2 + z ** 2)

    

    def pos_vel_cb(self, msg):
        self.pos_x = msg.pose.pose.position.x
        self.pos_y = msg.pose.pose.position.y
        self.pos_z = msg.pose.pose.position.z

        self.vel_x = msg.twist.twist.linear.x
        self.vel_y = msg.twist.twist.linear.y
        self.vel_z = msg.twist.twist.linear.z
        self.ang_z = msg.twist.twist.angular.z
        self.vel = self.calc_velocity(self.vel_x, self.vel_y, self.vel_z)
    def steering_throttle_cb(self, msg):
        self.throttle = msg.throttle
        self.steering = msg.steer
        self.steer_angle = msg.steer_angle

    def recorder_cb(self, msg):
        try:
            img = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'Error converting image: {e}')
            return

        cropped = None
        if self.image_crop:
            cropped = img[self.image_crop_y1:self.image_crop_y2, self.image_crop_x1:self.image_crop_x2]

        time_stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H-%M-%S-%f")
        file_full_path = os.path.join(self.path, f'{time_stamp}.jpg')

        if self.image_crop:
            cv2.imwrite(file_full_path, cropped)
        else:
            cv2.imwrite(file_full_path, img)

        self.get_logger().info(f'Saved image: {file_full_path}')

        unix_time = time.time()

        # Write the data to CSV
        if self.version >= 0.92:
            self.csv_writer.writerow([f'{time_stamp}.jpg', self.steering, self.throttle, self.brake, unix_time, self.vel, self.vel_x, self.vel_y, self.vel_z, self.pos_x, self.pos_y, self.pos_z])
        else:
            self.csv_writer.writerow([f'{time_stamp}.jpg', self.steering, self.steer_angle, self.throttle, unix_time, self.ang_z, self.vel, self.vel_x, self.vel_y, self.vel_z, self.pos_x, self.pos_y, self.pos_z])

def main(args=None):
    rclpy.init(args=args)
    if len(sys.argv) < 2:
        print('Usage: ')
        exit('$ ros2 run package_name executable_name your_data_id')

    dc = DataCollection()

    try:
        rclpy.spin(dc)
    except KeyboardInterrupt:
        pass
    finally:
        dc.csv_file.close()  # Close the CSV file
        dc.destroy_node()
        rclpy.shutdown()
        print("\nBye...")

if __name__ == '__main__':
    main()




