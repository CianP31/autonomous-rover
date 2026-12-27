"""
Obstacle avoidance for a four-wheeled rover.

Reads two ultrasonic sensors and steers away from whichever side is blocked.
Runs on a Raspberry Pi 4. Press Ctrl+C to stop.
"""

import RPi.GPIO as GPIO
import time

# ---------------------------------------------------------
# 1. Pins (BCM numbering)
# ---------------------------------------------------------
# Cytron MDD10A motor driver
PWM_LEFT = 12   # Hardware PWM pin
DIR_LEFT = 5
PWM_RIGHT = 13  # Hardware PWM pin
DIR_RIGHT = 6

# HC-SR04P ultrasonic sensors
TRIG_LEFT = 23
ECHO_LEFT = 24
TRIG_RIGHT = 17
ECHO_RIGHT = 27

# Settings
OBSTACLE_THRESHOLD_CM = 25.0
DRIVE_SPEED = 50       # Duty cycle, 0 to 100
TURN_SPEED = 45
SENSOR_TIMEOUT = 0.04  # Seconds to wait for an echo before giving up

# ---------------------------------------------------------
# 2. Hardware setup
# ---------------------------------------------------------
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Motor driver pins
for pin in [PWM_LEFT, DIR_LEFT, PWM_RIGHT, DIR_RIGHT]:
    GPIO.setup(pin, GPIO.OUT)

# Sensor pins
GPIO.setup(TRIG_LEFT, GPIO.OUT)
GPIO.setup(ECHO_LEFT, GPIO.IN)
GPIO.setup(TRIG_RIGHT, GPIO.OUT)
GPIO.setup(ECHO_RIGHT, GPIO.IN)

# Triggers start low
GPIO.output(TRIG_LEFT, False)
GPIO.output(TRIG_RIGHT, False)

# PWM at 1000 Hz
pwm_l = GPIO.PWM(PWM_LEFT, 1000)
pwm_r = GPIO.PWM(PWM_RIGHT, 1000)
pwm_l.start(0)
pwm_r.start(0)

# ---------------------------------------------------------
# 3. Motors and sensors
# ---------------------------------------------------------
def set_motors(left_speed, right_speed):
    """
    Sets the speed of each side, -100 to 100. Negative is reverse.
    """
    # Left motor
    GPIO.output(DIR_LEFT, GPIO.HIGH if left_speed >= 0 else GPIO.LOW)
    pwm_l.ChangeDutyCycle(min(abs(left_speed), 100))

    # Right motor
    GPIO.output(DIR_RIGHT, GPIO.HIGH if right_speed >= 0 else GPIO.LOW)
    pwm_r.ChangeDutyCycle(min(abs(right_speed), 100))

def get_distance(trig_pin, echo_pin):
    """
    Returns the distance in cm, or None if no echo comes back in time.
    """
    # 10 microsecond trigger pulse
    GPIO.output(trig_pin, True)
    time.sleep(0.00001)
    GPIO.output(trig_pin, False)

    timeout_start = time.time()
    pulse_start = timeout_start
    pulse_end = timeout_start

    # Wait for the echo pin to go high
    while GPIO.input(echo_pin) == 0:
        pulse_start = time.time()
        if pulse_start - timeout_start > SENSOR_TIMEOUT:
            return None  # No echo

    # Wait for it to go low again
    while GPIO.input(echo_pin) == 1:
        pulse_end = time.time()
        if pulse_end - pulse_start > SENSOR_TIMEOUT:
            return None

    # Sound travels about 34300 cm/s, and the pulse goes out and back
    pulse_duration = pulse_end - pulse_start
    distance = pulse_duration * 17150
    return round(distance, 1)

# ---------------------------------------------------------
# 4. Main loop
# ---------------------------------------------------------
try:
    print("Starting autonomous rover control loop... Press Ctrl+C to stop.")
    time.sleep(0.5)

    while True:
        # Pause between sensors so one does not hear the other's pulse
        dist_left = get_distance(TRIG_LEFT, ECHO_LEFT)
        time.sleep(0.02)
        dist_right = get_distance(TRIG_RIGHT, ECHO_RIGHT)

        # Print the readings
        print(f"SENSORS | Left: {dist_left} cm | Right: {dist_right} cm")

        # A missed echo (None) counts as clear
        left_blocked = (dist_left is not None) and (dist_left < OBSTACLE_THRESHOLD_CM)
        right_blocked = (dist_right is not None) and (dist_right < OBSTACLE_THRESHOLD_CM)

        # Pick a move
        if left_blocked and right_blocked:
            print("STATE: BOTH BLOCKED -> Backing up & turning")
            set_motors(-DRIVE_SPEED, -DRIVE_SPEED)
            time.sleep(0.4)
            set_motors(TURN_SPEED, -TURN_SPEED)
            time.sleep(0.4)
        elif left_blocked:
            print("STATE: LEFT BLOCKED -> Turning Right")
            set_motors(TURN_SPEED, -TURN_SPEED)
        elif right_blocked:
            print("STATE: RIGHT BLOCKED -> Turning Left")
            set_motors(-TURN_SPEED, TURN_SPEED)
        else:
            print("STATE: CLEAR -> Driving Forward")
            set_motors(DRIVE_SPEED, DRIVE_SPEED)

        time.sleep(0.05)

except KeyboardInterrupt:
    print("\nEmergency stop triggered by user.")

finally:
    set_motors(0, 0)
    pwm_l.stop()
    pwm_r.stop()
    GPIO.cleanup()
    print("GPIO cleaned up safely.")
