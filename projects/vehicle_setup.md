# Vehicle Control (mrover)  Unit Setup Guide

This guide provides instructions for integrating the mrover control system into a vehicle.

### A. Identify Major Connectors in the Vehicle

1. **Throttle**: Controls forward and backward motion.
2. **Steering**: Controls the steering position.
3. **Power**: Provides power (12V or 24V).

---

### B. Gather Connectors to Link mrover Control with Existing Vehicle Controls

1. **Throttle Connector**  
2. **Steering Connector**  
3. **Power Connector** (12V or 24V)  

---

### C. Attach Wires to Connectors  

Connect the wires securely to the respective connectors identified in Step B. As show in the schematics

![schematics](../config/assert/schematicsB.png)
---

### D. Build the mrover Control Unit  

#### D.1 Materials Required  

- **Pixhawk**: Any model can be used, but testing has been successfully performed with PX4 and PX6C (see [Technical Documentation](https://drive.google.com/file/d/1D7XLNaIKzd4Cq9E5wppZdPsplctvW-hn/view?usp=sharing)).
- **Sabertooth Motor Controller**  
- **PWM Board**  
- **Wires**  
- **Phillips Head Screwdrivers**: 60-150 mm head.  
- **mrover 3D Casing**: Includes motor controller and Pixhawk enclosures.

#### D.2 Instructions  

1. **Pixhawk Setup**  
   - Connect the following components to the corresponding Pixhawk ports:  
     - **TELEM2**  
     - **GPS Module**  
     - **I/O PWM OUT**  
     - **I2C**  
   - Insert the Pixhawk into its enclosure.

2. **Sabertooth Setup**  
   - Make the following connections:
     - **M1**: Link to the throttle connector identified in Step B.  
     - **M2**: Link to the steering connector identified in Step B.  
     - **B**: Link to the power connector identified in Step B.  
     - **S1**: Link to the PWM board pin 2.  
     - **S2**: Link to the PWM board pin 7.  
     - **0V**: Link to any negative pin on the PWM board.  
   - Insert the Sabertooth into its enclosure.

3. **Finalize Assembly**  
   - Secure all components in their [enclosures](../config/3D_design/v3/px6c_case.SLDPRT).  
   - Tighten all necessary parts of the casing. 
![3dschematics](../config/assert/3dschematics.png)   

### E. Encoder Configuration

1. **Throttle Motor Selection**:
   - **Option 1**:
     a. Remove the motor.
     b. Replace it with a motor equipped with an encoder.
   - **Option 2**:
     a. Attach a 3.15 mm to 5 mm shaft to the motor shaft.
     b. Attach the encoder to the 5 mm motor shaft.

2. **Steering Motor Selection**:
   a. Remove the motor.
   b. Replace it with a motor equipped with an encoder.

3. **Connect Encoder to Arduino Board**:
   - Refer to [technical documentation](#) for details.

---

### F. QGroundControl Configuration  

- Load the custom configuration file (see [Technical Documentation](https://drive.google.com/file/d/1D7XLNaIKzd4Cq9E5wppZdPsplctvW-hn/view?usp=sharing)) into QGroundControl to complete the setup.
- After review in the technical document 
  - 1) Upload the custom firmware in px4 board, see [PX4-Autopilot](https://github.com/jomidokunMain/PX4-Autopilot/tree/wheelEncoder) Documentation which enable the use of our custom wheelencoder. 
  - 2) After uploading the Firmware recalibrate sensor has shown in the [Technical Documentation](https://drive.google.com/file/d/1D7XLNaIKzd4Cq9E5wppZdPsplctvW-hn/view?usp=sharing) of custom configuration.

### G. Setup PX4 DDS Topics

This section covers setting up DDS topics for PX4. The DDS interface is divided into:
- **Core PX4 DDS topics** provided by the PX4-Autopilot
- **Custom DDS topics** for the wheel encoders

---

### 1. Setup Micro XRCE-DDS

#### 1.1 Install and Configure the DDS Agent

```bash
git clone -b v2.4.2 https://github.com/eProsima/Micro-XRCE-DDS-Agent.git
cd Micro-XRCE-DDS-Agent
mkdir build
cd build
cmake ..
make
sudo make install
sudo ldconfig /usr/local/lib/
```

#### 1.2 Setup the DDS Client

To verify the DDS client (`uxrce-dds-client`) is running on your PX4 board:

1. Connect the PX4 board to your computer and access the MAVLink console.
2. Run:

   ```bash
   ps
   ```

3. Look for `uxrce-dds-client` in the list.  
   - If it's **not listed**, start it manually with:

     ```bash
     uxrce_dds_client start -t serial -d /dev/ttyS2 -b p:SER_TEL2_BAUD
     encoder start -X 4
     ```

> **Note:** `TELEM2` corresponds to `/dev/ttyS2` on PX4 boards. This may vary based on the board model. Check your board’s documentation for details. `SER_TEL2_BAUD` is typically set to `2000000`, but can be modified if needed. Refer to the [Technical Documentation](https://drive.google.com/file/d/1D7XLNaIKzd4Cq9E5wppZdPsplctvW-hn/view?usp=sharing) for more info.

#### 1.3 Verify Services Are Running

```bash
uxrce_dds_client status
encoder status
```

#### 1.4 Auto-start on Boot

To avoid manually restarting services on every boot:

1. Remove the SD card from the PX4 board and connect it to your computer.
2. Inside the root of the SD card, create or modify the file `etc/extras.txt`.
3. Add the following lines:

   ```bash
   set +e
   encoder start -X 4
   uxrce_dds_client start -t serial -d /dev/ttyS2 -b p:SER_TEL2_BAUD
   set -e
   ```

---

### 2. Setup PX4–ROS 2 DDS Bridge

Once the DDS client is running on the PX4 board, establish the connection using the agent:

1. Connect the TELEM2 port to your computer via USB.
2. Run the agent on your PC:

   ```bash
   MicroXRCEAgent serial --dev /dev/ttyUSB0 -b 2000000
   ```

If the connection is successful, you’ll see DDS topics being published and subscribed in the terminal.  
To confirm ROS 2 integration, open a terminal with your ROS 2 environment sourced and run:

```bash
ros2 topic list
```

You should now see the DDS topics being bridged into ROS 2.

---

### 3. [Manual Control Setup](projects/manual_control.md)

---

For further details, refer to the full [Technical Documentation](https://drive.google.com/file/d/1D7XLNaIKzd4Cq9E5wppZdPsplctvW-hn/view?usp=sharing).
