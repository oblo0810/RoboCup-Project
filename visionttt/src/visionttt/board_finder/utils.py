import cv2
import numpy as np


def show_image_in_window(image):
    # Create a named window with the WINDOW_NORMAL flag
    cv2.namedWindow("Resizable Window", cv2.WINDOW_NORMAL)

    # Resize the window to a specific size (Width, Height)
    # This does NOT change the underlying image data
    cv2.resizeWindow("Resizable Window", 800, 600)

    cv2.imshow("Resizable Window", image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def get_cell_coordinates(board, debug=False) -> np.array:
    stepX = board.shape[1] // 3
    stepY = board.shape[0] // 3

    cell_coordinates = []

    for y in range(0, 3):
        row = []
        for x in range(0, 3):
            startX = x * stepX
            startY = y * stepY
            endX = (x + 1) * stepX
            endY = (y + 1) * stepY
            # add the (x, y)-coordinates to our cell locations list
            row.append((startX, startY, endX, endY))
        cell_coordinates.append(row)

    return cell_coordinates
