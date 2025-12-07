import cv2
import struct
import numpy as np
import logging
import os
from config import *
import shutil
logger = logging.getLogger(__name__)

def generate_logo(result_path,mat):
    mat = cv2.rotate(mat,cv2.ROTATE_180)
    mat = mat[::-1,:,:]
    mat = mat.astype(np.uint8)
    h,w,c = mat.shape
    logger.debug(f"shape:{h} {w} {c}")
    with open(result_path,"wb") as f:
        for y in range(h):
            for x in range(w):
                b,g,r = mat[y,x]
                f.write(struct.pack("BBBB",b,g,r,0xff))

def generate_overlay_display(result_path,mat):
    mat = cv2.rotate(mat,cv2.ROTATE_180)
    mat = mat.astype(np.uint8)
    h,w,c = mat.shape
    with open(result_path,"wb") as f:
        for y in range(h):
            for x in range(w):
                b,g,r,a = mat[y,x]
                f.write(struct.pack("BBBB",b,g,r,a))

def generate_video(args,result_path,ffmpeg_path):
    video_fn,cropbox, start_frame, end_frame, video_fps = args
    os.makedirs("temp",exist_ok=True)
    cap = cv2.VideoCapture(video_fn)
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    for frame_index in range(end_frame - start_frame):
        ret, frame = cap.read()
        if not ret:
            break
        frame = frame[cropbox[1]:cropbox[1]+cropbox[3], cropbox[0]:cropbox[0]+cropbox[2]]
        frame = cv2.rotate(frame,cv2.ROTATE_180)
        frame = cv2.resize(frame, (SCREEN_WIDTH, SCREEN_HEIGHT))
        frame = np.hstack([np.zeros((SCREEN_HEIGHT, VIDEO_WIDTH - frame.shape[1], 3)), frame])

        cv2.imwrite(f"temp/frame_{str(frame_index).zfill(6)}.png", frame)

        if frame_index % 30 == 0:
            logger.info(f"frame_{str(frame_index).zfill(6)} done")
    cap.release()
    os.system(f"{ffmpeg_path} -framerate {video_fps} -i temp/frame_%06d.png -vf \"format=nv12\" -c:v libx264 -b:v 600k -an -y {result_path}")
    shutil.rmtree("temp")