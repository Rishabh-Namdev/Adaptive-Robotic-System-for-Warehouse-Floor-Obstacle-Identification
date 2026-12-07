""" Download the dataset from Roboflow and train a YOLOv8 detector.

Your Roboflow API key is read from the ROBOFLOW_API_KEY environment variable
(never hard-code it in the code).

Usage:
    export ROBOFLOW_API_KEY=your_key            # Windows: set ROBOFLOW_API_KEY=your_key
    python train.py                             # YOLOv8s, 100 epochs, 640 px
    python train.py --model yolov8l.pt --epochs 50
"""

import argparse
import os


def main() -> None:
    parser = argparse.ArgumentParser(description='Train the warehouse obstacle detector')
    parser.add_argument('--workspace', default='xyz-rtzwg', help='Roboflow workspace')
    parser.add_argument('--project', default='main2', help='Roboflow project')
    parser.add_argument('--version', type=int, default=1, help='Roboflow dataset version')
    parser.add_argument('--model', default='yolov8s.pt', help='starting YOLOv8 weights (default: yolov8s.pt)')
    parser.add_argument('--epochs', type=int, default=100)
    parser.add_argument('--imgsz', type=int, default=640)
    args = parser.parse_args()

    api_key = os.environ.get('ROBOFLOW_API_KEY')
    if not api_key:
        raise SystemExit('Set the ROBOFLOW_API_KEY environment variable first '
                         '(get a key at https://app.roboflow.com/settings/api).')

    from roboflow import Roboflow
    from ultralytics import YOLO

    project = Roboflow(api_key=api_key).workspace(args.workspace).project(args.project)
    dataset = project.version(args.version).download('yolov8')

    model = YOLO(args.model)
    model.train(data=os.path.join(dataset.location, 'data.yaml'), epochs=args.epochs, imgsz=args.imgsz)
    print('Done. Best weights: runs/detect/train*/weights/best.pt')


if __name__ == '__main__':
    main()
