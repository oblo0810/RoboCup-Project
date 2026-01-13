#!/usr/bin/fish

# 1. Add the Naoqi SDK path
set -gx PYTHONPATH $PYTHONPATH ~/Documents/Studium/RoboCup/hands_on_nao/pynaoqi/pynaoqi-python2.7-2.1.2.17-linux64/

# 2. Add your local 'src' directory to the path
# This allows you to 'import robot_vision' from anywhere
set -gx PYTHONPATH $PYTHONPATH (pwd)/src

# 3. Run the module (referencing it by the package name, not the src folder)
python -m robot_vision.server_test
