#!/usr/bin/env python3
import math
import numpy as np
import time


class AckermannOdometry:
    def __init__(self, wheel_base: float):
        # Distance between front and rear wheels
        self.wheel_base = wheel_base

        # Encoder-related variables
        self.front_encoders = False
        self.back_encoders = False
        self.encoder_values = np.array([0, 0, 0, 0])  # frVal, flVal, brVal, blVal
        self.ticks_per_revolution = 0
        self.wheel_circumference = 0.0
        self.encoder_count = np.array([0, 0, 0, 0])
        self.rps = np.array([0.0, 0.0, 0.0, 0.0])

        # RC Command-specific variables
        self.speed_scale = np.array([0.0, 1.0])  # y = s[0] + s[1] * x
        self.steering_scale = np.array([0.0, 1.0])  # y = s[0] + s[1] * x

        # Timekeeping variable
        self.time = time.time()

        # Pose variables
        self.pose_point = np.array([0.0, 0.0, 0.0])  # Pose: X, Y, Z (global referenced)
        self.pose_orientation = np.array([0.0, 0.0, 0.0])  # Orientation: X (roll), Y (pitch), Z (yaw) (local referenced)

        # Twist (speed) variables
        self.twist_linear = np.array([0.0, 0.0, 0.0])  # Linear velocities (m/s): X, Y, Z (local referenced)
        self.twist_angular = np.array([0.0, 0.0, 0.0])  # Angular velocities (rad/s): X (roll), Y (pitch), Z (yaw)

    def setup_encoders(self, front: bool, back: bool, ticks_per_revolution: int, wheel_circumference: float):
        # Configure encoders
        self.front_encoders = front
        self.back_encoders = back
        self.ticks_per_revolution = ticks_per_revolution
        self.wheel_circumference = wheel_circumference

    def setup_rc_scaling(self, steer_offset: float, steer_scale: float, speed_offset: float, speed_scale: float):
        # Set RC scaling factors
        self.speed_scale[0] = speed_offset
        self.speed_scale[1] = speed_scale
        self.steering_scale[0] = steer_offset
        self.steering_scale[1] = steer_scale

    def odometry_update(self, dT):
        # Forward displacement
        dFW = self.twist_linear[0] * dT

        # Virtual wheel angle (steering)
        vYaw = self.twist_angular[2] * dT

        # Delta yaw (change in yaw angle)
        dYaw = (dFW / self.wheel_base) * math.tan(vYaw)

        # Delta X, Y (global reference)
        dX = dFW * math.cos(vYaw) * math.cos(self.pose_orientation[2])
        dY = dFW * math.cos(vYaw) * math.sin(self.pose_orientation[2])

        # Update pose
        self.pose_point[0] += dX
        self.pose_point[1] += dY
        self.pose_orientation[2] += dYaw

    def rc_command_throttle_to_speed(self, throttle: float):
        # Scale RC throttle command to real speed (m/s)
        return self.speed_scale[0] + self.speed_scale[1] * throttle

    def speed_to_rc_command_throttle(self, speed: float):
        # Convert real speed to RC throttle command
        return (speed - self.speed_scale[0]) / self.speed_scale[1]

    def rc_command_steering_to_angle(self, steer: float):
        # Scale RC steering command to real steering angle (radians)
        return self.steering_scale[0] + self.steering_scale[1] * steer

    def angle_to_rc_command_steering(self, angle: float):
        # Convert real steering angle to RC steering command
        return (angle - self.steering_scale[0]) / self.steering_scale[1]

    def steering_angle_from_velocity(self, linear: float, angular: float):
        # Calculate steering angle from linear and angular velocities
        if linear == 0 or angular == 0:
            return 0
        r = linear / angular
        return math.atan(self.wheel_base / r)
    def update_using_encoder_mod(self, steer: float, throttle: float, steerVal: int = None, throttleVal: int = None):
        # Ensure encoder values for steering and throttle are provided
        if steerVal is None or throttleVal is None:
            print("Missing encoder values for steering or throttle")
            return

        # Calculate elapsed time
        deltaTime = time.time() - self.time
        self.time = time.time()

        # Calculate delta encoder counts for steering and throttle
        deltaSteerVal = steerVal - self.encoder_values[0]
        deltaThrottleVal = throttleVal - self.encoder_values[1]
        
        # Update encoder values
        self.encoder_values[0], self.encoder_values[1] = steerVal, throttleVal

        # Update encoder counts (for smoothing, if necessary)
        self.encoder_count[0] += deltaSteerVal
        self.encoder_count[1] += deltaThrottleVal

        # Calculate steering angular twist
        self.twist_angular[2] = -1*(steerVal) # Angular velocity based on steering

        # Calculate throttle RPS and linear twist
        alpha = 0.557  # Filter constant for smoothing
        new_rps_throttle = deltaThrottleVal * (1.0 / self.ticks_per_revolution) * (1.0 / deltaTime)
        self.rps[1] = alpha * new_rps_throttle + (1 - alpha) * self.rps[1]  # Smoothed RPS for throttle

        # Convert RPS to linear velocity (meters per second)
        # Assuming forward throttle gives positive value and backward gives negative
        self.twist_linear[0] = self.rps[1] * self.wheel_circumference

        # Update pose using odometry
        self.odometry_update(deltaTime)



    def update_using_encoder(self, steer: float, speed: float, frVal: int = None, flVal: int = None, brVal: int = None, blVal: int = None):
        # Ensure encoder values are provided
        if self.front_encoders and (frVal is None or flVal is None):
            print("Missing front wheel encoder values")
            return
        if self.back_encoders and (brVal is None or blVal is None):
            print("Missing back wheel encoder values")
            return

        # Calculate elapsed time
        deltaTime = time.time() - self.time
        self.time = time.time()

        # Update encoder values and calculate delta encoder counts
        if self.front_encoders:
            deltaFrVal = frVal - self.encoder_values[0]
            deltaFlVal = flVal - self.encoder_values[1]
            self.encoder_values[0], self.encoder_values[1] = frVal, flVal
            self.encoder_count[0] += deltaFrVal
            self.encoder_count[1] += deltaFlVal

        if self.back_encoders:
            deltaBrVal = brVal - self.encoder_values[2]
            deltaBlVal = blVal - self.encoder_values[3]
            self.encoder_values[2], self.encoder_values[3] = brVal, blVal
            self.encoder_count[2] += deltaBrVal
            self.encoder_count[3] += deltaBlVal

        # Calculate wheel RPS
        alpha = 0.557  # Filter constant
        for i in range(4):
            new_rps = self.encoder_count[i] * (1.0 / self.ticks_per_revolution) * (1.0 / deltaTime)
            self.rps[i] = alpha * new_rps + (1 - alpha) * self.rps[i]
            self.encoder_count[i] = 0

        # Update linear twist value using max RPS
        max_RPS = np.max(np.abs(self.rps))
        self.twist_linear[0] = max_RPS * self.wheel_circumference

        # Update angular twist values
        angle = self.rc_command_steering_to_angle(steer)
        self.twist_angular[2] = angle * (1.0 / deltaTime)

        # Update pose, using odometry calculations
        self.odometry_update(deltaTime)


        # Update pose using odometry
        self.odometry_update(deltaTime)

    def update_using_encoder_rcSteer(self, steer: float, throttle: float, steerVal: int = None, throttleVal: int = None):
        # Ensure encoder values are provided
        if steerVal is None or throttleVal is None:
            print("Missing encoder values for steering or throttle")
            return

        # Calculate elapsed time
        deltaTime = time.time() - self.time
        self.time = time.time()

        # Update encoder values and calculate delta encoder counts
        deltaThrottleVal = throttleVal - self.encoder_values[1]
        self.encoder_values[1] = throttleVal

        # Update encoder counts (for smoothing, if necessary)
        self.encoder_count[1] += deltaThrottleVal


         # Calculate throttle RPS and linear twist
        alpha = 0.557  # Filter constant for smoothing
        new_rps_throttle = deltaThrottleVal * (1.0 / self.ticks_per_revolution) * (1.0 / deltaTime)
        self.rps[1] = alpha * new_rps_throttle + (1 - alpha) * self.rps[1]  # Smoothed RPS for throttle

        # Convert RPS to linear velocity (meters per second)
        # Assuming forward throttle gives positive value and backward gives negative
        self.twist_linear[0] = self.rps[1] * self.wheel_circumference

        # Update angular twist values
        angle = self.rc_command_steering_to_angle(steer)
        self.twist_angular[2] = angle * (1.0 / deltaTime)


        # Update pose using odometry
        self.odometry_update(deltaTime)


    def update_using_rc_command(self, steer: float, speed: float):
        # Calculate elapsed time
        deltaTime = time.time() - self.time
        self.time = time.time()

        # Update linear twist from RC command
        self.twist_linear[0] = self.rc_command_throttle_to_speed(speed)

        # Update angular twist from RC command
        self.twist_angular[2] = self.steering_angle_from_velocity(self.twist_linear[0], steer) * (1.0 / deltaTime)

        # Update pose using odometry
        self.odometry_update(deltaTime)