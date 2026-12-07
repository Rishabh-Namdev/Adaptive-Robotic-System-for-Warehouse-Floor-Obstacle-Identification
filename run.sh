#!/usr/bin/env bash
# One-command launcher (macOS / Linux / Raspberry Pi).
#   Laptop:  bash run.sh webcam [source]   live detection on a webcam or video file
#            bash run.sh server            detection server for the robot (port 8000)
#            bash run.sh train             download dataset + train (needs ROBOFLOW_API_KEY)
#   Pi:      bash run.sh robot <laptop-ip> start the robot (run the server first)
set -e
cd "$(dirname "$0")"
PY=python3
command -v $PY >/dev/null 2>&1 || PY=python

setup() {  # $1 = requirements file
  if [ ! -d .venv ]; then
    echo ">> Creating virtual environment in .venv"
    $PY -m venv --system-site-packages .venv
  fi
  # shellcheck disable=SC1091
  source .venv/bin/activate
  if [ ! -f ".venv/.installed-$(basename "$1")" ]; then
    echo ">> Installing $1 (first run only)"
    pip install --upgrade pip
    pip install -r "$1"
    touch ".venv/.installed-$(basename "$1")"
  fi
}

case "${1:-help}" in
  webcam) setup requirements.txt; python Codes/laptop/webcam_demo.py --source "${2:-0}" ;;
  server) setup requirements.txt; python Codes/laptop/detection_server.py ;;
  train)  setup requirements.txt; python Codes/laptop/train.py ;;
  robot)
    [ -z "$2" ] && { echo "Usage: bash run.sh robot <laptop-ip> [port]"; exit 1; }
    setup Codes/PI/requirements-pi.txt
    cd Codes/PI && python Stream_Obstacle_Avoidance.py "$2" "${3:-8000}" ;;
  *) sed -n '2,6p' "$0" | sed 's/^# \{0,1\}//' ;;
esac
