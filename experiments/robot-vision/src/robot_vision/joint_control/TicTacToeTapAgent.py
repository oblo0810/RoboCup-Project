import os, json, sys, time, argparse, threading
from naoqi import ALProxy
from config import IP, PORT

BASE_DIR = os.path.dirname(__file__)
POSE_DIR = os.path.join(BASE_DIR, "pose")

class TicTacToeTapAgent(object):
    def __init__(self, robot_ip=IP, port=PORT):
        self.robot_ip = robot_ip
        self.port = port
        self.motion = ALProxy("ALMotion", robot_ip, port)

        try:
            self.motion.setStiffnesses("LArm", 1.0)
            self.motion.setStiffnesses("RArm", 1.0)
        except Exception as e:
            print("setStiffnesses failed:", e)

        self.state = "idle"
        self.queue = []
        self.lock = threading.Lock()

    # Background start
    def start(self):
        t = threading.Thread(target=self.run, daemon=True)
        t.start()
        return t
    # Pose loading
    def load_pose(self, filename):
        path = os.path.join(POSE_DIR, filename)
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    # enqueue a tap
    def enqueue_tap(self, row, col):
        with self.lock:
            if self.state == "playing":
                self.queue.clear()

            if col in (0, 1):  # LEFT-arm
                cell_pose = self.load_pose(f"L_cell_{row}_{col}.json")
            else:              # RIGHT-arm
                cell_pose = self.load_pose(f"R_cell_{row}_{col}.json")

            self.queue.extend([
                self.load_pose("home.json"),
                cell_pose,
                self.load_pose("home.json"),
            ])

            self.state = "playing"

    # Motion execution
    def play_pose_clip(self, pose_dict):
        duration = float(pose_dict.get("duration", 0.5))
        joints = pose_dict.get("joints", {})

        if not joints:
            time.sleep(duration)
            return

        names = sorted(joints.keys())
        angles = [float(joints[n]) for n in names]

        self.motion.setStiffnesses(names, 1.0)
        self.motion.angleInterpolation(names, angles, duration, True)
        self.motion.setStiffnesses(names, 0.0)

    # Main loop
    def run(self, poll_interval=0.1):
        try:
            while True:
                pose = None
                with self.lock:
                    if self.state == "playing":
                        if self.queue:
                            pose = self.queue.pop(0)
                        else:
                            self.state = "idle"

                if pose is not None:
                    self.play_pose_clip(pose)

                time.sleep(poll_interval)

        except KeyboardInterrupt:
            print("Stopping TapAgent...")
        finally:
            try:
                self.motion.setStiffnesses("LArm", 0.0)
                self.motion.setStiffnesses("RArm", 0.0)
            except Exception:
                pass
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ip", type=str, default=IP)
    parser.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args()

    agent = TicTacToeTapAgent(robot_ip=args.ip, port=args.port)
    agent.run()
