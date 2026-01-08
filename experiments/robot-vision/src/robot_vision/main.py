from naoqi import ALProxy
from config import IP, PORT

print("hello World")

tts = ALProxy("ALTextToSpeech", IP, PORT)
tts.say("Hello World")
