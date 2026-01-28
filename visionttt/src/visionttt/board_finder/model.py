from pathlib import Path

import cv2
import imutils
import numpy as np
from PIL import Image
from skimage.segmentation import clear_border

from visionttt.board_finder.transforms import four_point_transform
from visionttt.board_finder.utils import get_cell_coordinates, show_image_in_window
from visionttt.shape_recogniser.model import classify_image

SHAPE_TRANSLATION = [-1, 0, 1]  # Circle, Empty, Triangle


def find_board(image, debug=False):
    # convert the image to grayscale and blur it slightly
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (7, 7), 3)

    # apply adaptive thresholding and then invert the threshold map
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )
    thresh = cv2.bitwise_not(thresh)

    # check to see if we are visualizing each step of the image
    # processing pipeline (in this case, thresholding)
    if debug:
        show_image_in_window(thresh)

    # find countours
    cnts = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = imutils.grab_contours(cnts)
    cnts = sorted(cnts, key=cv2.contourArea, reverse=True)
    # initialize a contour that corresponds to the puzzle outline
    boardCnt = None
    # loop over the contours
    for c in cnts:
        # approximate the contour
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        # if our approximated contour has four points, then we can
        # assume we have found the outline of the puzzle
        if len(approx) == 4:
            boardCnt = approx
            break

    # if the puzzle contour is empty then our script could not find
    # the outline of the Sudoku puzzle so raise an error
    if boardCnt is None:
        raise Exception(
            (
                "Could not find Sudoku puzzle outline. "
                "Try debugging your thresholding and contour steps."
            )
        )
    # check to see if we are visualizing the outline of the detected
    # Sudoku puzzle
    if debug:
        # draw the contour of the puzzle on the image and then display
        # it to our screen for visualization/debugging purposes
        output = image.copy()
        cv2.drawContours(output, [boardCnt], -1, (0, 255, 0), 2)
        show_image_in_window(output)

        # apply a four point perspective transform to both the original
    # image and grayscale image to obtain a top-down bird's eye view
    # of the puzzle
    board = four_point_transform(image, boardCnt.reshape(4, 2))
    warped = four_point_transform(gray, boardCnt.reshape(4, 2))
    # check to see if we are visualizing the perspective transform
    if debug:
        # show the output warped image (again, for debugging purposes)
        show_image_in_window(warped)
    # return a 2-tuple of puzzle in both RGB and grayscale
    return (board, warped)


def extract_digit(cell, debug=False):
    # apply automatic thresholding to the cell and then clear any
    # connected borders that touch the border of the cell
    thresh = cv2.threshold(cell, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
    thresh = clear_border(thresh)
    # check to see if we are visualizing the cell thresholding step
    if debug:
        show_image_in_window(thresh)

    # find contours in the thresholded cell
    cnts = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = imutils.grab_contours(cnts)
    # if no contours were found than this is an empty cell
    if len(cnts) == 0:
        return None
    # otherwise, find the largest contour in the cell and create a
    # mask for the contour
    c = max(cnts, key=cv2.contourArea)
    mask = np.zeros(thresh.shape, dtype="uint8")
    cv2.drawContours(mask, [c], -1, 255, -1)

    # compute the percentage of masked pixels relative to the total
    # area of the image
    (h, w) = thresh.shape
    percentFilled = cv2.countNonZero(mask) / float(w * h)
    # if less than 3% of the mask is filled then we are looking at
    # noise and can safely ignore the contour
    if percentFilled < 0.03:
        return None
    # apply the mask to the thresholded cell
    digit = cv2.bitwise_and(thresh, thresh, mask=mask)
    # check to see if we should visualize the masking step
    if debug:
        show_image_in_window(digit)
    # return the digit to the calling function
    return digit


def get_board_from_image(
    img: Path | str | Image.Image,
    debug: bool = False,
    model_path: Path | str = "model/shape_cnn.pth",
) -> list[list[int]]:
    # 1. Handle PIL Image or Path input
    if isinstance(img, Image.Image):
        # Convert PIL (RGB) to OpenCV (BGR)
        image = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    else:
        # Load from path
        image = cv2.imread(str(img))
        if image is None:
            raise FileNotFoundError(f"Could not load image at {img}")

    board = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    _, processed_board = find_board(image, debug=debug)
    cell_coordinates = get_cell_coordinates(processed_board)
    for i, _ in enumerate(board):
        for j, _ in enumerate(board[0]):
            startX, startY, endX, endY = cell_coordinates[i][j]
            cell = processed_board[startY:endY, startX:endX]

            digit = extract_digit(cell, debug=debug)

            if digit is not None:
                color_converted = cv2.cvtColor(digit, cv2.COLOR_BGR2RGB)

                if debug:
                    show_image_in_window(color_converted)

                pil_img = Image.fromarray(color_converted)
                shape = classify_image(pil_img, model_path=model_path)
                board[i][j] = SHAPE_TRANSLATION[shape]

    return board
