# 带我走进老特拉福德球场

从红色球员通道走上草坪，沿场边看过角旗、球网和看台，最后站在中线回望整座球场。

| 直接下载 | 大小 | 内容 |
| :--- | ---: | :--- |
| **[🎬 下载 4K 成片（MP4）](https://github.com/Moral154/old-trafford-walkthrough/releases/download/v1.0.0/Old-Trafford-Douyin-4K60.mp4)** | 614 MB | 横版 3840 × 2160 · 60 帧/秒 · 41 秒 |
| **[📦 下载 Blender 工程（ZIP）](https://github.com/Moral154/old-trafford-walkthrough/releases/download/v1.0.0/Old-Trafford-Douyin-Project.zip)** | 753 MB | 可编辑球场、剪辑时间轴、6 段视频和 4 条独立音轨 |

[查看 v1.0.0 发布页](https://github.com/Moral154/old-trafford-walkthrough/releases/tag/v1.0.0) · **只想看球场？** 下载成片后跳到 **00:15**，从走出通道开始看。

![短片分镜预览：从 Codex 对话到球员通道、角旗、球网与看台](preview.jpg)

**4K 剧照**　[球场全景](Stadium-4K.jpg) · [角旗与队徽](Corner-4K.jpg) · [球门与球网](Net-4K.jpg) · [片头模型菜单](Codex-4K.jpg)

## 打开 Blender 工程

完整解压下载的 ZIP，用 **Blender 4.5 LTS** 打开 `Trafford-4K` 文件夹中的工程。请保留 `Media` 文件夹与两个 `.blend` 文件的相对位置，避免素材丢失。

- **剪辑完整短片**　打开 `Edit-h.blend`，按空格预览。可以分别调整键鼠声、脚步声、风声和旗面声。若改用混音备份 `Media/Mix.wav`，请先静音这四条音轨。
- **修改球场和机位**　打开 `Trafford-Studio.blend`，可编辑球场、10 秒出场相机动画和近景机位。直接渲染此文件只会得到三维场景画面，完整的 41 秒成片在剪辑工程中。

## 镜头时间表

| 时间 | 画面 |
| :--- | :--- |
| 00:00–00:15 | Codex 对话动画、球场线框、角旗预览与「按 W。」提示 |
| 00:15–00:25 | 第一人称走出红色球员通道，踏上草坪 |
| 00:25–00:28.5 | 角旗与队徽特写 |
| 00:28.5–00:32 | 球门与球网近景 |
| 00:32–00:36 | 看台与座椅细节 |
| 00:36–00:41 | 中线全景与片名 |

## 制作说明

片头为操作动画，模型菜单、用量与构建进度仅用于剧情演示。球场镜头结合 Blender Cycles 多机位渲染与三维投影，角旗和球网另做三维动画。座位编号为示意。全片保留环境声和操作音效，无背景音乐。

<details>
<summary>制作脚本与本地依赖</summary>

[opening.py](opening.py) 用于生成片头，依赖 Python、NumPy、Pillow、OpenCV、ModernGL、Windows 字体和支持 NVENC 的 FFmpeg。原制作环境还包含 `plates/` 和 `work/realpitch-grass.jpg`，这些素材未随剪辑工程包分发。备齐依赖和素材后，可运行 `python opening.py "<FFmpeg 路径>" test` 生成预览。

[vse.py](vse.py) 用于把分镜视频和分轨音频组装为 Blender 剪辑时间轴。下载的工程包已包含组装好的时间轴，直接打开即可。

</details>

## 素材与署名

- 场馆与队徽改编自[《老特拉福德球场 · 交互式三维展览》](https://github.com/ch2571875057-ux/old-trafford-exhibition)。原项目许可和商标说明见 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。
- 天空使用 Poly Haven 的 Kloofendal 38d Partly Cloudy (Pure Sky)，草坪使用 ambientCG 的 Grass001，两者均为 CC0 素材。

本片为独立创作，非曼联官方出品。
