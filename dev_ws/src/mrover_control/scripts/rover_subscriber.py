#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Sep 23 13:23:14 2017
History:
11/28/2020: modified for OSCAR 
2024: modified for ROS2

@author: jesudara
"""
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy

from mrover_control.msg import Control

class RoverSubscriber(Node):
    def __init__(self):
        super().__init__('rover_subscriber')
        qos_profile = QoSProfile(
			reliability = QoSReliabilityPolicy.BEST_EFFORT,
			durability = QoSDurabilityPolicy.TRANSIENT_LOCAL,
			history = QoSHistoryPolicy.KEEP_LAST,
			depth = 1
		)
        self.subscription = self.create_subscription(
            Control,
            '/rover',
            self.listener_callback,
            qos_profile # Queue size
        )

    def listener_callback(self, msg):
        self.get_logger().info('Callback executed')
        self.get_logger().info(f'Received message: '
                                f'Timestamp: {msg.timestamp}, '
                                f'Throttle: {msg.throttle}, '
                                f'Steer: {msg.steer}, '
                                f'Steer Angle: {msg.steer_angle}')


def main(args=None):
    rclpy.init(args=args)

    rover_subscriber = RoverSubscriber()

    rclpy.spin(rover_subscriber)

    rover_subscriber.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
