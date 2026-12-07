# Adaptive Robotic System for Warehouse Floor Obstacle Identification

A Raspberry Pi robot that drives through a warehouse floor and **sees and avoids obstacles in real time**. The Pi streams its camera to a laptop running a **YOLOv8** detector. When an obstacle is detected the robot side-steps around it, and an ultrasonic sensor catches walls the camera misses. Wheel encoders and an IMU keep the turns and distances accurate.

*Final project for ENPM673 Perception for Autonomous Robots.*

---

## Features

- **YOLOv8 object detection** trained on a custom warehouse-floor dataset (6 classes: bag, ball, black shoes, bottle, mug, white shoes)
- **Split compute:** the Pi only captures and drives, while detection runs on the laptop's GPU over a TCP socket
- **Closed-loop motion:** encoder-based distance control with left/right speed balancing, and IMU (yaw) feedback for precise pivots
- **Sensor fusion:** camera detections + HC-SR04 ultrasonic distance for wall avoidance
- **Gripper servo** support for pick-and-place
- **Trained model included** (`DataSets/best.pt`), so you can try it on a webcam right away

## How it works

```mermaid
flowchart LR
    subgraph Pi["Raspberry Pi robot"]
        CAM[PiCamera] --> CL[Stream_Obstacle_Avoidance.py]
        SON[Ultrasonic sensor] --> CL
        CL --> MOT[Motors + encoders<br/>IMU-guided turns]
    end
    subgraph Laptop["Laptop (GPU)"]
        SRV[detection_server.py<br/>YOLOv8 · best.pt]
    end
    CL -- JPEG frames over TCP --> SRV
    SRV -- "'1' obstacle / '0' clear" --> CL
```

For each frame:
1. **Obstacle detected** → pivot left 40°, drive 25 cm, pivot right 40° (side-step)
2. **Otherwise, wall closer than 35 cm** (sonar) → pivot left 90°
3. Drive forward 10 cm and repeat

## Tech stack

**Vision:** Python · YOLOv8 (Ultralytics) · OpenCV · Roboflow
**Robot:** Raspberry Pi · PiCamera · RPi.GPIO · pyserial (Arduino IMU) · HC-SR04 sonar · DC motors with encoders · servo gripper

---

## Quick start

```bash
git clone https://github.com/Rishabh-Namdev/Adaptive-Robotic-System-for-Warehouse-Floor-Obstacle-Identification.git
cd Adaptive-Robotic-System-for-Warehouse-Floor-Obstacle-Identification
```

### 1. Try the detector on your webcam (no robot needed)

| macOS / Linux | Windows |
|---|---|
| `bash run.sh webcam` | `run.bat webcam` |

The launcher creates a virtual environment and installs everything on first run. You can also pass a video file: `bash run.sh webcam clip.mp4`.

Manual alternative:
```bash
pip install -r requirements.txt
python Codes/laptop/webcam_demo.py            # --source clip.mp4, --conf 0.5
```

### 2. Run the full robot

**On the laptop** (start this first):
```bash
bash run.sh server          # Windows: run.bat server
# or: python Codes/laptop/detection_server.py --port 8000 --conf 0.6
```

**On the Raspberry Pi** (same network, use the laptop's IP address):
```bash
bash run.sh robot 192.168.1.20
# or: cd Codes/PI && python3 Stream_Obstacle_Avoidance.py 192.168.1.20 8000
```

Press `Ctrl+C` on the Pi to stop. The motors are stopped and the GPIO pins are released automatically.

### 3. Retrain the model (optional)

```bash
export ROBOFLOW_API_KEY=your_key    # Windows: set ROBOFLOW_API_KEY=your_key
bash run.sh train                   # or: python Codes/laptop/train.py --model yolov8l.pt --epochs 50
```

The notebook `Codes/Obstacle Detection.ipynb` walks through the same steps interactively.

---

## Hardware & wiring

Pin numbers use **BOARD** numbering.

| Part | Pins / port |
|---|---|
| Motor driver IN1, IN2, IN3, IN4 | 31, 33, 35, 37 |
| Gripper servo (PWM) | 36 |
| Wheel encoders (front-left, back-right) | 7, 12 |
| HC-SR04 ultrasonic (trig, echo) | 16, 18 |
| IMU via Arduino (prints yaw in degrees) | `/dev/ttyUSB0` @ 9600 baud |
| Camera | PiCamera (legacy camera stack, 640×480) |

The serial port and robot behaviour constants are at the top of `Codes/PI/Utils/motion.py` and `Codes/PI/Stream_Obstacle_Avoidance.py`.

## Project structure

```
├── Codes/
│   ├── laptop/                         # runs on the laptop
│   │   ├── detection_server.py         # receives Pi frames, runs YOLOv8, replies 1/0
│   │   ├── webcam_demo.py              # live detection on webcam / video
│   │   └── train.py                    # download dataset from Roboflow + train
│   ├── PI/                             # runs on the Raspberry Pi
│   │   ├── Stream_Obstacle_Avoidance.py
│   │   ├── requirements-pi.txt
│   │   └── Utils/
│   │       ├── motion.py               # motors, encoders, IMU-guided pivots, gripper
│   │       ├── sonar.py                # ultrasonic distance
│   │       └── imu.py                  # yaw reader
│   └── Obstacle Detection.ipynb        # train / test walkthrough
├── DataSets/
│   ├── best.pt                         # trained YOLOv8-L weights
│   ├── data.yaml                       # dataset config (6 classes)
│   └── README.md                       # dataset source and license
├── run.sh / run.bat                    # one-command launchers
└── requirements.txt
```

## Dataset

[main2 v1 on Roboflow Universe](https://universe.roboflow.com/xyz-rtzwg/main2) (CC BY 4.0): 2,071 images at 640×640 across 6 classes. See [`DataSets/README.md`](DataSets/README.md).

## License

Code is released under the [MIT License](LICENSE). The dataset is CC BY 4.0 (see `DataSets/`).
