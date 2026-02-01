from config import IP, IP_2, PORT, SERVER_URL

import sys
import time
import io
import requests

# Python Image Library
from PIL import Image


from naoqi import ALProxy
from robot_vision.config import CONFIDENCE_NEEDED
from robot_vision.joint_control.TicTacToeTapAgent import TicTacToeTapAgent

class TicTacToeRobot:
    def __init__(self):
        self.board_history = []
        # Stores the amount of boards in a row that have been the same.
        self.confidence = 1

    def calculate_confidence(self):
        if len(self.board_history) >= 2:
            if self.board_history[-2] == self.board_history[-1]:
                self.confidence += 1
                return self.confidence
        self.confidence = 1
        return self.confidence

    def classifyNaoImage(self, IP, PORT):
        """
        Gets an image from NAO and sends it to the server for classification
        """

        camProxy = ALProxy("ALVideoDevice", IP, PORT)
        resolution = 2  # VGA
        colorSpace = 11  # RGB

        videoClient = camProxy.subscribe("python_client", resolution, colorSpace, 5)

        t0 = time.time()

        # Get a camera image.
        # image[6] contains the image data passed as an array of ASCII chars.
        naoImage = camProxy.getImageRemote(videoClient)

        if naoImage is None:
            print("Failed to capture Image from Nao.")
            return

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
        byte_io = io.BytesIO()

        im.save(byte_io, format="PNG")
        byte_io.seek(0)

        try:
            print("Sending Image to Vision Server")
            files = {"image": ("cam_capture.png", byte_io, "image/png")}
            payload = {"player": 1}

            response = requests.post(SERVER_URL, files=files, data=payload)

            if response.status_code == 200:
                result = response.json()
                best_move = result.get("best_move")
                board = result.get("board")
                self.board_history.append(board)
                print("Success!")
                if self.calculate_confidence() >= CONFIDENCE_NEEDED:
                    row, col = best_move
                    print("Executing move:", row, col)
                    if self.tap.state != "playing":
                        self.tap.enqueue_tap(row, col)

                    self.confidence = 1
                    self.board_history.clear()
            else:
                print("Server Error:", response.status_code, response.text)
        except Exception as e:
            print("Request failed:", str(e))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        IP = sys.argv[1]
    naoBot = TicTacToeRobot()
    naoBot.classifyNaoImage(IP_2, PORT)

    tap = TicTacToeTapAgent(robot_ip=IP, port=PORT)
    tap.start()
