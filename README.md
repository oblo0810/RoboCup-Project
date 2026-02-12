# Project Setup

## Dependencies

- `uv`
- python2.7
- The robot script needs `Pillow` and `requests` to be installed into python2.7

## VisionTTT Server Setup

- The Tic Tac Toe server is in [visionttt](/visionttt/)

1. run `uv sync`
2. run `uv run visionttt server`

## Robot Script Setup

- The robot script lies in [experiments/robot_vision](experiments/robot-vision)
- There is a setup script for both `bash` and `fish` shell in there. Adapt these scripts to your setup to run the robot.
- You can adjust the IP address of the robot in [main.py](/experiments/robot-vision/src/robot_vision/main.py)

# Project Architecture
![flowchart of project architecture](/presentation/flowchart.png)

# Live Presentation
![video](live_presentation.mp4)