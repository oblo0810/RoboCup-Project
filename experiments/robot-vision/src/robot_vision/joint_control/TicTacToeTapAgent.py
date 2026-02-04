# -*- coding: utf-8 -*-
import time
import argparse
import threading
from naoqi import ALProxy
from config import IP, PORT

LEFT_ARM_POS = {
    (0,0): [0.2041386365890503, 0.09105043113231659, 0.11771207302808762, -0.5698344707489014, -0.2986927628517151, -0.31930145621299744],
    (0,1): [0.20299765467643738, 0.09248818457126617, 0.07553768157958984, -0.631556510925293, -0.10494385659694672, -0.3046603202819824],
    (0,2): [0.19485905766487122, 0.08646523952484131, 0.039681605994701385, -0.6760601997375488, 0.066268190741539, -0.3384677469730377],

    (1,0): [0.20581312477588654, 0.027464978396892548, 0.1120717003941536, -0.7957606911659241, -0.13510805368423462, -0.39929887652397156],
    (1,1): [0.20465640723705292, 0.02715064212679863, 0.07650498300790787, -0.865068256855011, 0.022575372830033302, -0.3984445333480835],
    (1,2): [0.19719856977462769, 0.027359113097190857, 0.04004538059234619, -0.933786153793335, 0.19038374722003937, -0.4041813611984253],
}

RIGHT_ARM_POS = {
    (2,0): [0.2181089073419571, -0.08255031704902649, 0.10078802704811096, 1.4517080783843994, -0.026973046362400055, 0.08540880680084229],
    (2,1): [0.21302568912506104, -0.08221201598644257, 0.05329360067844391, 1.469445824623108, 0.19155634939670563, 0.08858839422464371],
    (2,2): [0.20546704530715942, -0.08188127726316452, 0.026963796466588974, 1.4831980466842651, 0.3167824149131775, 0.09308803826570511],
}


class TicTacToeTapAgent(object):
    def __init__(self, robot_ip=IP, port=PORT, space_name="TORSO",min_interval=0.8):
        self.robot_ip = robot_ip
        self.port = port
        self.motion = ALProxy("ALMotion", robot_ip, port)
        self.posture = ALProxy("ALRobotPosture", robot_ip, port) 

        space_name = (space_name or "TORSO").upper()
        if space_name == "WORLD":
            self.space = self.motion.FRAME_WORLD
        elif space_name == "ROBOT":
            self.space = self.motion.FRAME_ROBOT
        else:
            self.space = self.motion.FRAME_TORSO
        self.axis_mask = 63  
        # 3x3 memory: done[row][col]
        self.done = [[False, False, False],
                     [False, False, False],
                     [False, False, False]] 
        # blocking / safety
        self.lock = threading.Lock()
        self.min_interval = float(min_interval)
        self._last_move_ts = 0.0
        try:
            self.motion.wakeUp()
            self.motion.setStiffnesses("LArm", 1.0)
            self.motion.setStiffnesses("RArm", 1.0)
        except Exception as e:
            print("init stiffness failed: %s" % (e,))

    def shutdown(self):
        try:
            self.motion.setStiffnesses("LArm", 0.0)
            self.motion.setStiffnesses("RArm", 0.0)
        except Exception:
            pass

    def reset_board(self):
        for r in range(3):
            for c in range(3):
                self.done[r][c] = False
    
    def request_tap(self, col, row, speed=0.25, settle=0.4,hold_time = 1.0,return_speed=1):
        if col < 0 or col > 2 or row < 0 or row > 2:
            return False
        with self.lock:
            # already tapped -> ignore spam
            if self.done[row][col]:
                return False
            # rate limit (blocking)
            now = time.time()
            wait = (self._last_move_ts + self.min_interval) - now
            if wait > 0:
                time.sleep(wait)
            # execute + mark done
            self.move_to_cell(col, row, speed=speed, settle=settle)
            self.done[row][col] = True

            time.sleep(float(hold_time))
            self.move_to_rest(return_speed)
            self._last_move_ts = time.time()
            return True
        
    def move_to_cell(self, col, row, speed=0.25, settle=0.4):
        key = (int(col), int(row))

        if key in LEFT_ARM_POS:
            effector = "LArm"
            pose6d = LEFT_ARM_POS[key]
        elif key in RIGHT_ARM_POS:
            effector = "RArm"
            pose6d = RIGHT_ARM_POS[key]
        else:
            raise ValueError("No pose for cell (%d,%d)" % key)
        self.motion.setPositions(effector, self.space, [pose6d], float(speed), self.axis_mask)
        time.sleep(float(settle))
    
    def move_to_rest(self, speed=0.3):
        self.posture.goToPosture("Sit", speed)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ip", type=str, default=IP)
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--space", type=str, default="TORSO")  # MUST match your getPosition frame
    args = parser.parse_args()

    agent = TicTacToeTapAgent(robot_ip=args.ip, port=args.port, space_name=args.space)
    try:
         # Use request_tap instead of move_to_cell:
        agent.request_tap(0, 0)
        agent.request_tap(1, 2)
        agent.request_tap(2, 1)
        # spam: will be ignored because already done
        for _ in range(50):
            ok = agent.request_tap(0, 0)
            # ok will be False
    finally:
        agent.shutdown()