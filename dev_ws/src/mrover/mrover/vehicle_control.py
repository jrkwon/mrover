
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from px4_msgs.msg import ManualControlSetpoint, VehicleCommand,OffboardControlMode
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy
from std_msgs.msg import Bool
from rclpy.qos import QoSProfile
import time

class VehicleControl(Node):
    def __init__(self):
        super().__init__('vehicle_control')

        
        # Declare parameters (these will be fetched from the YAML file)
        self.declare_parameter('arm_button', 7)
        self.declare_parameter('disarm_button', 6)
        self.declare_parameter('offboard_button', 0)
        self.declare_parameter('manual_button', 1)

        # Fetch the parameters from YAML or use defaults
        self.arm_button = self.get_parameter('arm_button').get_parameter_value().integer_value
        self.disarm_button = self.get_parameter('disarm_button').get_parameter_value().integer_value
        self.offboard_button = self.get_parameter('offboard_button').get_parameter_value().integer_value
        self.manual_button = self.get_parameter('manual_button').get_parameter_value().integer_value


        # Initialize vehicle command publisher
        # QoS profile for communication with PX4
        qos_profile = QoSProfile(
            reliability = QoSReliabilityPolicy.BEST_EFFORT,
			durability = QoSDurabilityPolicy.TRANSIENT_LOCAL,
			history = QoSHistoryPolicy.KEEP_LAST,
            depth=10
        )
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
        # self.manual_control_publisher = self.create_publisher(
        #     ManualControlSetpoint,
        #     '/fmu/in/manual_control_setpoint',
        #     10
        # )

        # Subscribe to joystick input
        self.joy_subscriber = self.create_subscription(Joy, '/joy', self.joy_callback, 10)

        # Create a timer to send the mode change command every 100 ms (10 Hz)
        self.timer = self.create_timer(0.1, self.send_command)
        self.timer2 = self.create_timer(0.2, self.cmdloop_callback)
        

        self.current_mode = None
        self.joystick_state = None
        # Initialize control values
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
        self.throttle = 0.0

    def joy_callback(self, msg):
        """Handle joystick input to control roll, pitch, yaw, throttle and arming/disarming"""
        # Map joystick axes to roll, pitch, yaw, and throttle
        # self.set_controls(
        #     roll=msg.axes[0],      # Left stick X axis -> roll
        #     pitch=msg.axes[1],     # Left stick Y axis -> pitch
        #     yaw=msg.axes[3],       # Right stick X axis -> yaw
        #     throttle=(msg.axes[4]) # Throttle (0 to 1 range) on left trigger
        # )
        # self.send_manual_control()
        
        # Store the state of the joystick buttons
        self.joystick_state = msg.buttons

        # Check joystick buttons to switch modes
        if self.joystick_state[self.arm_button]:
            self.current_mode = 'ARM'
        elif self.joystick_state[self.disarm_button]:
            self.current_mode = 'DISARM'
        elif self.joystick_state[self.offboard_button]:
            self.current_mode = 'OFFBOARD'
        elif self.joystick_state[self.manual_button]:
            self.current_mode = 'MANUAL'

    def send_command(self):
        if self.current_mode is None:
            return
        
        command = VehicleCommand()
        command.timestamp = int(time.time() * 1e6)  # PX4 expects time in microseconds

        if self.current_mode == 'ARM':
            command.command = VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM
            command.param1 = 1.0  # Arm
            self.get_logger().info('Arming vehicle...')
        elif self.current_mode == 'DISARM':
            command.command = VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM
            command.param1 = 0.0  # Disarm
            self.get_logger().info('Disarming vehicle...')
        elif self.current_mode == 'OFFBOARD':
            command.command = VehicleCommand.VEHICLE_CMD_DO_SET_MODE
            command.param1 = 1.0  # Custom mode flag for offboard
            command.param2 = 6.0  # Offboard mode
            self.get_logger().info('Switching to Offboard mode...')
        elif self.current_mode == 'MANUAL':
            command.command = VehicleCommand.VEHICLE_CMD_DO_SET_MODE
            command.param1 = 1.0  # Custom mode flag for manual
            command.param2 = 1.0  # Manual mode
            self.get_logger().info('Switching to Manual mode...')
        
        # Publish the vehicle command
        self.vehicle_command_publisher.publish(command)
    def cmdloop_callback(self):
        # Publish offboard control modes
        offboard_msg = OffboardControlMode()
        # offboard_msg.timestamp = int(Clock().now().nanoseconds / 1000)
        offboard_msg.position=False
        offboard_msg.velocity=False
        offboard_msg.attitude=True
        offboard_msg.acceleration=False
        self.publisher_offboard_mode.publish(offboard_msg)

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
        self.throttle = max(min(throttle, 1.0), -1.0)

def main(args=None):
    rclpy.init(args=args)

    vehicle_control = VehicleControl()
    
    try:
       rclpy.spin(vehicle_control)
    except KeyboardInterrupt:
        pass
    
    vehicle_control.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()