import os
from PyInquirer import prompt
import shutil
import logging
from video_cropper import get_crop_args
from prompt_toolkit.validation import Validator, ValidationError
import re

logger = logging.getLogger(__name__)

def list_file_by_ext(exts):
    result = []
    for fn in os.listdir("."):
        for ext in exts:
            if fn.endswith(ext):
                result.append(fn)
                break
    return result

def prompt_for_video(question):
    video_files = list_file_by_ext([".mp4", ".mkv"])
    if len(video_files) == 0:
        logger.error("没有找到任何视频素材，请先把视频素材放在本exe同级文件夹中")
        return None
    questions = [
        {
            "type": "list",
            "name": "video_file",
            "message": question,
            "choices": video_files
        }
    ]
    answers = prompt(questions)

    video_file = answers["video_file"]

    logger.info("请在弹出的窗口中进行视频裁剪操作。操作说明：")
    logger.info("w/a/s/d: 移动裁剪框")
    logger.info("y/u: 缩放裁剪框")
    logger.info("i: 标记开始帧 o: 标记结束帧")
    logger.info("h: 向后移动60帧 j: 向前移动60帧")
    logger.info("k: 移动到开始帧 l: 移动到结束帧 r: 移动到第一帧")
    logger.info("SPACE: 暂停/继续 q: 保存并退出")
    crop_args = get_crop_args(video_file)
    logger.debug(f"crop_args: {crop_args}")



    return [video_file,*crop_args]

def prompt_for_picture(question):
    picture_files = list_file_by_ext([".png", ".jpg", ".jpeg"])
    if len(picture_files) == 0:
        logger.error("没有找到任何图片素材，请先把图片素材放在本exe同级文件夹中")
        return None
    questions = [
        {
            "type": "list",
            "name": "picture_file",
            "message": question,
            "choices": picture_files
        }
    ]
    answers = prompt(questions)
    return answers["picture_file"]

def prompt_for_background_color():
    while True:
        questions = [
            {
                "type": "input",
                "name": "intro_background_color",
                "message": "请输入入场LOGO展示背景颜色(ARGB hex格式，如白色为FFFFFFFF 黑色为FF000000)",
                "default": "FFFFFFFF"
            }
        ]
        intro_background_color = prompt(questions)["intro_background_color"]
        if len(intro_background_color) != 8:
            logger.error("入场LOGO展示背景颜色格式错误，请输入8位16进制数，如白色为FFFFFFFF")
            continue
        intro_background_color = int(intro_background_color, 16)
        if intro_background_color < 0 or intro_background_color > 0xFFFFFFFF:
            logger.error("入场LOGO展示背景颜色格式错误，请输入8位16进制数，如白色为FFFFFFFF")
            continue
        break
    return intro_background_color

def prompt_for_confirm(question, default=True):
    questions = [
        {
            "type": "confirm",
            "name": "confirm",
            "message": question,
            "default": default
        }
    ]
    return prompt(questions)["confirm"]



class OperatorNameValidator(Validator):
    def validate(self, document):
        ok = re.match('^([a-zA-Z0-9]+)$', document.text)
        if not ok:
            raise ValidationError(
                message='Please enter a valid phone number',
                cursor_position=len(document.text))  # Move cursor to end

def prompt_for_operator_name():
    questions = [
        {
            'type': 'input',
            'name': 'opeator_name',
            'message': '请输入干员名称(只能包含英文和数字)',
            'validate': OperatorNameValidator
        }
    ]
    return prompt(questions)["opeator_name"]

__all__ = ["prompt_for_video", "prompt_for_picture", "prompt_for_background_color", "prompt_for_confirm", "prompt_for_operator_name"]