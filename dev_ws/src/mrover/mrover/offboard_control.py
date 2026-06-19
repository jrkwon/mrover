#!/usr/bin/env python
############################################################################
#
#   Copyright (C) 2022 PX4 Development Team. All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions
# are met:
#
# 1. Redistributions of source code must retain the above copyright
#    notice, this list of conditions and the following disclaimer.
# 2. Redistributions in binary form must reproduce the above copyright
#    notice, this list of conditions and the following disclaimer in
#    the documentation and/or other materials provided with the
#    distribution.
# 3. Neither the name PX4 nor the names of its contributors may be
#    used to endorse or promote products derived from this software
#    without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
# FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
# COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
# INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
# BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS
# OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED
# AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
# LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
# ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.
#
############################################################################

__author__ = "Jaeyoung Lim"
__contact__ = "jalim@ethz.ch"

import rclpy
import numpy as np
from rclpy.node import Node
from rclpy.clock import Clock
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy

from px4_msgs.msg import OffboardControlMode
from px4_msgs.msg import TrajectorySetpoint
from px4_msgs.msg import VehicleStatus


class OffboardControl(Node):

    def __init__(self):
        super().__init__('minimal_publisher')
        qos_profile = QoSProfile(
            reliability=QoSReliabilityPolicy.RMW_QOS_POLICY_RELIABILITY_BEST_EFFORT,
            durability=QoSDurabilityPolicy.RMW_QOS_POLICY_DURABILITY_TRANSIENT_LOCAL,
            history=QoSHistoryPolicy.RMW_QOS_POLICY_HISTORY_KEEP_LAST,
            depth=1
        )

        self.status_sub = self.create_subscription(
            VehicleStatus,
            '/fmu/out/vehicle_status',
            self.vehicle_status_callback,
            qos_profile)
        self.publisher_offboard_mode = self.create_publisher(OffboardControlMode, '/fmu/in/offboard_control_mode', qos_profile)
        self.publisher_trajectory = self.create_publisher(TrajectorySetpoint, '/fmu/in/trajectory_setpoint', qos_profile)
        timer_period = 0.02  # seconds
        self.timer = self.create_timer(timer_period, self.cmdloop_callback)
        self.dt = timer_period
        self.declare_parameter('radius', 10.0)
        self.declare_parameter('omega', 5.0)
        self.declare_parameter('altitude', 5.0)
        self.nav_state = VehicleStatus.NAVIGATION_STATE_MAX
        self.arming_state = VehicleStatus.ARMING_STATE_ARMED
        # Note: no parameter callbacks are used to prevent sudden inflight changes of radii and omega 
        # which would result in large discontinuities in setpoints
        self.theta = 0.0
        self.radius = self.get_parameter('radius').value
        self.omega = self.get_parameter('omega').value
        self.altitude = self.get_parameter('altitude').value
 
    def vehicle_status_callback(self, msg):
        # TODO: handle NED->ENU transformation
        print("NAV_STATUS: ", msg.nav_state)
        print("  - offboard status: ", VehicleStatus.NAVIGATION_STATE_OFFBOARD)
        self.nav_state = msg.nav_state
        self.arming_state = msg.arming_state

    def cmdloop_callback(self):
        # Publish offboard control modes
        offboard_msg = OffboardControlMode()
        offboard_msg.timestamp = int(Clock().now().nanoseconds / 1000)
        offboard_msg.position=True
        offboard_msg.velocity=False
        offboard_msg.acceleration=False
        self.publisher_offboard_mode.publish(offboard_msg)
        if (self.nav_state == VehicleStatus.NAVIGATION_STATE_OFFBOARD and self.arming_state == VehicleStatus.ARMING_STATE_ARMED):

            trajectory_msg = TrajectorySetpoint()
            trajectory_msg.position[0] = self.radius * np.cos(self.theta)
            trajectory_msg.position[1] = self.radius * np.sin(self.theta)
            trajectory_msg.position[2] = -self.altitude
            self.publisher_trajectory.publish(trajectory_msg)

            self.theta = self.theta + self.omega * self.dt


def main(args=None):
    rclpy.init(args=args)

    offboard_control = OffboardControl()

    rclpy.spin(offboard_control)

    offboard_control.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()


#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from px4_msgs.msg import ManualControlSetpoint, VehicleCommand, OffboardControlMode
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy
from sensor_msgs.msg import Joy

class VehicleControl(Node):
    def __init__(self):
        super().__init__('vehicle_control')

        # QoS profile for communication with PX4
        qos_profile = QoSProfile(
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=1
        )

        # Publisher for the ManualControlSetpoint message
        self.manual_control_publisher = self.create_publisher(
            ManualControlSetpoint,
            '/fmu/in/manual_control_setpoint',
            qos_profile
        )

        # Publisher for vehicle command (used to arm/disarm the vehicle)
        self.vehicle_command_publisher = self.create_publisher(
            VehicleCommand,
            '/fmu/in/vehicle_command',
            qos_profile
        )
        
        # Publisher for OffboardControlMode message
        self.publisher_offboard_mode = self.create_publisher(
            OffboardControlMode, 
            '/fmu/in/offboard_control_mode', 
            qos_profile
        )

        # Subscriber for joystick inputs
        self.joy_subscriber = self.create_subscription(
            Joy,
            '/joy',
            self.joy_callback,
            qos_profile
        )

        # Timer to send commands at 10Hz
        self.timer = self.create_timer(0.1, self.send_manual_control)
        self.timer2 = self.create_timer(0.1, self.cmdloop_callback)

        # Initialize control values
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
        self.throttle = 0.0

        # Track joystick button states
        self.armed = False
        self.offboard_mode = False

    def send_manual_control(self):
        """Send the manual control commands (roll, pitch, yaw, throttle)"""
        msg_mc = ManualControlSetpoint()
        msg_mc.timestamp = self.get_clock().now().nanoseconds // 1000  # PX4 requires timestamp in microseconds

        # Set manual control values
        msg_mc.roll = self.roll      
        msg_mc.pitch = self.pitch     
        msg_mc.throttle = self.throttle  
        msg_mc.yaw = self.yaw       

        # Publish the message
        self.manual_control_publisher.publish(msg_mc)

    def set_controls(self, roll, pitch, yaw, throttle):
        """Set control values (roll, pitch, yaw, throttle) from joystick"""
        self.roll = max(min(roll, 1.0), -1.0)
        self.pitch = max(min(pitch, 1.0), -1.0)
        self.yaw = max(min(yaw, 1.0), -1.0)
        self.throttle = max(min(throttle, 1.0), 0.0)

    def joy_callback(self, msg):
        """Handle joystick input to control roll, pitch, yaw, throttle, and arming/disarming"""
        # Map joystick axes to roll, pitch, yaw, and throttle
        self.set_controls(
            roll=msg.axes[0],      # Left stick X axis -> roll
            pitch=msg.axes[1],     # Left stick Y axis -> pitch
            yaw=msg.axes[3],       # Right stick X axis -> yaw
            throttle=(msg.axes[2] + 1) / 2  # Throttle (0 to 1 range) on left trigger
        )

        # Check if back button is pressed to disarm
        if msg.buttons[2] == 1:  # Assuming button[2] is the back button
            if self.armed:
                self.disarm_vehicle()
                self.armed = False
                self.get_logger().info("Vehicle disarmed via joystick")

        # Check if start button is pressed to arm
        if msg.buttons[3] == 1:  # Assuming button[3] is the start button
            if not self.armed:
                self.arm_vehicle()
                self.armed = True
                self.get_logger().info("Vehicle armed via joystick")

        # Check if A button is pressed to switch to offboard mode
        if msg.buttons[0] == 1:  # Assuming button[0] is the A button
            if not self.offboard_mode:
                self.set_offboard_mode()
                self.offboard_mode = True
                self.get_logger().info("Switched to offboard mode")

        # Check if B button is pressed to switch to manual mode
        if msg.buttons[1] == 1:  # Assuming button[1] is the B button
            if self.offboard_mode:
                self.set_manual_mode()
                self.offboard_mode = False
                self.get_logger().info("Switched to manual mode")

    def arm_vehicle(self):
        """Arm the vehicle"""
        command_msg = VehicleCommand()
        command_msg.timestamp = self.get_clock().now().nanoseconds // 1000
        command_msg.param1 = 0.0  # Arm
        command_msg.command = 400  # MAV_CMD_COMPONENT_ARM_DISARM
        command_msg.target_system = 1
        command_msg.target_component = 1
        command_msg.source_system = 0
        command_msg.source_component = 0
        command_msg.from_external = False

        self.vehicle_command_publisher.publish(command_msg)
        self.get_logger().info("Sent arm command")

    def disarm_vehicle(self):
        """Disarm the vehicle"""
        command_msg = VehicleCommand()
        command_msg.timestamp = self.get_clock().now().nanoseconds // 1000
        command_msg.param1 = 0.0  # Disarm
        command_msg.command = 400  # MAV_CMD_COMPONENT_ARM_DISARM
        command_msg.target_system = 1
        command_msg.target_component = 1
        command_msg.source_system = 0
        command_msg.source_component = 0
        command_msg.from_external = False

        self.vehicle_command_publisher.publish(command_msg)
        self.get_logger().info("Sent disarm command")

    def cmdloop_callback(self):
        """Send vehicle mode commands at 10Hz"""
        # Publish offboard control modes
        offboard_msg = OffboardControlMode()
        offboard_msg.timestamp = self.get_clock().now().nanoseconds // 1000
        offboard_msg.position = False
        offboard_msg.velocity = False
        offboard_msg.attitude = True
        offboard_msg.acceleration = False
        self.publisher_offboard_mode.publish(offboard_msg)

    def set_offboard_mode(self):
        """Set the vehicle to offboard mode"""
        command_msg = VehicleCommand()
        command_msg.timestamp = self.get_clock().now().nanoseconds // 1000
        command_msg.param1 = 1.0  # Enable offboard mode
        command_msg.param2 = 6.0  # Enable offboard mode
        command_msg.command = 216  # MAV_CMD_SET_MODE
        command_msg.target_system = 1
        command_msg.target_component = 1
        command_msg.source_system = 0
        command_msg.source_component = 0
        command_msg.from_external = False

        self.vehicle_command_publisher.publish(command_msg)
        self.get_logger().info("Set vehicle to offboard mode")

    def set_manual_mode(self):
        """Set the vehicle to manual mode"""
        command_msg = VehicleCommand()
        command_msg.timestamp = self.get_clock().now().nanoseconds // 1000
        command_msg.param1 = 1.0  # Disable offboard mode
        command_msg.param2 = 1.0  # Manual mode
        command_msg.command = 216  # MAV_CMD_SET_MODE
        command_msg.target_system = 1
        command_msg.target_component = 1
        command_msg.source_system = 0
        command_msg.source_component = 0
        command_msg.from_external = False

        self.vehicle_command_publisher.publish(command_msg)
        self.get_logger().info("Set vehicle to manual mode")

def main(args=None):
    rclpy.init(args=args)

    vehicle_control = VehicleControl()

    rclpy.spin(vehicle_control)

    vehicle_control.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
































#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from px4_msgs.msg import ManualControlSetpoint, VehicleCommand,OffboardControlMode
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy
from sensor_msgs.msg import Joy
from std_msgs.msg import Empty


class VehicleControl(Node):
    def __init__(self):
        super().__init__('vehicle_control')

        # QoS profile for communication with PX4
        qos_profile = QoSProfile(
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=1
        )

        # Publisher for the ManualControlSetpoint message (for roll, pitch, yaw, throttle)
        self.manual_control_publisher = self.create_publisher(
            ManualControlSetpoint,
            '/fmu/in/manual_control_setpoint',
            10
        )

        # Publisher for vehicle command (used to arm/disarm the vehicle)
        self.vehicle_command_publisher = self.create_publisher(
            VehicleCommand,
            '/fmu/in/vehicle_command',
            qos_profile
        )
        self.publisher_offboard_mode = self.create_publisher(
            OffboardControlMode, 
            '/fmu/in/offboard_control_mode', 
            qos_profile
        )

        # Subscriber for joystick inputs (sensor_msgs/Joy)
        self.joy_subscriber = self.create_subscription(
            Joy,
            '/joy',
            self.joy_callback,
            qos_profile
        )

        # Timer to send commands at a regular interval
        # self.timer = self.create_timer(0.2, self.send_manual_control)  # Publish at 10Hz
        self.timer2 = self.create_timer(0.2, self.cmdloop_callback)
        # Timers (will start/stop based on armed state and selected mode)
        self.manual_mode_timer = None  # Timer for manual control publishing
        self.offboard_mode_timer = None  # Timer for offboard mode publishing
        self.arming_timer = None  # Timer for arming/disarming commands
        self.disarming_timer = None  # Timer for arming/disarming commands

        # Initialize control values
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
        self.throttle = 0.0

        # Track joystick button states (for arming and disarming)
        self.armed = False
        self.offboard_mode = False
        self.mode = "MANUEL"

    def start_manual_mode_timer(self):
        """Start the manual control timer if armed and in manual mode."""
        self.manual_mode_timer = self.create_timer(0.2 , self.set_manual_mode)

    def stop_manual_mode_timer(self):
        if self.manual_mode_timer is not None:
            self.manual_mode_timer.cancel()
            self.manual_mode_timer = None

    def start_offboard_mode_timer(self):
        """Start the offboard mode timer if armed and in offboard mode."""
        self.offboard_mode_timer = self.create_timer(0.2 , self.set_offboard_mode)

    def stop_offboard_mode_timer(self):
        if self.offboard_mode_timer is not None:
            self.offboard_mode_timer.cancel()
            self.offboard_mode_timer = None
            if self.manual_mode_timer is not None:
                self.manual_mode_timer.cancel()
                self.manual_mode_timer = None
        

    def start_arming_timer(self):
        self.arming_timer = self.arm_vehicle(True)

    def stop_arming_timer(self):
        if self.arming_timer is not None:
            self.arming_timer.cancel()
            self.arming_timer = None
            if self.disarming_timer is not None:
                self.disarming_timer.cancel()
                self.disarming_timer = None

    def start_disarming_timer(self):
        self.disarming_timer = self.create_timer(0.2, self.disarm_vehicle)

    def stop_arming_timer(self):
        if self.disarming_timer is not None:
            self.disarming_timer.cancel()
            self.disarming_timer = None
            if self.arming_timer is not None:
                self.arming_timer.cancel()
                self.arming_timer = None




    def send_manual_control(self):
        """Send the manual control commands (roll, pitch, yaw, throttle)"""
        msg_mc = ManualControlSetpoint()
        msg_mc.timestamp = self.get_clock().now().nanoseconds // 1000  # PX4 requires timestamp in microseconds

        # Set manual control values
        msg_mc.roll = self.roll      # Roll
        msg_mc.pitch = self.pitch     # Pitch
        msg_mc.throttle = self.throttle  # Throttle
        msg_mc.yaw = self.yaw       # Yaw
        msg_mc.valid =True

        # Publish the message
        self.manual_control_publisher.publish(msg_mc)
        # self.get_logger().info(f'Published Manual Control: roll={self.roll}, pitch={self.pitch}, yaw={self.yaw}, throttle={self.throttle}')

    def set_controls(self, roll, pitch, yaw, throttle):
        """Set control values (roll, pitch, yaw, throttle) from joystick or other input"""
        self.roll = max(min(roll, 1.0), -1.0)
        self.pitch = max(min(pitch, 1.0), -1.0)
        self.yaw = max(min(yaw, 1.0), -1.0)
        self.throttle = max(min(throttle, 1.0), 0.0)

    def joy_callback(self, msg):
        """Handle joystick input to control roll, pitch, yaw, throttle and arming/disarming"""
        # Map joystick axes to roll, pitch, yaw, and throttle
        self.set_controls(
            roll=msg.axes[0],      # Left stick X axis -> roll
            pitch=msg.axes[1],     # Left stick Y axis -> pitch
            yaw=msg.axes[3],       # Right stick X axis -> yaw
            throttle=(msg.axes[2] + 1) / 2  # Throttle (0 to 1 range) on left trigger
        )
        self.send_manual_control()


        # Check if back button is pressed to disarm
        if msg.buttons[6] == 1:  # Assuming button[6] is back button
            if self.armed:
                self.armed = False
                self.get_logger().info("Joystick: Disarm command triggered")
                self.send_arming_command(False)  # Send disarm command

        # Check if start button is pressed to arm
        if msg.buttons[7] == 1:  # Assuming button[7] is start button
            if not self.armed:
                self.armed = True
                self.get_logger().info("Joystick: Arm command triggered")
                self.send_arming_command(True)  # Send arm command
        # Check if A button is pressed to switch to offboard mode
        if msg.buttons[0] == 1:  # Assuming button[0] is the A button
            if self.mode=="OFFBOARD":
                self.mode=="OFFBOAD"
                self.offboard_mode = True
                self.send_vehicle_mode(True)
                self.get_logger().info("Switched to offboard mode")

        # Check if B button is pressed to switch to manual mode
        if msg.buttons[1] == 1:  # Assuming button[1] is the B button
            if self.mode=="MANUEL":
                self.mode=="MANUEL"
                self.offboard_mode = False
                self.send_vehicle_mode(False)
                self.get_logger().info("Switched to manual mode")
        # if msg.buttons[2] == 1:  # Assuming button[1] is the B button
        #     if self.offboard_mode:
        #         self.stop_offboard_mode_timer()
        #         self.stop_manual_mode_timer()
        #         self.get_logger().info("no Switched to manual mode")

                

    def send_arming_command(self, arm):
        """Send arming or disarming commands based on the 'arm' boolean value"""
        command_msg = VehicleCommand()
        command_msg.timestamp = self.get_clock().now().nanoseconds // 1000
        command_msg.command = 400  # MAV_CMD_COMPONENT_ARM_DISARM
        command_msg.target_system = 1
        command_msg.target_component = 1
        command_msg.source_system = 0
        command_msg.source_component = 0
        command_msg.from_external = False

        if arm:
            command_msg.param1 = 1.0  # Arm
        else:
            command_msg.param1 = 0.0  # Disarm

        self.vehicle_command_publisher.publish(command_msg)
    def send_vehicle_mode(self, mode):
        """Send arming or disarming commands based on the 'arm' boolean value"""
        command_msg = VehicleCommand()
        command_msg.timestamp = self.get_clock().now().nanoseconds // 1000
        command_msg.command = 216  #  # MAV_CMD_SET_MODE
        command_msg.param1 = 1.0  #
        command_msg.target_system = 1
        command_msg.target_component = 1
        command_msg.source_system = 0
        command_msg.source_component = 0
        command_msg.from_external = False

        if mode:
            command_msg.param2 = 6.0 # Arm
        else:
            command_msg.param2 = 1.0  # Disarm


        # if self.mode =="MANUEL":
        #     command_msg.param2 = 1.0  # Enable offboard mode
        # elif self.mode == "OFFBOARD":
        #     command_msg.param2 = 6.0  # Disarm
        # else:
        #     command_msg.param2 = 1.0  # Disarm

        self.vehicle_command_publisher.publish(command_msg)

 
    def cmdloop_callback(self):
        # Publish offboard control modes
        offboard_msg = OffboardControlMode()
        # offboard_msg.timestamp = int(Clock().now().nanoseconds / 1000)
        offboard_msg.position=False
        offboard_msg.velocity=False
        offboard_msg.attitude=True
        offboard_msg.acceleration=False
        self.publisher_offboard_mode.publish(offboard_msg)


    def set_offboard_mode(self):
        """Set the vehicle to offboard mode"""
        command_msg = VehicleCommand()
        command_msg.timestamp = self.get_clock().now().nanoseconds // 1000
        command_msg.param1 = 1.0  # Enable offboard mode
        command_msg.param2 = 6.0  # Enable offboard mode
        command_msg.command = 216  # MAV_CMD_SET_MODE
        command_msg.target_system = 1
        command_msg.target_component = 1
        command_msg.source_system = 0
        command_msg.source_component = 0
        command_msg.from_external = False

        self.vehicle_command_publisher.publish(command_msg)
        self.get_logger().info("Set vehicle to offboard mode")


    def set_manual_mode(self):
        """Set the vehicle to manual mode"""
        command_msg = VehicleCommand()
        command_msg.timestamp = self.get_clock().now().nanoseconds // 1000
        command_msg.param1 = 1.0  # Disable offboard mode
        command_msg.param2 = 1.0  # Disable offboard mode
        command_msg.command = 216  # MAV_CMD_SET_MODE
        command_msg.target_system = 1
        command_msg.target_component = 1
        command_msg.source_system = 0
        command_msg.source_component = 0
        command_msg.from_external = False

        self.vehicle_command_publisher.publish(command_msg)
        self.get_logger().info("Set vehicle to manual mode")

def main(args=None):
    rclpy.init(args=args)

    vehicle_control = VehicleControl()

    rclpy.spin(vehicle_control)

    vehicle_control.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
