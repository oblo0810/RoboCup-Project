from config import IP, IP_3, PLAYER_TAG, PORT, SERVER_URL

import sys
import time
import io
import requests

# Python Image Library
from PIL import Image


from naoqi import ALProxy
from robot_vision.config import CONFIDENCE_NEEDED, STARTING
from robot_vision.joint_control.TicTacToeTapAgent import TicTacToeTapAgent

POSITION_MAP_VERTICAL = ["top", "middle", "bottom"]
POSITION_MAP_HORIZONTAL = ["left", "middle", "right"]


class TicTacToeRobot:
    def __init__(self, robot_ip=IP, port=PORT):
        self.board_recognize_history = []
        self.state_history = []  # holds only "true" states, meaning they have been verified
        self.confidence = 1  # Stores the amount of equivalent boards in a row
        self.game_state = (
            0  # 0 = game is running, 1 = Triangle won, -1 = circle won, 2 = draw
        )
        self.TapAgent = TicTacToeTapAgent(robot_ip=robot_ip, port=port)
        self.tts = ALProxy("ALTextToSpeech", IP, PORT)

    def calculate_confidence(self):
        if len(self.board_recognize_history) >= 2:
            if self.board_recognize_history[-2] == self.board_recognize_history[-1]:
                self.confidence += 1
                return self.confidence
        self.confidence = 1
        return self.confidence

    def myTurn(self):
        return len(self.state_history) % 2 == STARTING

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
            payload = {"player": PLAYER_TAG}

            response = requests.post(SERVER_URL, files=files, data=payload)

            if response.status_code == 200:
                result = response.json()
                best_move = result.get("best_move")
                board = result.get("board")
                game_state = result.get("game_state")
                self.board_recognize_history.append(board)
                print("Success!")
                if self.calculate_confidence() >= CONFIDENCE_NEEDED:
                    print("Best Move: ", best_move)
                    print("Board: ", board)
                    self.game_state = game_state

                    # if game_state == PLAYER_TAG:
                    #     print("I have won!")
                    #     self.tts.say("I have won, yay.")
                    # elif game_state == -PLAYER_TAG:
                    #     print("I have lost")
                    #     self.tts.say("I have lost, nooo.")
                    # elif game_state == 2:
                    #     print("It is a draw")
                    #     self.tts.say("The game ended in a draw.")

                    # Check if the board is in a new state and if so add it to the state history
                    if board not in self.state_history:
                        self.state_history.append(board)

                        if game_state == PLAYER_TAG:
                            print("I have won!")
                            self.tts.say("I have won, yay.")
                        elif game_state == -PLAYER_TAG:
                            print("I have lost")
                            self.tts.say("I have lost, nooo.")
                        elif game_state == 2:
                            print("It is a draw")
                            self.tts.say("The game ended in a draw.")

                        # Check if it is our turn and if so play
                        if self.myTurn():
                            print("Executing Move " + str(best_move))
                            self.tts.say(
                                "I will play my move at "
                                + POSITION_MAP_VERTICAL[best_move[0]]
                                + ", "
                                + POSITION_MAP_HORIZONTAL[best_move[1]]
                                + "."
                            )
                            row, col = best_move
                            self.TapAgent.request_tap(col, row)
                        else:
                            self.tts.say("It is your turn")
            else:
                print("Server Error:", response.status_code, response.text)
        except Exception as e:
            print("Request failed:", str(e))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        IP = sys.argv[1]
    naoBot = TicTacToeRobot()
    naoBot.classifyNaoImage(IP_2, PORT)
