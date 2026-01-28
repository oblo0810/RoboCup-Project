#!/bin/bash

# 1. Add the Naoqi SDK path
export PYTHONPATH="${PYTHONPATH}:~/add/your/path/hands_on_nao/pynaoqi/pynaoqi-python2.7-2.1.2.17-linux64/"

# 2. Add your local 'src' directory to the path
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"

# 3. Run the module
python -m robot_vision.main
