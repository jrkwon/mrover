# import socket
# from pymavlink import mavutil
# from mrover.transforms import quaternion_from_euler



# # Setup serial connection to the flight controller
# serial_conn = mavutil.mavlink_connection('/dev/ttyACM0', baud=57600)

# # Setup UDP connection to the ground control station (QGroundControl)
# udp_target = ('localhost', 14550)
# udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# while True:
#     # Read MAVLink message from flight controller
#     msg = serial_conn.recv_msg()
#     if msg:
#         # Forward MAVLink message to GCS over UDP
#         udp_socket.sendto(msg.get_msgbuf(), udp_target)
        
#     # Optionally, you can also receive messages from GCS (QGroundControl)
#     try:
#         data, addr = udp_socket.recvfrom(1024)
#         if data:
#             # Forward GCS messages to the flight controller
#             serial_conn.write(data)
#     except socket.timeout:
#         pass  # No data received from GCS, continue
# import math
# import numpy as np
# import rclpy
# from rclpy.clock import Clock
# from rcl_interfaces.msg import ParameterDescriptor
# from rclpy.node import Node
# from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy

# # PX4 autopilot ROS messages
# from px4_msgs.msg import ManualControlSetpoint
# from px4_msgs.msg import SensorCombined
# from px4_msgs.msg import SensorGps
# from px4_msgs.msg import VehicleAttitude
# from px4_msgs.msg import VehicleCommand
# from px4_msgs.msg import WheelEncoders

# class MAVLinkBridge(Node):
#     def __init__(self):
#         super().__init__("MAVLinkBridge")

#         # Parameter for message check/refresh rate
#         param_descriptor = ParameterDescriptor(description="Sets the MAVLink message check/refresh rate.")
#         self.declare_parameter("mavlink_rate", 250.0, param_descriptor)
#         mavlink_rate = self.get_parameter("mavlink_rate").value

#         # QoS Profile compatible with PX4 (Important!!)
#         qos_profile = QoSProfile(
#             reliability=QoSReliabilityPolicy.BEST_EFFORT,
#             durability=QoSDurabilityPolicy.TRANSIENT_LOCAL,
#             history=QoSHistoryPolicy.KEEP_LAST,
#             depth=1
#         )

#         # Start ROS Publishers for PX4 topics
#         self.publisher_sensor_combined = self.create_publisher(SensorCombined, "/fmu/out/sensor_combined", qos_profile)
#         self.publisher_vehicle_attitude = self.create_publisher(VehicleAttitude, "/fmu/out/vehicle_attitude", qos_profile)
#         self.publisher_vehicle_gps = self.create_publisher(SensorGps, "/fmu/out/vehicle_gps_position", qos_profile)
#         self.publisher_wheel_encoder_br = self.create_publisher(WheelEncoders, "/fmu/out/wheel_encoders_br", qos_profile)
#         self.publisher_wheel_encoder_bl = self.create_publisher(WheelEncoders, "/fmu/out/wheel_encoders_bl", qos_profile)

#         # Start ROS Subscribers for PX4 commands
#         self.manual_control_subscriber = self.create_subscription(
#             ManualControlSetpoint,
#             "/fmu/in/manual_control_setpoint",
#             self.manual_control_callback_uros,
#             qos_profile
#         )
#         self.vehicle_command_subscriber = self.create_subscription(
#             VehicleCommand,
#             "/fmu/in/vehicle_command",
#             self.vehicle_command_callback_uros,
#             qos_profile
#         )

#         # MAVLink message timer (messages checked regularly)
#         timer_period = 1.0 / mavlink_rate  # seconds
#         # self.mavlink_timer = self.create_timer(timer_period, self.mavlink_callback)
#         self.mavlink_dt = timer_period
#         # Initial control values (range -1 to 1 for roll, pitch, yaw and 0 to 1 for throttle)
#         self.roll = 0.0
#         self.pitch = 0.0
#         self.yaw = 0.0
#         self.throttle = 0.0

#     def manual_control_callback_uros(self, msg):
#         # Handle manual control setpoint from ROS message and send to MAVLink
#         mc_msg = ManualControlSetpoint()
#         mc_msg.timestamp = self.get_clock().now().nanoseconds // 1000  # PX4 requires timestamp in microseconds

#         # Set manual control values
#         mc_msg.x = self.roll      # Roll
#         mc_msg.y = self.pitch     # Pitch
#         mc_msg.z = self.throttle  # Throttle
#         mc_msg.r = self.yaw       # Yaw

#         # Publish the message
#         self.manual_control_publisher.publish(mc_msg)
#         self.get_logger().info(f'Published Manual Control: roll={self.roll}, pitch={self.pitch}, yaw={self.yaw}, throttle={self.throttle}')
#         self.get_logger().info("Received Manual Control Setpoint")
#         # Example: Publish the manual control data to the PX4 autopilot via micro-ROS
#         # Fill in your MAVLink message sending logic here if necessary

#     def vehicle_command_callback_uros(self, msg):
#         # Handle vehicle command from ROS message and send to MAVLink
#         self.master.mav.command_long_send(
# 			msg.target_system,			# system which should execute the command
# 			msg.target_component,		# component which should execute the command, 0 for all components
# 			msg.command,				# command ID
# 			0, msg.param1, msg.param2, 0, 0, 0, 0, 0)
#         self.get_logger().info("Received Vehicle Command")
#         # Example: Translate and publish the vehicle command data to PX4 via MAVLink


#     def attitude_callback_mavlink(self, name, msg):
#         att_msg = VehicleAttitude()
#         att_msg.timestamp = msg.time_boot_ms
#         # Create quaternion from Euler angles
#         # quaternion = quaternion_from_euler(msg.roll, msg.pitch, msg.yaw)
#         # att_msg.q[0], att_msg.q[1], att_msg.q[2], att_msg.q[3] = quaternion
#         # self.publisher_vehicle_attitude.publish(att_msg)
#         quaternion = quaternion_from_euler(
# 			msg.roll, 
# 			msg.pitch,
# 			msg.yaw)
#         att_msg.q[0] = quaternion[0]
#         att_msg.q[1] = quaternion[1]
#         att_msg.q[2] = quaternion[2]
#         att_msg.q[3] = quaternion[3]
#         quaternion = quaternion_from_euler(
# 			msg.rollspeed, 
# 			msg.pitchspeed,
# 			msg.yawspeed)
#         att_msg.delta_q_reset[0] = quaternion[0]
#         att_msg.delta_q_reset[1] = quaternion[1]
#         att_msg.delta_q_reset[2] = quaternion[2]
#         att_msg.delta_q_reset[3] = quaternion[3]
# 		# att_msg.quat_reset_counter = 0
#         self.publisher_vehicle_attitude.publish(att_msg)

#     def gps_raw_callback_mavlink(self, name, msg):
#         gps_msg = SensorGps()
#         gps_msg.timestamp = msg.time_usec
#         gps_msg.fix_type = msg.fix_type
#         if(msg.fix_type == 0 or msg.fix_type == 1):
#             # No GPS or no GPS fix/position information
#             print("No GPS or no GPS fix/position information...\n")
#         else: 
#             # Some kind of GPS fix
#             # gps_msg.timestamp_s_sample
#             # gps_msg.device_id = 0
#             gps_msg.lat = msg.lat
#             gps_msg.lon = msg.lon
#             gps_msg.alt = msg.alt
#             gps_msg.alt_ellipsoid = msg.alt_ellipsoid
#             gps_msg.s_variance_m_s = msg.vel_acc / 1000
#             gps_msg.eph = msg.h_acc / 1000
#             gps_msg.epv = msg.v_acc / 1000
#             gps_msg.hdop = msg.eph / 100
#             gps_msg.vdop = msg.epv / 100
#             gps_msg.vel_m_s = msg.vel / 100  # Convert to m/
#             gps_msg.cog_rad = msg.cog * 0.0174533 / 100
#             gps_msg.satellites_used = msg.satellites_visible
#             gps_msg.heading = msg.yaw * 0.0174533  # Convert to radians
#             gps_msg.heading_accuracy = msg.hdg_acc * 0.0174533 / 10000
#         self.publisher_vehicle_gps.publish(gps_msg)

#     def highres_imu_callback_mavlink(self, name, msg):
#         imu_msg = SensorCombined()
#         imu_msg.timestamp = msg.time_usec
#         imu_msg.gyro_rad[0] = msg.xgyro
#         imu_msg.gyro_rad[1] = msg.ygyro
#         imu_msg.gyro_rad[2] = msg.zgyro
#         imu_msg.accelerometer_m_s2[0] = msg.xacc
#         imu_msg.accelerometer_m_s2[1] = msg.yacc
#         imu_msg.accelerometer_m_s2[2] = msg.zacc
#         self.publisher_sensor_combined.publish(imu_msg)

#     def wheel_distance_callback_mavlink(self, name, msg):
#         encoder_cnt = msg.count
#         encoder_msg_br = WheelEncoders()
#         encoder_msg_bl = WheelEncoders()
#         encoder_msg_br.timestamp = msg.time_usec
#         encoder_msg_bl.timestamp = msg.time_usec
#         encoder_msg_br.encoder_position = int(msg.distance[0])
#         encoder_msg_bl.encoder_position = int(msg.distance[1])
#         self.publisher_wheel_encoder_br.publish(encoder_msg_br)
#         self.publisher_wheel_encoder_bl.publish(encoder_msg_bl)

# def main(args=None):
#     rclpy.init(args=args)

#     print("Starting MAVLink Bridge...\n")

#     mavlink_bridge = MAVLinkBridge()

#     rclpy.spin(mavlink_bridge)

#     mavlink_bridge.destroy_node()
#     rclpy.shutdown()


# if __name__ == '__main__':
#     main()


import rclpy
from rclpy.node import Node

class MAVLinkNode(Node):
    def __init__(self):
        super().__init__('mavlink_node')

        # Declare parameters with defaults
        self.declare_parameter('mavlink_port', '/dev/ttyUSB0')
        self.declare_parameter('baud_rate', 57600)
        self.declare_parameter('vehicle_id', 1)

        # Fetch the parameter values
        mavlink_port = self.get_parameter('mavlink_port').get_parameter_value().string_value
        baud_rate = self.get_parameter('baud_rate').get_parameter_value().integer_value
        vehicle_id = self.get_parameter('vehicle_id').get_parameter_value().integer_value

        # Log the parameters
        self.get_logger().info(f'MAVLink Port: {mavlink_port}')
        self.get_logger().info(f'Baud Rate: {baud_rate}')
        self.get_logger().info(f'Vehicle ID: {vehicle_id}')

        # You can now use these parameters in your application logic
        # For example, initializing MAVLink communication, etc.

def main(args=None):
    rclpy.init(args=args)

    # Create the node
    mavlink_node = MAVLinkNode()

    # Keep the node alive to process parameters and other callbacks
    rclpy.spin(mavlink_node)

    # Shutdown the node when done
    mavlink_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

