import os

from common import setup_logger
import logging
from PyInquirer import prompt
from prompt_helper import *
from picture_cropper import *
from asset_maker import *
import sys

result_dir = "assets"
os.makedirs(result_dir, exist_ok=True)

setup_logger("logs", "ep_assetmaker", logging.DEBUG)
logger = logging.getLogger(__name__)

FFMPEG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "ffmpeg.exe"))
if not os.path.exists(FFMPEG_PATH):
    raise Exception("ffmpeg.exe没找到 你打包打错了！")

def main():

    logger.info(" ======== 电子通行证 资源转换器 ======== ")
    logger.info("罗德岛工程部 白银 1097")
    logger.info("请先把需要转换的资源文件放在本exe同级文件夹中")

    while True:
        questions = [
            {
                "type": "list",
                "name": "action",
                "message": "请选择要进行的操作",
                "choices": [
                    "制作干员素材",
                    "制作扩列图",
                    "退出"
                ]
            }
        ]
        answers = prompt(questions)
        if answers["action"] == "制作干员素材":
            make_operator_assets()
        elif answers["action"] == "制作扩列图":
            make_display_assets()
        elif answers["action"] == "退出":
            break

def make_operator_assets():
    operator_name = prompt_for_operator_name()
    logger.info("制作循环播放视频")
    loop_crop_args = prompt_for_video("请选择循环播放视频素材")
    if loop_crop_args is None:
        return

    if prompt_for_confirm("是否制作入场视频？"):
        logger.info("制作入场视频")
        intro_crop_args = prompt_for_video("请选择入场视频素材")
    else:
        intro_crop_args = None

    intro_background_color = prompt_for_background_color()

    if prompt_for_confirm("是否制作过场logo图片？"):
        logger.info("制作过场logo图片")
        logo_fn = prompt_for_picture("请选择过场logo素材")
        if logo_fn is None:
            logo_img = None
        else:
            logo_img = preview_and_make_logo(logo_fn,intro_background_color)
    else:
        logo_img = None

    if prompt_for_confirm("是否制作干员叠层/UI图片？"):
        logger.info("制作干员叠层/UI图片")
        overlay_fn = prompt_for_picture("请选择干员叠层/UI图片素材")
        if overlay_fn is None:
            overlay_img = None
        else:
            overlay_img = preview_and_make_overlay(overlay_fn)
    else:
        overlay_img = None


    target_path = os.path.join("assets",operator_name)
    os.makedirs(target_path,exist_ok=True)

    with open(os.path.join(target_path,"epconfig.txt"),"w") as f:
        if intro_crop_args is not None:
            video_fn,cropbox, start_frame, end_frame, video_fps = intro_crop_args
            print(video_fn,cropbox, start_frame, end_frame, video_fps)
            frames_count = end_frame - start_frame
            microseconds = frames_count * 1000000 // video_fps
            f.write(f"{microseconds} ")
        else:
            f.write("0 ")
        f.write(hex(intro_background_color)[2:].zfill(8)+"\n")

    logger.info("========== 开始制作循环播放视频 ==========")
    generate_video(loop_crop_args,os.path.join(target_path,"loop.mp4"),FFMPEG_PATH)
    if intro_crop_args is not None:
        logger.info("========== 开始制作入场视频 ==========")
        generate_video(intro_crop_args,os.path.join(target_path,"intro.mp4"),FFMPEG_PATH)
    if logo_img is not None:
        logger.info("========== 开始制作过场logo图片 ==========")
        generate_logo(os.path.join(target_path,"logo.argb"),logo_img)
    if overlay_img is not None:
        logger.info("========== 开始制作干员叠层/UI图片 ==========")
        generate_overlay_display(os.path.join(target_path,"overlay.argb"),overlay_img)

    logger.info("========== 制作完成 ==========")



def make_display_assets():
    logger.info("制作扩列图")
    display_fn = prompt_for_picture("请选择扩列图素材")
    if display_fn is None:
        return
    display_img = preview_and_make_display(display_fn)

    target_path = os.path.join("assets")
    os.makedirs(target_path,exist_ok=True)
    generate_overlay_display(os.path.join(target_path,"display.argb"),display_img)
    
    logger.info("========== 扩列图制作完成 ==========")

if __name__ == "__main__":
    main()