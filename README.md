# Autonomous rover

A four-wheeled rover that drives around on its own and steers away from walls and other obstacles. I designed and built it as a personal project in summer 2026.

![Front of the rover, with two ultrasonic sensors on an angled blue mount and a webcam above them](images/rover-front.jpg)

## Why it has two sensors

The first version had one ultrasonic sensor. It couldn't see to its sides, so it kept running them into walls. I added a second sensor and designed a mount in SolidWorks that points the two 60 degrees apart, each angled 30 degrees off center. After that, it cleared the walls.

## How it decides

The Raspberry Pi reads the left sensor, then the right one, and picks a move. An obstacle closer than 25 cm counts as blocked.

| Left | Right | What it does |
| --- | --- | --- |
| Clear | Clear | Drives forward |
| Blocked | Clear | Turns right |
| Clear | Blocked | Turns left |
| Blocked | Blocked | Backs up, then turns right |

## Parts

| Part | What I used |
| --- | --- |
| Computer | Raspberry Pi 4 |
| Sensors | Two HC-SR04P ultrasonic sensors |
| Motor driver | Cytron MDD10A |
| Battery | 3S 2200 mAh LiPo, about 1.5 hours per charge |
| Pi power | Buck converter with USB-C output |
| Power wiring | Harness with WAGO connectors |
| Body and sensor mount | Designed in SolidWorks, printed on a Bambu Lab P2S |
| Tires and hubs | 3D printed, with bearings in the hubs |

![Wiring diagram](images/wiring.svg)

Red is power and orange is signal.

### Pins (BCM numbering)

| Signal | Left | Right |
| --- | --- | --- |
| Motor PWM | 12 | 13 |
| Motor direction | 5 | 6 |
| Sensor trigger | 23 | 17 |
| Sensor echo | 24 | 27 |

## Running it

On the Raspberry Pi:

```
sudo apt install python3-rpi.gpio
python3 rover.py
```

Press Ctrl+C to stop. The motors shut off and the pins are released.

## Known limits

- A missed echo counts as clear. If a sensor came unplugged, the rover would keep driving.
- There's no rear sensor, so it can't see what's behind it when it backs up.
- The webcam isn't connected to the code yet. It's there so I can add visual navigation later.

## More photos

| Under the lid | Printed tire and hub |
| --- | --- |
| ![Battery, Raspberry Pi, motor driver and wiring inside the body](images/rover-inside.jpg) | ![3D-printed tire and hub with a bearing](images/rover-wheel.jpg) |

I used AI to help write the code.
