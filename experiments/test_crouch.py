import naoqi
import time

HEAD_PITCH = 0.38345813751220703

robot_ip = "192.168.1.118"
port = 9559

motion = naoqi.ALProxy("ALMotion", robot_ip, port)
posture = naoqi.ALProxy("ALRobotPosture", robot_ip, port)


posture.goToPosture("Crouch", 0.3)

motion.setStiffnesses("Body", 1.0)

motion.setStiffnesses("LArm", 0.0)
motion.setStiffnesses("RArm", 0.0)

motion.setStiffnesses("Head", 1.0)
motion.setAngles("HeadPitch", [HEAD_PITCH], 0.25)

print(motion.getStiffnesses("Head"))

while True:
    raw_input("Press Enter ...")
    print("LArm: " + str(motion.getPosition("LArm", 0, True)))
    print("RArm: " + str(motion.getPosition("RArm", 0, True)))
    print("HeadPitch Position:")
    print(motion.getAngles("HeadPitch", True))
