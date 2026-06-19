#include "Wire.h"

#define DEVICE_I2C_ADDR   0x02
#define DEVICE_ID         'N'

enum Register {
  EncoderID = 0x00,
  EncoderData = 0x01,
  EncoderPPR = 0x02
};

// Interface settings
const uint32_t baudrate = 115200;

const uint8_t THROTTLE_WHEEL = 0;
const uint8_t STEER_WHEEL = 1;

// Pin mapping for Phase A and B (Throttle)
const uint8_t phaseA[1] = {3}; // Throttle wheel phase A pin
const uint8_t phaseB[1] = {5}; // Throttle wheel phase B pin

// Encoder processing variables for Throttle
int32_t encoderCount[1] = {0};
int32_t lastEncoderCount[1] = {0};
int16_t rpm[1] = {0};

const uint16_t encoderPulsesPerRevolution = 52;
int16_t rpmCounter = 0;
uint32_t timestamp = 0;

// I2C interface handling variables
Register i2cRegisterRequest = 0;

// Steering encoder (from second code)

int encoderPin1 = 2; // Steering Encoder Output 'A'
int encoderPin2 = 4; // Steering Encoder Output 'B'
volatile int lastEncoded = 0; 
volatile long encoderValue = 0; // Steering raw encoder value

void setup() {
  // Configure GPIOs for throttle phase A and B as inputs
  pinMode(phaseA[THROTTLE_WHEEL], INPUT);
  pinMode(phaseB[THROTTLE_WHEEL], INPUT);


  // Configure pins for steering encoder
  pinMode(encoderPin1, INPUT_PULLUP); 
  pinMode(encoderPin2, INPUT_PULLUP);
  // digitalWrite(encoderPin1, HIGH); // turn pullup resistor on
  // digitalWrite(encoderPin2, HIGH); // turn pullup resistor on

  // Attach interrupts for throttle and steering encoders
  attachInterrupt(digitalPinToInterrupt(phaseA[THROTTLE_WHEEL]), handleThrottleWheel, CHANGE);
  attachInterrupt(digitalPinToInterrupt(encoderPin1), updateSteerWheel, CHANGE); 
  // attachInterrupt(digitalPinToInterrupt(encoderPin2), updateSteerWheel, CHANGE);

  // Enable Pin Change Interrupt on encoderPin2
  PCICR |= (1 << PCIE2);            // Enable Pin Change Interrupt for PORTD
  PCMSK2 |= (1 << PCINT20); 

  // Config digital interfaces
  Serial.begin(baudrate);
  Wire.begin(DEVICE_I2C_ADDR);
  Wire.onReceive(I2CRX_IRQ);
  Wire.onRequest(I2CReq_IRQ);
}

void loop() {
  // RPM calculation for throttle, updated every 100ms
  if ((timestamp + 100) < millis()) {
    if (rpmCounter == 0) {
      // Calculate RPM based on throttle encoder counts
      rpm[THROTTLE_WHEEL] = ((encoderCount[THROTTLE_WHEEL] - lastEncoderCount[THROTTLE_WHEEL]) * 60) / encoderPulsesPerRevolution;
      lastEncoderCount[THROTTLE_WHEEL] = encoderCount[THROTTLE_WHEEL];
      rpmCounter = 10;
    }
    rpmCounter -= 1;
    timestamp = millis();

    // Print encoder counts and RPM
    Serial.print("Throttle Wheel Encoder Count: ");
    Serial.println(encoderCount[THROTTLE_WHEEL]/encoderPulsesPerRevolution);
    // Serial.print("Throttle Wheel RPM: ");
    // Serial.println(rpm[THROTTLE_WHEEL]);

    // Print steering wheel encoder value (forward and reverse)
    Serial.print("Steering Wheel Encoder Value: ");
    Serial.println(encoderValue);

    // Control motor direction for steering as per second code (for testing)
  }
}

// Interrupt handler for throttle encoder (unchanged)
void handleThrottleWheel() {
  if (digitalRead(phaseA[THROTTLE_WHEEL]) == digitalRead(phaseB[THROTTLE_WHEEL])) {
    encoderCount[THROTTLE_WHEEL]++;
  } else {
    encoderCount[THROTTLE_WHEEL]--;
  }
}

// Interrupt handler for steering encoder (from second code)
void updateSteerWheel() {
  int MSB = digitalRead(encoderPin1); //MSB = most significant bit
  int LSB = digitalRead(encoderPin2); //LSB = least significant bit
  int encoded = (MSB << 1) | LSB; // converting the 2 pin value to single number
  int sum = (lastEncoded << 2) | encoded; // adding to the previous encoded value

  if(sum == 0b1101 || sum == 0b0100 || sum == 0b0010 || sum == 0b1011) encoderValue--;
  if(sum == 0b1110 || sum == 0b0111 || sum == 0b0001 || sum == 0b1000) encoderValue++;

  lastEncoded = encoded; // store this value for next time
}
// Pin Change Interrupt for encoderPin2
ISR(PCINT2_vect) {
  updateSteerWheel();
}

void I2CRX_IRQ(int count) {
  // I2C RX IRQ Handler
  i2cRegisterRequest = Wire.read();
  while (Wire.available()) {
    Wire.read();
  }
}

void I2CReq_IRQ() {
  uint8_t txDataIndex = 0;
  uint8_t txData[20];  // Increase the buffer size to handle extra data
  
  switch (i2cRegisterRequest) {
    case EncoderID: {
      txData[txDataIndex++] = DEVICE_ID;
      Wire.write(txData, txDataIndex);
      break;
    }
    case EncoderData: {
      // Transmit throttle wheel encoder data
      txData[txDataIndex++] = encoderCount[THROTTLE_WHEEL]/encoderPulsesPerRevolution >> 24;
      txData[txDataIndex++] = encoderCount[THROTTLE_WHEEL]/encoderPulsesPerRevolution  >> 16;
      txData[txDataIndex++] = encoderCount[THROTTLE_WHEEL]/encoderPulsesPerRevolution  >> 8;
      txData[txDataIndex++] = encoderCount[THROTTLE_WHEEL]/encoderPulsesPerRevolution ;
      txData[txDataIndex++] = rpm[THROTTLE_WHEEL]/encoderPulsesPerRevolution  >> 8;
      txData[txDataIndex++] = rpm[THROTTLE_WHEEL]/encoderPulsesPerRevolution ;

      // Transmit steering wheel encoder value
      txData[txDataIndex++] = encoderValue >> 24;
      txData[txDataIndex++] = encoderValue >> 16;
      txData[txDataIndex++] = encoderValue >> 8;
      txData[txDataIndex++] = encoderValue;

      Wire.write(txData, txDataIndex);
      break;
    }
    case EncoderPPR: {
      txData[txDataIndex++] = encoderPulsesPerRevolution >> 8;
      txData[txDataIndex++] = encoderPulsesPerRevolution;
      Wire.write(txData, txDataIndex);
      break;
    }
  }
}