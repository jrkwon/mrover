# **B-MROVER**

## **Quick Summary**

The B-MROVER is a modular, remotely operated vehicle system designed for flexible adaptation to various ride-on vehicles. It incorporates a robust combination of hardware modifications and software systems to enable drive-by-wire functionality, making it suitable for experimental and educational purposes in robotics and autonomous vehicle research.

---

## **A Quick Overview of Vehicle Design**

1. **Generic Vehicle**: Base vehicle selection and functionality.
2. **Modification of the Generic Vehicle**: Enhancements to integrate steering and throttle controls with encoders.
3. **Control Unit (Drive-by-Wire System)**: Key components enabling electronic control.
4. **Software**: Tools, frameworks, and custom code powering the B-MROVER system.
5. **Complete Material For one Vehicle**: Tools, frameworks, and custom code powering the B-MROVER system.

---

## **Generic Vehicle**

The generic vehicle is a ride-on vehicle equipped with steering and throttle functionality. Examples include electric toy cars or small mobility scooters. Below is a tabulated list of ride-on vehicles and their prices:

| **Vehicle Model**     | **Type**    | **Price (USD)** | **Remarks**           |
| --------------------------- | ----------------- | --------------------- | --------------------------- |
| Razor E300 Electric Scooter | Electric Scooter  | $299.99               | Compact and lightweight.    |
| Power Wheels Jeep Wrangler  | Ride-on Toy Car   | $279.99               | Durable, with two motors.   |
| Hauck Nerf Battle Racer     | Pedal Go-Kart     | $199.99               | Requires motorization.      |
| Actev Arrow Smart-Kart      | Smart Ride-on Car | $599.99               | Built-in Bluetooth control. |

---

## **Modification of the Generic Vehicle**

The primary modifications involve enabling precise control over steering and throttle by installing encoders. The approach depends on the vehicle's existing motor configuration.

### **Two Approaches to Modification:**

1. **Installing an encoder directly onto the in-built motor**

   - Useful if the vehicle’s motor supports external encoder attachment.
   - Cost-effective with minimal hardware changes.
2. **Replacing the motor with one pre-equipped with an encoder**

   - Suitable when the existing motor does not support encoder installation.
   - May involve additional steps, such as transferring gears to the new motor.

---

### **Case 1: Installing Encoder Directly to the In-Built Motor**

#### **Materials Needed**

| **Material**                   | **Description**                                    | **Price (USD)** | **Link**                                |
| ------------------------------------ | -------------------------------------------------------- | --------------------- | --------------------------------------------- |
| CHANCS Permanent Magnet DC 775 Motor | 16PPR AB Phase Hall Magnetic Encoder Brush Motor Encoder | $15.99                | [Buy here](https://www.amazon.com/dp/B0B14TSHR8) |
| Motor Gear Pinion Set                | Compatible with various motor shafts for gear attachment | $10.00                | [Buy here](https://www.amazon.com/dp/B088H597QK) |

---

### **Case 2: Replace the Motor with a Motor with Encoder Attached**

#### **Materials Needed**

| **Material**                    | **Description**                                       | **Price (USD)** | **Link**                                                                                 |
| ------------------------------------- | ----------------------------------------------------------- | --------------------- | ---------------------------------------------------------------------------------------------- |
| New Motor                             | Pre-equipped with encoder for enhanced compatibility        | Varies                | Supplier-specific.                                                                             |
| Encoder                               | Standalone high-resolution encoder for motor shaft tracking | Varies                | Supplier-specific.                                                                             |
| Gear Puller Remover Professional Tool | Tool for removing and reattaching motor pinions or gears    | $9.99                 | [Buy here](https://www.amazon.com/Zouminy-Remover-Professional-Universal-Accessory/dp/B07X3JJYG8) |

---

## **Control Unit (Drive-by-Wire System**)

The control unit translates electronic commands into mechanical actions, enabling drive-by-wire functionality.

#### **Materials Needed**

| **Material**      | **Description**                                              | **Price (USD)** |
| ----------------------- | ------------------------------------------------------------------ | --------------------- |
| Sabertooth Motor Driver | High-efficiency motor controller suitable for DC motors            | $124.95               |
| PX4 Flight Controller   | Autopilot hardware with versatile connectivity for vehicle control | $200.00               |

---

## **Software**

The software stack integrates various tools to manage and control the B-MROVER. Key components include:

- **Operating System**: ROS2 (Robot Operating System)  for middleware communication and sensor integration.( ***tested distro: humble, foxy***)
- **Control Algorithms**: Custom code for interpreting joystick commands and sending them to the vehicle.
- **Encoders and Odometry**: Real-time processing of encoder data to provide vehicle position and speed feedback.
- **User Interface**: A web-based or joystick-driven GUI for remote operation.

![BMROVER Flowchart](../config/assert/BMROVER-flowchart_main.png)

---

## **Complete Material For one Vehicle**

| **SN** | **Material**                                    | **Description**                                                                                                   | **Price (USD)** | **Link**                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| ------------ | ----------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- | --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1.           | POSTACK 24V 2 Seater Kids Ride On Tractor             | A vehicle from the above vehicle section can be selected                                                                | $260                  | [Buy here](https://www.amazon.com/POSTACK-Wheeler-Battery-Electric-Bluetooth/dp/B0CJTWDC38/ref=pd_ci_mcx_mh_pe_rm_d1_hxwPPE_sspa_dk_det_cao_p_20_1?pd_rd_i=B0CJTWDC38&pd_rd_w=gvRaY&content-id=amzn1.sym.3bba2f86-7281-4818-a6f9-475c5fdf4076&pf_rd_p=3bba2f86-7281-4818-a6f9-475c5fdf4076&pf_rd_r=CC0K7HZZM17960RHTDQK&pd_rd_wg=CubWL&pd_rd_r=d99e20e8-397e-4478-8d14-23f57d3b441d&th=1)                                                                                                                  |
| 2.           | **Case1:** CHANCS Permanent Magnet DC 775 Motor | 16PPR AB Phase Hall Magnetic Encoder Brush Motor Encoder                                                                | $15.99                | [Buy here](https://www.amazon.com/dp/B0B14TSHR8)                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| 3.           | **Case1:**  Motor Gear Pinion Set               | Compatible with various motor shafts for gear attachment                                                                | $7.00                 | [Buy here](https://www.amazon.com/dp/B088H597QK)                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| 2,3.         | **Case2:** Motor and Encoder attached           | The option may varies depending on the type common types**throttle:**(RS-550,555) **Steering:**(RS-390,385) | $                     | [Buy here]()                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| 4.           | Pixhawk 6c                                            | Autopilot hardware with versatile connectivity for vehicle control                                                      | $ 220                 | [Buy here](https://holybro.com/products/pixhawk-6c?srsltid=AfmBOorh8mpKX09nmnDQXVfWdB1qT2UyItpOjfXCqLuftAMtPyWP0kx7)                                                                                                                                                                                                                                                                                                                                                                                       |
| 5.           | Sabertooth                                            | High-efficiency motor controller suitable for DC motors(PN00218-DME3 Sabertooth 2x32 Dual 32A Motor Driver)             | $ 125                 | [Buy here](https://makermotor.com/pn00218-dme3-sabertooth-2x32-dual-32a-motor-driver/?srsltid=AfmBOopxl4AbwAe2YP6Yh__nAi1_fmLxM1Qw61KG3iVOWs4iV6JwHTmb)                                                                                                                                                                                                                                                                                                                                                    |
| 6.           | DTech USB to TTL Serial 3.3V Adapter Cable            | FMU communciaction with ros2 topics                                                                                     | $ 12.99               | [Buy here](https://www.amazon.com/Serial-Adapter-Signal-Prolific-Windows/dp/B07R8BQYW1/ref=sr_1_6?crid=GHKOX6IUS4W1&dib=eyJ2IjoiMSJ9.p2GVQfvDxU9tBuAxA5elSW3m0UiSDPenCu7BIYhQhtXHF53NF0Iki2FzHMzFDT_DfHPt-9ep9rrtokmn6_bHhrH7ISrZOAv9VVhImNdPXdzmfwMo_3YYGp08jhywAUA4kxTobUj6UNoZ8CCVM1vJPYnfhMFqpYQJNWAyduVNcHYJwGtpm-odKg4pxd1f7TcdKs0fo7BLuDu3zgBmTJgZspzSe3LxVW9rQ-x8syI1A7o.OQ8SzcjQ2ji8x07Jbn8Ys1MVHDAEwIRadhoLyU0NCpA&dib_tag=se&keywords=usb+ttl&qid=1732072511&sprefix=usb+tt%2Caps%2C166&sr=8-6) |
| 7.           | Nano V3.0 (3qt)                                       | FMU communciaction with ros2 topics                                                                                     | $ 12.99               | [Buy here](https://www.amazon.com/LAFVIN-Board-ATmega328P-Micro-Controller-Arduino/dp/B07G99NNXL?dib=eyJ2IjoiMSJ9.6QPRL9EGieCqVheJYNSvYLiNSaIKqAuyrl-iTXMnEEHISBC2TUwugvR9icBouQJ4Hrk3jSE0Y20EloNUR12k_OZoQKKPbZhm6ZlJZVn2hXxzMX4tiKWsI9RsKQqj14vgRwVB6dOBms27Ejk3AvgLy1C8xIQH10BLur5E3G_w5mg7_JnFb7XSaPUJuODuozBnrEJvh85ovIE9kk_5ezLKzY2A-XNVwDHI8sBC1MFl1LM.q1uwo3qVlzEkYMRWaSIb4NtFpDoRqpFtdjjXTqq4g9o&dib_tag=se&keywords=arduino+nano&qid=1733249681&sr=8-1)                                          |

---

## **List of addition Vehicles**

| **SN** | **Material**                                                                         | **Description**                                    | **Price (USD)**                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | **Link**                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| ------------ | ------------------------------------------------------------------------------------------ | -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1.           | ELEMARA 2 Seater Ride on Toy for Big Kids                                                  | A vehicle from the above vehicle section can be selected | $369 (coupon $80)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | [Buy here](https://www.amazon.com/ELEMARA-Powered-Electric-Battery-Bluetooth/dp/B0DHCVHCJY/ref=sr_1_48?dib=eyJ2IjoiMSJ9.UcqOiT0oDfxauEcdSmUDe9L9yz3ygx40Zl2GzQZda7cz8g-vpZcjk6gTGkRP1T8vdyB09RZk5xZKyLcoheglq0m_tivGwXIWEh_NgmnvPZNEM7y8MRv4zcEuTQHyotVVE-0C03DoncMGrcnl7OPsfVDnDjcjikqMjJ-AIw9jrziokaydniKBuY9HP0k0Uf4cgePpem7B9YCnOM14-jBagYIkGjgViV-TM9GMkbRMFpNbhLHRSc-cwm537GmnvvemyNBTCTvxZniCvv8OJ12KxQz52Bcb4L8MxuzoAwxocVM._tb9sq0QYUOoPVaqgRKARzdeiPkQ1hS9Jv2OnzZiVzk&dib_tag=se&keywords=2%2Bwheel%2Bdrive%2Bride&qid=1733264416&sr=8-48&th=1) |
| 2.           | 24V 2 Seater Ride on Car for Kids, 4 Wheel Drive Truck with Leather Seat and Remote Contro | $250                                                     | [Buy here](https://www.amazon.com/Leather-Control-Off-Road-Powerful-Bluetooth/dp/B0D7G7KPKF/ref=sr_1_31?dib=eyJ2IjoiMSJ9.UcqOiT0oDfxauEcdSmUDe9L9yz3ygx40Zl2GzQZda7cz8g-vpZcjk6gTGkRP1T8vdyB09RZk5xZKyLcoheglq0m_tivGwXIWEh_NgmnvPZNEM7y8MRv4zcEuTQHyotVVE-0C03DoncMGrcnl7OPsfcHgVkeEZtPRSAq8-MWljHWeVHgJd6VK-l-d8nG67T-ZdTb6vYnUWt9OxwN4u6WJWulxwa7Hlyo4bHQIjxgb7_bvq8Dzuj8PdUaSRY5dPwxc48ye1kpWz9mmogHE84ghoP3c7al0EqdM1W-vAnaM-o0.RXKV1OEefwFsgM9rj5OJNbJho8wvU0L4Abhp9Jsb-xw&dib_tag=se&keywords=2%2Bwheel%2Bdrive%2Bride&qid=1733265064&sr=8-31&th=1) |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |

---

## To Do

- [X] Add the software flowchart
- [X] Document the usage process and parameters
- [ ] upload demo test
- [ ] Clean up remaining connections to original demo code
- [ ] Add license etc (in the meantime, do whatever you want with it)
- [ ] Videos tutorial upload
