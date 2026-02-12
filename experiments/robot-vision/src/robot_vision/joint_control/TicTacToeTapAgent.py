# -*- coding: utf-8 -*-
import time
import argparse
from naoqi import ALProxy
from robot_vision.config import IP, PORT

HEAD_POS = [
    0.0,
    0.0,
    0.1264999955892563,
    0.0,
    0.4340800940990448,
    0.0014920234680175781,
]

HEAD_PITCH = 0.38345813751220703

LEFT_ARM_POS = {
    (0, 0): [
        0.16285115480422974,
        0.10710842162370682,
        0.11743111848831177,
        -0.4685158133506775,
        -0.39434295892715454,
        -0.548701822757721,
    ],
    (0, 1): [
        0.16285115480422974,
        0.09013896435499191,
        0.07509794679284096,
        -1.360077977180481,
        -0.2128266543149948,
        -0.17092542350292206,
    ],
    (0, 2): [
        0.16285115480422974,
        0.1000022143125534,
        0.04133948754519224,
        -1.4419523477554321,
        0.011745679192245007,
        -0.07911558449268341,
    ],
    (1, 0): [
        0.16285115480422974,
        0.0423878210783005,
        0.11743111848831177,
        -1.5767700672149658,
        -0.30348220467567444,
        -0.3426951467990875,
    ],
    (1, 1): [
        0.16285115480422974,
        0.0423878210783005,
        0.07509794679284096,
        -1.5332151651382446,
        -0.14371047914028168,
        -0.4212805926799774,
    ],
    (1, 2): [
        0.16285115480422974,
        0.0303878210783005,
        0.04133948754519224,
        -1.7011048793792725,
        0.04948057979345322,
        -0.3181048631668091,
    ],
}

LEFT_ARM_REST = [
    0.09375444054603577,
    0.06461293995380402,
    -0.05523936450481415,
    -1.2897456884384155,
    0.48405367136001587,
    -0.5994700789451599,
]

# # RIGHT ARM
# r_pos20 = [0.2181089073419571, -0.08255031704902649, 0.11578802704811096, 1.4517080783843994, -0.026973046362400055, 0.08540880680084229]
# r_pos21 = [0.21302568912506104, -0.08221201598644257, 0.07429360067844391, 1.469445824623108, 0.19155634939670563, 0.08858839422464371]
# r_pos22 = [0.20546704530715942, -0.08188127726316452, 0.040963796466588974, 1.4831980466842651, 0.3167824149131775, 0.09308803826570511]

RIGHT_ARM_REST = [
    0.0987197756767273,
    -0.0636696070432663,
    -0.051692668348550797,
    1.2740623950958252,
    0.45198938250541687,
    0.5941820740699768,
]

RIGHT_ARM_POS = {
    (2, 0): [
        0.17285115480422974,
        -0.09217999339103699,
        0.11743111848831177,
        1.0801926851272583,
        -0.24046874046325684,
        0.32423290610313416,
    ],
    (2, 1): [
        0.17285115480422974,
        -0.09217999339103699,
        0.0809794679284096,
        0.8169865608215332,
        -0.19923287630081177,
        0.45443761348724365,
    ],
    (2, 2): [
        0.17285115480422974,
        -0.09217999339103699,
        0.05133948754519224,
        1.239006757736206,
        0.10417884588241577,
        0.3059532940387726,
    ],
}


class TicTacToeTapAgent(object):
    def __init__(self, robot_ip=IP, port=PORT, space_name="TORSO", min_interval=1.0):
        self.robot_ip = robot_ip
        self.port = port
        self.motion = ALProxy("ALMotion", robot_ip, port)
        self.posture = ALProxy("ALRobotPosture", robot_ip, port)
        self.volume = ALProxy("ALAudioDevice", robot_ip, port)

        self.posture.goToPosture("Crouch", 0.3)
        self.volume.setOutputVolume(70)

        space_name = (space_name or "TORSO").upper()
        if space_name == "WORLD":
            self.space = self.motion.FRAME_WORLD
        elif space_name == "ROBOT":
            self.space = self.motion.FRAME_ROBOT
        else:
            self.space = self.motion.FRAME_TORSO
        self.axis_mask = 63
        self.min_interval = float(min_interval)
        self._last_move_ts = 0.0
        try:
            self.motion.wakeUp()
            self.motion.setStiffnesses("LArm", 1.0)
            self.motion.setStiffnesses("RArm", 1.0)
            self.motion.setStiffnesses("Head", 1.0)
            self.motion.setAngles("HeadPitch", [HEAD_PITCH], 0.25)
        except Exception as e:
            print("init stiffness failed: %s" % (e,))

    def shutdown(self):
        try:
            self.motion.rest()
        except Exception:
            pass

    def request_tap(
        self, col, row, speed=0.25, settle=0.4, hold_time=5.0, return_speed=0.5
    ):
        # print("HeadPitch Position:")
        # print(self.motion.getAngles("HeadPitch", True))
        now = time.time()
        wait = (self._last_move_ts + self.min_interval) - now
        if wait > 0:
            time.sleep(wait)
        self.move_to_cell(col, row, speed=speed, settle=settle, tap=False)
        time.sleep(float(hold_time))
        self.move_to_cell(col, row, speed=speed, settle=settle, tap=True)
        time.sleep(float(hold_time))
        self.move_to_rest(return_speed)
        self._last_move_ts = time.time()
        return True

    def move_to_cell(self, col, row, speed=0.25, settle=0.4, tap=True):
        key = (int(col), int(row))
        if key in LEFT_ARM_POS:
            effector = "LArm"
            pose6d = LEFT_ARM_POS[key]
        elif key in RIGHT_ARM_POS:
            effector = "RArm"
            pose6d = RIGHT_ARM_POS[key]
        else:
            raise ValueError("No pose for cell (%d,%d)" % key)
        poseList = list(pose6d)
        if tap == False:
            poseList[0] -= 0.025
        self.motion.setPositions(effector, 0, poseList, float(speed), 7)
        time.sleep(float(settle))

    def move_to_rest(self, speed=0.3):
        self.motion.setPositions("LArm", 0, [LEFT_ARM_REST], float(speed), 7)
        self.motion.setPositions("RArm", 0, [RIGHT_ARM_REST], float(speed), 7)
        self.posture.goToPosture("Crouch", speed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ip", type=str, default=IP)
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--space", type=str, default="TORSO")
    args = parser.parse_args()
    agent = TicTacToeTapAgent(robot_ip=args.ip, port=args.port, space_name=args.space)
    try:
        agent.request_tap(0, 0)
        agent.request_tap(1, 2)
        agent.request_tap(2, 1)
        for _ in range(50):
            ok = agent.request_tap(0, 0)
    finally:
        agent.shutdown()
