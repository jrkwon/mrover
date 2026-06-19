#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Nov 2 13:23:14 2024
History:

@author: jesudara
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64
from control_msgs.msg import JointControllerState
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy


# Custom message for throttle and steering
from mrover_control.msg import Control  # 
# Define ActuatorHandle and StateInterface classes to simulate hardware handles and interfaces
class ActuatorHandle:
    def __init__(self, name):
        self.name = name
        self.position = 0.0
    
    def set_position(self, position):
        self.position = position
    
    def get_position(self):
        return self.position

class StateInterface:
    def __init__(self, name):
        self.name = name
        self.state = 0.0

    def set_state(self, state):
        self.state = state

    def get_state(self):
        return self.state


class ThrottleSteeringHardware(Node):
    def __init__(self):
        super().__init__('throttle_steering_hardware')
        qos_profile = QoSProfile(
			reliability = QoSReliabilityPolicy.BEST_EFFORT,
			durability = QoSDurabilityPolicy.VOLATILE,
			history = QoSHistoryPolicy.KEEP_LAST,
			depth = 10
		)
        # Setup state and actuator handles
        self.throttle_position = 0.0
        self.steering_position = 0.0
        self.qos = QoSProfile(depth=5)
        self.qos2 = QoSProfile(
			reliability = QoSReliabilityPolicy.BEST_EFFORT,
			durability = QoSDurabilityPolicy.VOLATILE,
			history = QoSHistoryPolicy.KEEP_LAST,
			depth = 50
		)

        # Subscription to the /rover topic
        self.subscription = self.create_subscription(
            Control,
            '/rover',
            self.rover_callback,
            10
        )

        # Publishers for JointState
        self.joint_state_publisher = self.create_publisher(JointState, '/joint_states', 20)

    def rover_callback(self, msg):
        # Update throttle and steering positions based on message data
        self.throttle_position = msg.throttle
        self.steering_position = msg.steer

        # Publish updated joint states
        joint_state_msg = JointState()
        current_time = self.get_clock().now().to_msg()
        joint_state_msg.header.stamp.sec = current_time.sec
        joint_state_msg.header.stamp.nanosec = current_time.nanosec
        joint_state_msg.header.frame_id = 'base_link'  # Set frame_id to match your setup
        # joint_state_msg.header.frame_id = ''
        joint_state_msg.name = ['virtual_rear_wheel_joint','rear-right-wheel','rear-left-wheel','front-right-wheel','front-left-wheel','virtual_front_wheel_joint','front-right-steer-wheel', 'front-left-steer-wheel']
        joint_state_msg.position = [self.throttle_position,self.throttle_position,self.throttle_position,self.throttle_position,self.throttle_position, self.steering_position, self.steering_position, self.steering_position]
        self.joint_state_publisher.publish(joint_state_msg)
        # self.get_logger().info(f'Published Manual Control: roll={self.throttle_position}, pitch={self.steering_position}')

    def get_hardware_interface(self):
        # Expose position interfaces for throttle and steering
        return [
            ActuatorHandle('virtual_rear_wheel_joint', StateInterface.POSITION, lambda: self.throttle_position),
            ActuatorHandle('virtual_front_wheel_joint', StateInterface.POSITION, lambda: self.steering_position),
        ]


def main(args=None):
    rclpy.init(args=args)
    hardware_node = ThrottleSteeringHardware()
    rclpy.spin(hardware_node)
    hardware_node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
