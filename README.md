# 电子通行证 资源转换器

基于opencv（？！）和ffmpeg的电子通行证资源转换器。

可生成扩列图片、循环视频、入场视频、入场logo等素材。

视频裁剪操作说明：

```
w/a/s/d: 移动裁剪框
y/u: 缩放裁剪框
i: 标记开始帧 o: 标记结束帧
h: 向后移动60帧 j: 向前移动60帧
k: 移动到开始帧 l: 移动到结束帧 r: 移动到第一帧
SPACE: 暂停/继续 q: 保存并退出
```



## 新版播放器资源文件格式说明

适用版本分支：(epass_drm_app ==srgnVS8pix==系列版本)

### 资源文件总览

按文件夹给出，asset文件夹包括：

* display.argb：一键扩列图片，360x640，按bgra格式给出，颠倒180度。

* 每个干员一个文件夹。文件夹名称只能是英文，每个干员包含以下素材：

  * loop.mp4 循环播放的视频（必选），384x640，h.264，颠倒180度。实际显示的是360x640

  * overlay.argb：干员信息的UI叠层图片（可选，不存在就不显示），360x640，按bgra格式给出，颠倒180度。

  * intro.mp4 入场视频（可选，存在则先播8s入场动画，再切换到循环播放视频），384x640，h.264，颠倒180度。实际显示的是360x640

  * logo.argb：过场显示的图片。（可选，不存在则显示“罗德岛“logo），256x256，按bgra格式给出，X轴翻转。

  * epconfig.txt 配置文件（可选）

    ```
    ((入场视频时长，按微秒计算) 没有则填写0) (切换到此干员时背景的颜色，用ARGB hex格式给出 必选)
    ```

    如

    ```
    3840000 FF00FFCC
    
    ```

    

样例目录结构如下：

```
│  display.argb
│
├─exusiai
│      loop.mp4
│      overlay.argb
│
├─fia
│      intro.mp4
│      loop.mp4
│      overlay.argb
.........
```

### 视频转换方法

准备好和384x640相同比例的原始视频（否则会被拉伸），使用以下指令：

```shell
ffmpeg -i (原始视频文件名) -vf "transpose=1,transpose=1,scale=384x640" -b:v 500k -an -y (转换输出文件名)
```

如：

```shell
ffmpeg -i '.\fia_intro.mp4' -vf "transpose=1,transpose=1,scale=384x640" -b:v 500k -an -y intro.mp4
```

### 图片转换方法

用我写的py脚本把（）