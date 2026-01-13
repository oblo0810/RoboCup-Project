import requests # Ensure this is installed: pip install requests
import json

# Configuration
SERVER_URL = "http://127.0.0.1:5000/best_move"
IMAGE_PATH = "/home/oleboelling/Documents/Programming/visionttt/notebooks/test_images/board_simple.jpg"  # The PNG file already on your device
PLAYER_ID = 1                # 1 for X, 2 for O (usually)

def test_vision_request():
    print "--- Testing Connection to Python 3.14 Server ---"
    
    try:
        # Open the local file in binary mode
        with open(IMAGE_PATH, 'rb') as f:
            # Prepare the payload
            # 'image' matches the key in: if "image" not in request.files
            files = {'image': (IMAGE_PATH, f, 'image/png')}
            data = {'player': PLAYER_ID}

            print "Sending " + IMAGE_PATH + " to server..."
            response = requests.post(SERVER_URL, files=files, data=data)

        # Check response
        if response.status_code == 200:
            result = response.json()
            print "\nSuccess!"
            print "Status:    ", result.get("status")
            print "Best Move: ", result.get("best_move")
            print "Board:     ", result.get("board")
        else:
            print "\nServer returned error code:", response.status_code
            print "Message:", response.text

    except IOError:
        print "Error: Could not find file " + IMAGE_PATH
    except requests.exceptions.ConnectionError:
        print "Error: Could not connect to server. Is your Flask app running?"
    except Exception as e:
        print "An unexpected error occurred:", str(e)

if __name__ == "__main__":
    test_vision_request()
