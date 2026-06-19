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
from std_msgs.msg import Float32MultiArray
from mrover_control.msg import Control  # Assuming the Control.msg exists and is in the package control_msgs
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy

class EncoderMapping(Node):
    def __init__(self):
        super().__init__('encoder_mapping')

        # Subscriber to /rover topic
        # qos_profile = QoSProfile(
		# 	reliability = QoSReliabilityPolicy.BEST_EFFORT,
		# 	durability = QoSDurabilityPolicy.VOLATILE,
		# 	history = QoSHistoryPolicy.KEEP_LAST,
		# 	depth = 30
		# )
        self.rover_subscriber = self.create_subscription(
            Control,
            '/rover',
            self.rover_callback,
            30
        )

        # Publisher to encoder_values topic
        self.encoder_publisher = self.create_publisher(
            Float32MultiArray,
            'encoder_values',
            30
        )

        self.get_logger().info("Rover to Encoder Mapper Node initialized")

    def rover_callback(self, msg):
        try:
            # Extract data from Control message
            throttle = msg.throttle
            steer = msg.steer

            # Prepare Float32MultiArray for encoder_values
            encoder_values_msg = Float32MultiArray()
            encoder_values_msg.data = [steer, throttle]

            # Publish encoder_values
            self.encoder_publisher.publish(encoder_values_msg)

            self.get_logger().info(f"Mapped values - Steer: {steer}, Throttle: {throttle}")
        except Exception as e:
            self.get_logger().error(f"Error processing rover message: {str(e)}")


def main(args=None):
    rclpy.init(args=args)

    encoder_mapping = EncoderMapping()

    try:
        rclpy.spin(encoder_mapping)
    except KeyboardInterrupt:
        encoder_mapping.get_logger().info("node terminated by user")
    finally:
        encoder_mapping.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
