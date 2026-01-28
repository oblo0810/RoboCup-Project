from flask import Flask, jsonify, request
from PIL import Image

from visionttt.board_finder.model import get_board_from_image
from visionttt.tocfish.solver import get_move_from_board, get_game_state_from_board

app = Flask(__name__)


@app.route("/best_move", methods=["POST"])
def best_move_endpoint():
    if "image" not in request.files:
        return jsonify({"status": "error", "message": "No image part"}), 400

    file = request.files["image"]
    player = int(request.form.get("player", 1))  # Defaults to 'X'

    print("Image received.")

    try:
        img = Image.open(file.stream).convert("RGB")
        print("image opened")

        board = get_board_from_image(img, model_path="model/shape_cnn.pth")
        print("Image preprocessed.")
        best_move = get_move_from_board(board, player=player)
        print("Image processed, sending back.")
        game_state = get_game_state_from_board(board)

        return jsonify(
            {
                "status": "success",
                "best_move": best_move,
                "board": board,
                "game_state": game_state,
            }
        )
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


def run_server(host="127.0.0.1", port=5000, debug=False):
    app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":
    app.run(debug=True)
