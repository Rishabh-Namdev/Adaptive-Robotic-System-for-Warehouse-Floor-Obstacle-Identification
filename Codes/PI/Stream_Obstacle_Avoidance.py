""" Robot side (runs on the Raspberry Pi).

Streams PiCamera frames to the detection server on the laptop and drives around
obstacles based on its answer, using the ultrasonic sensor as a backup for walls.

    server says '1' (object ahead) -> turn left 40 deg, drive 25 cm, turn right 40 deg
    otherwise, sonar < 35 cm       -> turn left 90 deg
    then                           -> drive forward 10 cm

Usage (start Codes/laptop/detection_server.py on the laptop first):
    python3 Stream_Obstacle_Avoidance.py <laptop-ip> [port]
    python3 Stream_Obstacle_Avoidance.py 192.168.1.20 8000
"""

import argparse
import io
import socket
import struct
import time

import picamera
import RPi.GPIO as gpio

from Utils.motion import init, gameover, forward, pivotleft, pivotright
from Utils.sonar import avg_dist

WALL_DISTANCE_CM = 35     # turn away when the sonar reads closer than this
STEP_CM = 10              # forward step between frames
AVOID_TURN_DEG = 40       # side-step angle around a detected object
AVOID_STEP_CM = 25        # distance driven while side-stepping


def main() -> None:
    parser = argparse.ArgumentParser(description='Obstacle-avoiding robot client')
    parser.add_argument('host', help='IP address of the laptop running detection_server.py')
    parser.add_argument('port', nargs='?', type=int, default=8000, help='server port (default: 8000)')
    args = parser.parse_args()

    t1 = time.time()
    print('\n-------->Program Start<--------')
    print('\n-------->Initializing Serial and GPIO pins<--------')
    init()

    print(f'\n-------->Connecting to {args.host}:{args.port}<--------')
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((args.host, args.port))
    print('\n-------->Connected to the server<--------')
    connection = client_socket.makefile('wb')
    try:
        with picamera.PiCamera() as camera:
            camera.resolution = (640, 480)
            camera.vflip = True
            camera.hflip = True
            print('Starting camera...')
            time.sleep(2)  # let the sensor settle
            stream = io.BytesIO()
            for _ in camera.capture_continuous(stream, 'jpeg'):
                # send one frame: 4-byte length + JPEG bytes
                connection.write(struct.pack('<L', stream.tell()))
                connection.flush()
                stream.seek(0)
                connection.write(stream.read())
                connection.flush()
                stream.seek(0)
                stream.truncate()

                response = client_socket.recv(1024).decode().strip()
                if not response:
                    print('Server closed the connection')
                    break
                print('Received Response:', response)
                dist = avg_dist()
                print('\nDistance:', dist)
                if response.startswith('1'):
                    print('Object Found')
                    pivotleft(AVOID_TURN_DEG)
                    forward(AVOID_STEP_CM)
                    pivotright(AVOID_TURN_DEG)
                else:
                    if dist < WALL_DISTANCE_CM:
                        pivotleft(90)
                    forward(STEP_CM)

    except KeyboardInterrupt:
        print('\n-------->Interrupt detected<--------')
    finally:
        print('\nRuntime: ', time.time() - t1, ' seconds')
        print('\n-------->Cleaning up pins<--------')
        gameover()
        gpio.cleanup()
        try:
            connection.write(struct.pack('<L', 0))  # tell the server we are done
            connection.flush()
        except OSError:
            pass
        connection.close()
        client_socket.close()
        print('\n-------->Program End<--------')


if __name__ == '__main__':
    main()
