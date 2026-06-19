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
from std_msgs.msg import Float32MultiArray


class RoverPublisherMap(Node):

    def __init__(self):
        super().__init__('rover_publisher_map')
        # qos_profile = QoSProfile(
        #     reliability=QoSReliabilityPolicy.BEST_EFFORT,
        #     durability=QoSDurabilityPolicy.VOLATILE,
        #     history=QoSHistoryPolicy.KEEP_LAST,
        #     depth=30
        # )
        
        self.motor_subscriber = self.create_subscription(
            Float32MultiArray,
            'motor_values',
            self.motor_callback,
            30
        )
        self.publisher_another = self.create_publisher(Control, '/rover', 30)
        self.timer = self.create_timer(1.0, self.publish_messages)

        # Initialize state variables
        self.pos_prev = 0.0  # Previous throttle position
        self.last_time = self.get_clock().now()

    def motor_callback(self, msg):
        # Extract data from motor message
        now = self.get_clock().now()
        delta_time = (now - self.last_time).nanoseconds / 1e9  # Time difference in seconds
        self.last_time = now

        if len(msg.data) < 2:
            self.get_logger().warn('Received motor_values message with insufficient data!')
            return

        steer = msg.data[0]
        throttle_vel = msg.data[1]

        # Apply constraints to the steer value
        steer_limit = max(-0.4, min(0.4, steer))  # Limit steer to ±0.4

        # Map steer to steer_angle in degrees (-22.5 to 22.5)
        steer_angle = steer_limit * 22.5 / 0.4

        # Calculate throttle based on velocity
        throttle = self.pos_prev + throttle_vel * delta_time
        self.pos_prev = throttle

        # Create and populate the Control message
        msg_another = Control()
        # msg_another.timestamp.sec = now.seconds_nanoseconds()[0]
        msg_another.timestamp = now.seconds_nanoseconds()[1]
        msg_another.steer = steer_limit
        msg_another.steer_angle = steer_angle
        msg_another.throttle = throttle

        self.publisher_another.publish(msg_another)

        self.get_logger().info(
            f'Published Control: throttle={msg_another.throttle:.2f}, steer={msg_another.steer:.2f}, steer_angle={msg_another.steer_angle:.2f}'
        )

    def publish_messages(self):
        # Placeholder for periodic actions (if needed)
        pass


def main(args=None):
    rclpy.init(args=args)
    rover_publisher_map = RoverPublisherMap()
    try:
        rclpy.spin(rover_publisher_map)
    except KeyboardInterrupt:
        rover_publisher_map.get_logger().info('Shutting down node.')
    finally:
        rover_publisher_map.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
