import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy, QoSHistoryPolicy

# Subscribed msgs by PX4 autopilot
from px4_msgs.msg import ManualControlSetpoint
from px4_msgs.msg import OffboardControlMode
from px4_msgs.msg import VehicleCommand
from px4_msgs.msg import SensorCombined

# Import the Joy message
from sensor_msgs.msg import Joy

class AckermannController(Node):

    def __init__(self):
        super().__init__('AckermannController')

        # QoS Profile that is compatible with PX4 (Important!!)
        qos_profile = QoSProfile(
            reliability=QoSReliabilityPolicy.RMW_QOS_POLICY_RELIABILITY_BEST_EFFORT,
            durability=QoSDurabilityPolicy.RMW_QOS_POLICY_DURABILITY_TRANSIENT_LOCAL,
            history=QoSHistoryPolicy.RMW_QOS_POLICY_HISTORY_KEEP_LAST,
            depth=1
        )

        # self.subscription_sensor_combined = self.create_subscription(
        #     SensorCombined,
        #     "/fmu/out/sensor_combined",
        #     self.sensor_combined_callback,
        #     qos_profile
        # )

        self.vehicle_command_publisher = self.create_publisher(VehicleCommand, "/fmu/in/vehicle_command", 10)
        self.publisher_manual_control = self.create_publisher(ManualControlSetpoint, '/fmu/in/manual_control_setpoint', qos_profile)

        # Subscribe to the Joy topic
        self.subscription_joy = self.create_subscription(
            Joy,
            "/joy",
            self.joy_callback,
            qos_profile
        )

        # Initialize vehicle mode and arm state
        self.current_mode = 'manual'
        self.is_armed = False

        self.get_logger().info("Ackermann Controller Started")

    # def sensor_combined_callback(self, msg):
    #     self.get_logger().info('T: "%d"' % msg.timestamp)

    def joy_callback(self, msg):
        # Check button presses for arming/disarming
        if msg.buttons[7] == 1:  # Start button
            self.arm()
        elif msg.buttons[6] == 1:  # Back button
            self.disarm()

        # Check A/B buttons for mode switching
        if msg.buttons[0] == 1:  # A button for manual mode
            self.current_mode = 'manual'
            self.manual_mode()
        elif msg.buttons[1] == 1:  # B button for offboard mode
            self.current_mode = 'offboard'
            self.offboard_mode()

        # Map joystick axes to vehicle controls
        roll = msg.axes[0]  # Left Stick X
        pitch = msg.axes[1]  # Left Stick Y
        throttle = msg.axes[2]  # Right Stick Y
        yaw = msg.axes[3]  # Right Stick X

        self.publish_manual_control(pitch, roll, throttle, yaw)

    # Arm the vehicle
    def arm(self):
        if not self.is_armed:
            self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 1.0)
            self.is_armed = True
            self.get_logger().info("Vehicle Armed")

    # Disarm the vehicle
    def disarm(self):
        if self.is_armed:
            self.publish_vehicle_command(VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM, 0.0)
            self.is_armed = False
            self.get_logger().info("Vehicle Disarmed")

    def manual_mode(self):
        self.publish_vehicle_command(param1=1.0, param2=1.0)
        self.get_logger().info("Switched to Manual Mode")

    def offboard_mode(self):
        self.publish_vehicle_command(1.0,6.0)  # Change mode ID as needed
        self.get_logger().info("Switched to Offboard Mode")

    # Send Manual Controls to Autopilot
    def publish_manual_control(self, x, y, th, r):
        manual_control_msg = ManualControlSetpoint()
        manual_control_msg.timestamp = self.get_clock().now().nanoseconds // 1000  # time in microseconds
        manual_control_msg.data_source = 0
        manual_control_msg.roll = y
        manual_control_msg.pitch = x
        manual_control_msg.yaw = r
        manual_control_msg.throttle = th

        self.publisher_manual_control.publish(manual_control_msg)

    # Publish vehicle commands
    def publish_vehicle_command(self, param1=0.0, param2=0.0):
        msg = VehicleCommand()
        msg.param1 = param1
        msg.param2 = param2
        msg.command = 176  # command ID
        msg.target_system = 1  # system which should execute the command
        msg.target_component = 1  # component which should execute the command, 0 for all components
        msg.source_system = 0  # system sending the command
        msg.source_component = 0  # component sending the command
        msg.from_external = False
        msg.timestamp = self.get_clock().now().nanoseconds // 1000  # time in microseconds
        self.vehicle_command_publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)

    print("Starting Locomotion...\n")

    ackermann_controller = AckermannController()

    rclpy.spin(ackermann_controller)

    ackermann_controller.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
