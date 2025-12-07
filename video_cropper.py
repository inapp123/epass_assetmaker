import cv2
import logging
import shutil
import os
logger = logging.getLogger(__name__)
from config import SCREEN_WIDTH, SCREEN_HEIGHT
window_max_y = SCREEN_HEIGHT
target_width = SCREEN_WIDTH
target_height = SCREEN_HEIGHT
def get_window_size(video_width, video_height):
    # keep video_width:video_height ratio
    window_width = window_max_y * video_width / video_height
    return int(window_width), int(window_max_y)


def init_cv2_window_by_video(video_path):
    cap = cv2.VideoCapture(video_path)
    video_fps = cap.get(cv2.CAP_PROP_FPS)
    video_height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    video_width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
    total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)

    logger.debug(f"Video FPS: {video_fps} Height: {video_height} Width: {video_width} Total Frames: {total_frames}")
    
    window_width, window_height = get_window_size(video_width, video_height)
    cv2.namedWindow("original_video", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("original_video", window_width, window_height)
    cv2.setWindowProperty("original_video", cv2.WND_PROP_TOPMOST, 1)

    cv2.namedWindow("result", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("result", target_width, target_height)
    cv2.setWindowProperty("result", cv2.WND_PROP_TOPMOST, 1)
    cap.release()

    return int(video_width), int(video_height), int(video_fps), int(total_frames)

def bound_cropbox(cropbox, video_width, video_height):
    if cropbox[2] > video_width:
        cropbox[2] = video_width
        cropbox[3] = int(cropbox[2] * target_height / target_width)
    if cropbox[3] > video_height:
        cropbox[3] = video_height
        cropbox[2] = int(cropbox[3] * target_width / target_height)
    if cropbox[0] < 0:
        cropbox[0] = 0
    if cropbox[1] < 0:
        cropbox[1] = 0
    if cropbox[0] + cropbox[2] > video_width:
        cropbox[0] = video_width - cropbox[2]
    if cropbox[1] + cropbox[3] > video_height:
        cropbox[1] = video_height - cropbox[3]
    return cropbox

def get_crop_args(input_file):
    video_width, video_height, video_fps, total_frames = init_cv2_window_by_video(input_file)

    cropbox = [0, 0, target_width, target_height]
    cropbox = bound_cropbox(cropbox, video_width, video_height)

    start_frame = 0
    end_frame = total_frames

    logger.info(f"init cropbox: {cropbox}")

    isExit = False
    isPause = False
    while not isExit:
        cap = cv2.VideoCapture(input_file)
        frame_index = 0
        while True:
            if not isPause:
                ret, frame = cap.read()
                if not ret:
                    break

            should_refresh_frame = False
            buf = frame.copy()
            cv2.rectangle(buf, cropbox, (0, 255, 0), 2)
            cv2.putText(buf, f"Frame: {frame_index}/{total_frames} {video_fps}fps {'PAUSE' if isPause else ''}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(buf, f"crop x{cropbox[0]} y{cropbox[1]} w{cropbox[2]} h{cropbox[3]}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(buf, f"start_frame: {start_frame} end_frame: {end_frame}", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(buf, "w/a/s/d: move cropbox", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(buf, "y/u: resize cropbox", (10, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(buf, "i: mark start point ,o: mark end point", (10, 180), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(buf, "h: move backward 60 frames, j: move forward 60 frames", (10, 210), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(buf, "k: go to start frame, l: go to end frame", (10, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(buf, "r: go to the first frame", (10, 270), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(buf, "SPACE: pause/resume", (10, 300), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(buf, "q: save and exit", (10, 330), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.imshow("original_video", buf)
            result_frame = frame[cropbox[1]:cropbox[1]+cropbox[3], cropbox[0]:cropbox[0]+cropbox[2]]
            result_frame = cv2.resize(result_frame, (target_width, target_height))
            cv2.imshow("result", result_frame)
            key = cv2.waitKey(1)
            if key == ord('q'):
                if start_frame > end_frame:
                    logger.error("start_frame is greater than end_frame, please check the start and end frame")
                else:
                    isExit = True
                    break
            if key == ord(' '):
                isPause = not isPause
            if key == ord('w'):
                cropbox[1] -= 10
            if key == ord('s'):
                cropbox[1] += 10
            if key == ord('a'):
                cropbox[0] -= 10
            if key == ord('d'):
                cropbox[0] += 10
            
            if key == ord("u"):
                cropbox[2] += 10
                cropbox[3] = int(cropbox[2] * target_height / target_width)
            if key == ord("y"):
                cropbox[2] -= 10
                cropbox[3] = int(cropbox[2] * target_height / target_width)
            if key == ord("i"):
                start_frame = frame_index
            if key == ord("o"):
                end_frame = frame_index
            if key == ord("h"):
                frame_index -= 60
                if frame_index < 0:
                    frame_index = 0
                should_refresh_frame = True
            if key == ord("j"):
                frame_index += 60
                if frame_index >= total_frames:
                    frame_index = total_frames - 1
                should_refresh_frame = True
            if key == ord("k"):
                frame_index = start_frame
                should_refresh_frame = True
            if key == ord("l"):
                frame_index = end_frame - 1
                should_refresh_frame = True
            if key == ord("r"):
                frame_index = 0
                should_refresh_frame = True

            if should_refresh_frame:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
                ret, frame = cap.read()
                if not ret:
                    break
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)

            cropbox = bound_cropbox(cropbox, video_width, video_height)

            if not isPause:
                frame_index += 1

    cap.release()
    cv2.destroyAllWindows()

    return cropbox, start_frame, end_frame, video_fps


if __name__ == "__main__":
    cropbox, start_frame, end_frame = get_crop_args("input.mp4")
    logger.info(f"cropbox: {cropbox}")
    logger.info(f"start_frame: {start_frame}")
    logger.info(f"end_frame: {end_frame}")

