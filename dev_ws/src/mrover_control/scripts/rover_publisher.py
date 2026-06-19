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
from mrover_control.msg import MyMessage, Control
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy


class RoverPublisher(Node):

    def __init__(self):
        super().__init__('rover_publisher')
        qos_profile = QoSProfile(
			reliability = QoSReliabilityPolicy.RELIABLE,
			durability = QoSDurabilityPolicy.VOLATILE,
			history = QoSHistoryPolicy.KEEP_LAST,
			depth = 10
		)
        self.publisher_my = self.create_publisher(MyMessage, '/another_rover', 10)
        self.publisher_another = self.create_publisher(Control, '/rover', 10)
        self.timer = self.create_timer(1.0, self.publish_messages)

    def publish_messages(self):
        now = self.get_clock().now()
        
        msg_my = MyMessage(x=2.00, y=2.00, label='Test MyMessage')
        
        msg_another = Control()
        # msg_another.timestamp.sec = now.seconds_nanoseconds()[0]
        msg_another.timestamp = now.seconds_nanoseconds()[1]
        msg_another.throttle=1.20054
        msg_another.steer=2.850
        msg_another.steer_angle=21.601
        # msg_another.timestamp = self.timer
        
        self.publisher_my.publish(msg_my)
        self.publisher_another.publish(msg_another)
        
        self.get_logger().info(f'Published MyMessage: x={msg_my.x}, y={msg_my.y}, label={msg_my.label}')
        self.get_logger().info(f'Published Control: id={msg_another.throttle}, description={msg_another.steer}, coordinates={msg_another.steer_angle}')

def main(args=None):
    rclpy.init(args=args)
    rover_publisher = RoverPublisher()
    rclpy.spin(rover_publisher)
    rover_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
