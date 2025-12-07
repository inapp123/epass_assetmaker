import cv2
import numpy as np
from config import *
import shutil
import os

import logging
logger = logging.getLogger(__name__)


def make_chessboard_img(width,height):
    img = np.zeros((height, width, 4), dtype=np.float64)
    for y in range(height):
        for x in range(width):
            if x // 10 % 2 ^ y // 10 % 2 == 0:
                img[y, x] = [127, 127, 127, 255]
            else:
                img[y, x] = [0, 0, 0, 255]
    return img


def preview_and_make_overlay(overlay_path):
    bg = make_chessboard_img(OPERATOR_INFO_WIDTH, OPERATOR_INFO_HEIGHT)
    fn,ext = os.path.splitext(overlay_path)
    shutil.copy(overlay_path, "temp"+ext)
    overlay = cv2.imread("temp"+ext, cv2.IMREAD_UNCHANGED)
    img_height, img_width = overlay.shape[:2]
    result_width = OPERATOR_INFO_WIDTH
    result_height = int(result_width * img_height / img_width)
    overlay = cv2.resize(overlay, (result_width, result_height), interpolation=cv2.INTER_CUBIC)
    overlay = overlay[:OPERATOR_INFO_HEIGHT, :OPERATOR_INFO_WIDTH,:]
    if overlay.shape[0] < OPERATOR_INFO_HEIGHT:
        overlay = np.vstack([np.zeros((OPERATOR_INFO_HEIGHT - overlay.shape[0], OPERATOR_INFO_WIDTH, 4)), overlay])
    if overlay.shape[1] < OPERATOR_INFO_WIDTH:
        overlay = np.hstack([overlay, np.zeros((OPERATOR_INFO_HEIGHT, OPERATOR_INFO_WIDTH - overlay.shape[1], 4))])
    
    if overlay.shape[2] != 4:
        overlay = cv2.cvtColor(overlay, cv2.COLOR_BGR2BGRA)

    alpha = overlay[..., 3:4] / 255.0  # shape: (h, w, 1)
    bg_rgb = bg[..., :3]
    overlay_rgb = overlay[..., :3]

    blended_rgb = overlay_rgb * alpha + bg_rgb * (1 - alpha)
    blended = np.concatenate([blended_rgb, np.full_like(alpha, 255)], axis=2)
    blended = blended.astype(np.uint8)

    cv2.imshow("blended", blended)
    logger.info("请检查叠层/UI显示效果是否正确，在图形窗口上按任意键继续....")
    cv2.waitKey(0)
    cv2.destroyAllWindows()

    os.remove("temp"+ext)

    return overlay

def preview_and_make_logo(logo_path,bg_color=0xffffffff):
    fn,ext = os.path.splitext(logo_path)
    shutil.copy(logo_path, "temp"+ext)
    logo = cv2.imread("temp"+ext)
    logo = cv2.resize(logo, (LOGO_WIDTH, LOGO_HEIGHT), interpolation=cv2.INTER_CUBIC)
    logo = logo.astype(np.uint8)

    bg_color_a = (bg_color >> 24) & 0xFF
    bg_color_r = (bg_color >> 16) & 0xFF
    bg_color_g = (bg_color >> 8) & 0xFF
    bg_color_b = bg_color & 0xFF
    img = np.zeros((SCREEN_HEIGHT, SCREEN_WIDTH, 4), dtype=np.uint8)

    logo_start_x = SCREEN_WIDTH // 2 - LOGO_WIDTH // 2
    logo_start_y = SCREEN_HEIGHT // 2 - LOGO_HEIGHT // 2

    for y in range(SCREEN_HEIGHT):
        for x in range(SCREEN_WIDTH):
            if logo_start_x <= x < logo_start_x + LOGO_WIDTH and logo_start_y <= y < logo_start_y + LOGO_HEIGHT:
                logo_x = x - logo_start_x
                logo_y = y - logo_start_y
                logo_pixel = logo[logo_y, logo_x]
                img[y, x] = [logo_pixel[0], logo_pixel[1], logo_pixel[2], 255]
            else:
                img[y, x] = [bg_color_b, bg_color_g, bg_color_r, bg_color_a]
    
    logger.info("请检查LOGO显示效果是否正确，在图形窗口上按任意键继续....")
    cv2.imshow("img", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    os.remove("temp"+ext)
    return logo

def preview_and_make_display(display_path):
    fn,ext = os.path.splitext(display_path)
    shutil.copy(display_path, "temp"+ext)
    display = cv2.imread("temp"+ext, cv2.IMREAD_UNCHANGED)
    display = cv2.resize(display, (DISPLAY_WIDTH, DISPLAY_HEIGHT), interpolation=cv2.INTER_CUBIC)
    if display.shape[2] != 4:
        display = cv2.cvtColor(display, cv2.COLOR_BGR2BGRA)
    display = display.astype(np.uint8)
    logger.info("请检查扩列图显示效果是否正确，在图形窗口上按任意键继续....")
    cv2.imshow("display", display)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    os.remove("temp"+ext)
    return display

if __name__ == "__main__":
    preview_and_make_overlay("testimg352640.jpeg")
    # preview_and_make_logo("testimg352640.jpeg",0xff000000)
