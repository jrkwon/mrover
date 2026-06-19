
# Manual Control Tutorial

## Background

This tutorial provides instructions on how to set up and run the **manual control system** for the BMROVER platform. The manual control module enables direct control of the vehicle using inputs received via ROS 2 topics and processed through the PX4 DDS interface. This system integrates a custom control stack with PX4 Autopilot and supports real-time communication using Micro XRCE-DDS Agent over serial.

The setup is based on a ROS 2 Humble workspace and leverages DDS communication between the rover hardware and onboard PX4 system. This guide assumes that you've set up your hardware correctly and are ready to initiate manual driving using `mrover_drive_with_lidar.launch.py`.

---

## Getting Started

### Prerequisites

Ensure that:
- ROS 2 Humble is installed
- PX4 firmware with DDS integration is flashed on your autopilot
- Micro XRCE-DDS Agent is installed on your system
- Your PX4 board is connected via USB (e.g., `/dev/ttyUSB0`)

---

### Steps

1. **Clone the Repository**

```bash
git clone https://github.com/jomidokunMain/B-MROVER-pvt.git -b humble --recursive
```

2. **Navigate to the Workspace Directory**

```bash
cd B-MROVER-pvt/dev_ws
```

3. **Build the Workspace**

```bash
colcon build --symlink-install
```

4. **Source the Workspace**

After the build completes:

```bash
cd ..
source dev_ws/install/setup.bash
```

5. **Open Three Terminals**

For each terminal, run:

```bash
source dev_ws/install/setup.bash
```

6. **Run the DDS Agent (Terminal 1)**

```bash
MicroXRCEAgent serial --dev /dev/ttyUSB0 -b 2000000
```

7. **Launch the Manual Control System (Terminal 2)**

```bash
ros2 launch mrover_control mrover_drive_with_lidar.launch.py
```

8. **Verify ROS 2 Topics (Terminal 3)**

```bash
ros2 topic list
```

You should now see topics related to manual control, lidar, and PX4 communication being published and subscribed.

---

For advanced setup or troubleshooting, refer to the full [Setup Guide](projects/vehicle_setup.md) or contact the development team.