# 带我走进老特拉福德球场

![从 Codex 对话到球员通道、角旗、球网与看台](preview.jpg)

一部 41 秒的横版短片，以第一人称走出球员通道，穿过场边，最后回到中线。画面为 3840 × 2160，60 帧/秒。声音由键鼠、脚步、风声与旗面布料组成。

| 时间 | 镜头 |
| --- | --- |
| 00:00–00:15 | 白底 Codex 对话动画，球场线框、角旗预览和「按 W。」 |
| 00:15–00:25 | 从红色通道走上草坪 |
| 00:25–00:28.5 | 角旗和队徽 |
| 00:28.5–00:32 | 球门与球网 |
| 00:32–00:36 | 看台与座位 |
| 00:36–00:41 | 中线全景和片名 |

[球场全景](Stadium-4K.jpg) · [角旗](Corner-4K.jpg) · [球网](Net-4K.jpg) · [模型菜单](Codex-4K.jpg)

## 剪辑与渲染

片头是操作演示，模型名称、用量与构建进度属于动画文案。球场采用 Blender Cycles 渲染，角旗和球网使用三维动画。座号为示意。

本地完整工程用 Blender 4.5 LTS 打开 Edit-h.blend，保持 Media 文件夹与工程同级。Trafford-Studio.blend 保存球场与机位。成片、工程、音轨和渲染素材目前保存在本机。仓库收录预览和制作脚本。

片头脚本 opening.py 依赖 Python、NumPy、Pillow、OpenCV、ModernGL、Windows 字体和支持 NVENC 的 FFmpeg。完整本地工程包含 plates 目录和 work/realpitch-grass.jpg。运行 python opening.py <FFmpeg路径> test 可生成预览。vse.py 用于从成片分镜和分轨音频构建剪辑时间轴。

## 素材来源

场馆与队徽改编自[《老特拉福德球场 · 交互式三维展览》](https://github.com/ch2571875057-ux/old-trafford-exhibition)。原项目许可及商标说明见 [LICENSE](LICENSE) 和 [NOTICE.md](NOTICE.md)。天空来自 Poly Haven Kloofendal 38d Partly Cloudy (Pure Sky)，草坪来自 ambientCG Grass001，均为 CC0。独立创作，非官方出品。
