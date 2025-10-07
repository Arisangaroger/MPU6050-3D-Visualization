#include <Wire.h>
#include <MPU6050.h>

MPU6050 mpu;

// Timing variables
unsigned long timer = 0;
float timeStep = 0.01;

// Pitch, Roll and Yaw values
float pitch = 0;
float roll = 0;
float yaw = 0;

void setup() {
  Serial.begin(115200);
  
  Wire.begin();
  
  // Initialize MPU6050
  while(!mpu.begin(MPU6050_SCALE_2000DPS, MPU6050_RANGE_2G)) {
    Serial.println("Could not find a valid MPU6050 sensor, check wiring!");
    delay(500);
  }
  
  // Calibrate gyroscope
  mpu.calibrateGyro();
  mpu.setThreshold(3);
  
  Serial.println("MPU6050 Initialized");
  delay(1000);
}

void loop() {
  timer = millis();
  
  // Read normalized values
  Vector normAccel = mpu.readNormalizeAccel();
  Vector normGyro = mpu.readNormalizeGyro();
  
  // Calculate Pitch and Roll from accelerometer
  float accelPitch = -(atan2(normAccel.XAxis, sqrt(normAccel.YAxis*normAccel.YAxis + normAccel.ZAxis*normAccel.ZAxis))*180.0)/M_PI;
  float accelRoll = (atan2(normAccel.YAxis, normAccel.ZAxis)*180.0)/M_PI;
  
  // Gyroscope integration for yaw (since accelerometer cannot measure yaw)
  yaw += normGyro.ZAxis * timeStep;
  
  // Complementary filter for pitch and roll
  pitch = 0.98 * (pitch + normGyro.XAxis * timeStep) + 0.02 * accelPitch;
  roll = 0.98 * (roll + normGyro.YAxis * timeStep) + 0.02 * accelRoll;
  
  // Normalize yaw to -180 to 180 degrees
  if (yaw > 180) yaw -= 360;
  if (yaw < -180) yaw += 360;
  
  // Send data in CSV format: pitch,roll,yaw
  Serial.print(pitch);
  Serial.print(",");
  Serial.print(roll);
  Serial.print(",");
  Serial.println(yaw);
  
  // Wait to maintain loop timing
  delay((timeStep*1000) - (millis() - timer));
}