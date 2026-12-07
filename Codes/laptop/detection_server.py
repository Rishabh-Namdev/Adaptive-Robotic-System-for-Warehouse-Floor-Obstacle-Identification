""" Obstacle-detection server (runs on the laptop / GPU machine).

The Raspberry Pi robot streams JPEG frames over TCP. For every frame this server
runs the YOLOv8 model and replies with a single character:

    '1'  an obstacle was detected (confidence >= --conf)
    '0'  path is clear

Wire protocol (same as Codes/PI/Stream_Obstacle_Avoidance.py):
    client -> server: 4-byte little-endian length, then that many bytes of JPEG
    server -> client: b'1' or b'0'
A length of 0 means the client is done.

Usage:
    python detection_server.py                              # defaults below
    python detection_server.py --weights ../../DataSets/best.pt --port 8000 --conf 0.6
    python detection_server.py --no-show                    # headless (no preview window)
"""

import argparse
import io
import os
import socket
import struct

import cv2
import numpy as np
from PIL import Image

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DEFAULT_WEIGHTS = os.path.join(REPO_ROOT, 'DataSets', 'best.pt')
HEADER = struct.Struct('<L')


def recv_exact(conn, n: int) -> bytes:
    """ Reads exactly n bytes from a file-like socket stream (b'' if the client disconnected) """
    data = conn.read(n)
    if data is None or len(data) < n:
        return b''
    return data


def detect(model, frame_bgr: np.ndarray, conf: float):
    """ Runs YOLO on one frame.

    Returns:
        (obstacle_found, annotated_frame, labels) where labels is a list of 'name 0.87' strings
    """
    result = model.predict(frame_bgr, conf=conf, verbose=False)[0]
    labels = [f'{result.names[int(c)]} {float(p):.2f}'
              for c, p in zip(result.boxes.cls, result.boxes.conf)]
    return len(labels) > 0, result.plot(), labels


def serve(model, host: str, port: int, conf: float, show: bool) -> None:
    """ Accepts one robot connection and answers every frame until it disconnects """
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((host, port))
    server_socket.listen(1)
    print(f'Listening on {host}:{port} - start the robot script now')

    client_socket, client_address = server_socket.accept()
    print('Robot connected from', client_address)
    connection = client_socket.makefile('rb')
    frames = 0
    try:
        while True:
            header = recv_exact(connection, HEADER.size)
            if not header:
                break
            (image_len,) = HEADER.unpack(header)
            if image_len == 0:
                break
            payload = recv_exact(connection, image_len)
            if not payload:
                break

            image = Image.open(io.BytesIO(payload)).convert('RGB')
            frame = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            found, annotated, labels = detect(model, frame, conf)

            client_socket.sendall(b'1' if found else b'0')
            frames += 1
            print(f'frame {frames}: ' + (', '.join(labels) if found else 'clear'))

            if show:
                cv2.imshow('Robot camera (press q to stop)', annotated)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    except (ConnectionResetError, BrokenPipeError):
        print('Robot disconnected')
    except KeyboardInterrupt:
        print('Stopped by user')
    finally:
        connection.close()
        client_socket.close()
        server_socket.close()
        if show:
            cv2.destroyAllWindows()
        print(f'Processed {frames} frames')


def main() -> None:
    parser = argparse.ArgumentParser(description='YOLOv8 obstacle-detection server for the Pi robot')
    parser.add_argument('--weights', default=DEFAULT_WEIGHTS, help='YOLOv8 .pt weights (default: DataSets/best.pt)')
    parser.add_argument('--host', default='0.0.0.0', help='interface to listen on (default: all)')
    parser.add_argument('--port', type=int, default=8000, help='TCP port (default: 8000)')
    parser.add_argument('--conf', type=float, default=0.6, help='confidence threshold (default: 0.6)')
    parser.add_argument('--no-show', action='store_true', help='do not open a preview window')
    args = parser.parse_args()

    from ultralytics import YOLO  # imported here so --help works without it installed
    model = YOLO(args.weights)
    print('Model loaded. Classes:', ', '.join(model.names.values()))
    serve(model, args.host, args.port, args.conf, show=not args.no_show)


if __name__ == '__main__':
    main()
