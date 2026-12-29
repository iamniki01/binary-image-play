python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install opencv-python mediapipe numpy

python binary.py /home/nikhil/projects/binary-portrait/_test_imgs/Screenshot 2026-06-30 111202.png