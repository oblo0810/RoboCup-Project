from config import IP, IP_2, PORT, SERVER_URL

import sys
import time
import io
import requests

# Python Image Library
from PIL import Image


from naoqi import ALProxy

def classifyNaoImage(IP, PORT):
  """
  First get an image from Nao, then show it on the screen with PIL.
  """

  camProxy = ALProxy("ALVideoDevice", IP, PORT)
  resolution = 2    # VGA
  colorSpace = 11   # RGB

  videoClient = camProxy.subscribe("python_client", resolution, colorSpace, 5)

  t0 = time.time()

  # Get a camera image.
  # image[6] contains the image data passed as an array of ASCII chars.
  naoImage = camProxy.getImageRemote(videoClient)

  if naoImage is None: 
    print "Failed to capture Image from Nao."
    return

  t1 = time.time()

  # Time the image transfer.
  print "acquisition delay ", t1 - t0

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
  

  im.save(byte_io, format='PNG')
  byte_io.seek(0)

  try: 
    print "Sending Image to Vision Server"
    files = {'image': ('cam_capture.png', byte_io, 'image/png')}
    payload = {'player': 1}

    response = requests.post(SERVER_URL, files=files, data=payload)

    if response.status_code == 200:
      result = response.json()
      print "Success!"
      print "Best Move: ", result.get("best_move")
      print "Board: ", result.get("board")
    else:
      print "Server Error:", response.status_code, response.text
  except Exception as e:
    print "Request failed:", str(e)

if __name__ == '__main__':
  if len(sys.argv) > 1:
    IP = sys.argv[1]
  classifyNaoImage(IP_2, PORT)

