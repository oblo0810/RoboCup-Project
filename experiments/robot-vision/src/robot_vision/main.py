# from naoqi import ALProxy
from config import IP, PORT, IP_2, IP_3, NAO_LOCAL
#
# print("hello World")
#
# tts = ALProxy("ALTextToSpeech", IP, PORT)
# tts.say("Hello World")

import sys
import time

# Python Image Library
from PIL import Image


from naoqi import ALProxy
from robot_vision.tic_tac_toe import TicTacToeRobot


def showNaoImage(IP, PORT):
    """
    First get an image from Nao, then show it on the screen with PIL.
    """

    camProxy = ALProxy("ALVideoDevice", IP, PORT)
    resolution = 2  # VGA
    colorSpace = 11  # RGB

    videoClient = camProxy.subscribe("python_client", resolution, colorSpace, 5)

    t0 = time.time()

    # Get a camera image.
    # image[6] contains the image data passed as an array of ASCII chars.
    naoImage = camProxy.getImageRemote(videoClient)

    t1 = time.time()

    # Time the image transfer.
    print("acquisition delay ", t1 - t0)

    camProxy.unsubscribe(videoClient)

    # Now we work with the image returned and save it as a PNG  using ImageDraw
    # package.

    # Get the image size and pixel array.
    imageWidth = naoImage[0]
    imageHeight = naoImage[1]
    array = naoImage[6]

    # Create a PIL Image from our pixel array.
    im = Image.frombytes("RGB", (imageWidth, imageHeight), array)
    # Save the image.
    im.save("camImage.png", "PNG")

    im.show()


if __name__ == "__main__":
    # Read IP address from first argument if any.
    if len(sys.argv) > 1:
        IP = sys.argv[1]

    ip = NAO_LOCAL
    port = PORT

    naoBot = TicTacToeRobot(ip, port)
    try:
        while True:
            # time.sleep(1) # We probably dont need this delay as getting the image already has a 2-3 second delay in itself
            naoImage = showNaoImage(ip, port)
            naoBot.classifyNaoImage(ip, port)
            if naoBot.game_state != 0:
                # for when the game is draw, or won by either player
                naoBot.TapAgent.shutdown()
                break
    except KeyboardInterrupt:
        naoBot.TapAgent.shutdown()
