""" Live obstacle detection on a webcam or video file (no robot needed).

Usage:
    python webcam_demo.py                       # default webcam
    python webcam_demo.py --source 1            # another camera
    python webcam_demo.py --source clip.mp4     # a video file
Press q to quit.
"""

import argparse
import os

import cv2

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DEFAULT_WEIGHTS = os.path.join(REPO_ROOT, 'DataSets', 'best.pt')


def main() -> None:
    parser = argparse.ArgumentParser(description='Run the obstacle detector on a webcam or video')
    parser.add_argument('--weights', default=DEFAULT_WEIGHTS, help='YOLOv8 .pt weights (default: DataSets/best.pt)')
    parser.add_argument('--source', default='0', help='camera index or video file (default: 0)')
    parser.add_argument('--conf', type=float, default=0.5, help='confidence threshold (default: 0.5)')
    args = parser.parse_args()

    from ultralytics import YOLO
    model = YOLO(args.weights)
    print('Classes:', ', '.join(model.names.values()))

    source = int(args.source) if args.source.isdigit() else args.source
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise SystemExit(f'Could not open video source {args.source!r}')

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            result = model.predict(frame, conf=args.conf, verbose=False)[0]
            cv2.imshow('Obstacle detection (press q to quit)', result.plot())
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
