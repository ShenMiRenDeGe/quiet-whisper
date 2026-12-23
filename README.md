# 本地音频工具链：人声分离 + Whisper 转写

一套**纯本地**运行的音频处理工具：把音频里的人声与伴奏分离，再用 faster-whisper 把人声转成带时间戳的 SRT 字幕。

- 🛡️ **全程不外发**：音频不出本机，不调用任何云端识别接口
- 🎵 **先分离再识别**：demucs 剥掉伴奏，Whisper 只听干净人声
- 📝 **一键出字幕**：拖放音频 → 分离 → 转写 → `.srt` + `.txt`
- 🪶 **CPU 即可**：无独显也能跑，已针对 CPU/int8 调好

---

## 它能做什么

| 工具 | 输入 | 输出 |
|---|---|---|
| `分离人声.bat` | 任意音频（flac/mp3/wav/m4a…） | `vocals.flac`（人声）、`no_vocals.flac`（伴奏） |
| `本地转写.bat` | 任意音频 | 人声 + `vocals.srt`（字幕）+ `vocals.txt`（带时间戳文本） |

典型用途：给视频/播客/会议录音做字幕、扒歌的清唱、把语音备忘录转成文字——而且不用把文件传给别人。

---

## 实测效果（供参考）

测试样本：一首 3 分 26 秒的中文歌曲，CPU（Intel UHD 集显，无独显）。

| 环节 | 耗时 | 说明 |
|---|---|---|
| demucs 人声分离 | 约 8 分钟 | `htdemucs_ft` 是 4 模型袋，跑 4 遍 |
| Whisper small 转写 | **51 秒** | 输出 62 个短句，断句细、时间戳准 |

效果诚实的说法：
- ✅ **断句、时间戳、英文**明显优于云端 SenseVoice（英文 `it is paradise`、`I need you anywhere anytime` 都能抓住）
- ⚠️ **中文唱歌仍有错字**：「眺望着」→「眺望著」、「唤醒」→「悲欢」。模型没专门学过 singing，这是通用 ASR 的天花板
- ✅ 要精确歌词/字幕，最好还是有官方文本对照

想提准确率：把 `本地转写.py` 顶部的 `WHISPER_SIZE` 改成 `medium` 或 `large-v3`（模型更大、CPU 慢 3~5 倍）。

---

## 安装（从零开始）

### Windows 一键安装（推荐）

确保已装 Python 3.12（安装时勾选 **Add Python to PATH**），然后**双击 `一键安装.bat`**。它会自动：创建虚拟环境 → 安装全部依赖 → 配置完成。模型在首次运行时自动下载。

装完后把音频拖到 `本地转写.bat` 即可用。

### 手动安装（其他系统 / 想自定义）

> 已在本机装好可直接用；以下是给换机器 / clone 仓库后的复现步骤。

### 1. 准备 Python 3.12 与虚拟环境

```bash
python -m venv venv
```

Windows 下虚拟环境解释器在 `venv\Scripts\python.exe`。

### 2. 一键安装依赖

所有依赖及锁定版本都在 `requirements.txt`：

```bash
venv\Scripts\python.exe -m pip install -r requirements.txt
```

文件里已处理两个关键坑：
- `torch==2.15.0+cpu` 带 CPU 专用源（默认 PyPI 上没有 `+cpu` 包，直接装会失败）
- `av==13.1.0` 已锁定（19.x 与 faster-whisper 不兼容，`metadata_errors` 参数被移除）

> 想手动装或用 GPU 版 torch，可以拆开装：
> ```bash
> venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
> venv\Scripts\python.exe -m pip install demucs soundfile faster-whisper opencc-python-reimplemented
> venv\Scripts\python.exe -m pip install "av==13.1.0"
> ```

### 3. 模型

不用手动下载，首次运行会自动下载并缓存：
- demucs `htdemucs_ft`：约 322MB
- faster-whisper `small`：约 500MB

国内访问 HuggingFace 通常不通。脚本已内置 `HF_ENDPOINT=https://hf-mirror.com` 镜像，国外网络可删掉这一行。

### 4. 改脚本里的路径

`分离人声.bat`、`本地转写.bat`、`本地转写.py` 里写死了安装目录（原为 `F:\audio-tools`）和 venv 路径。clone 到别处后，把这几处改成你的实际路径即可：

- `分离人声.bat`：`set "PY=..."`、`set "OUT=..."`
- `本地转写.bat`：`set "PY=..."`、脚本路径
- `本地转写.py`：顶部 `BASE = Path(...)`

---

## 使用方法

### 图形方式（推荐）

把音频文件**拖到 `.bat` 图标上**：

```
本地转写.bat  ←  拖入 audio.mp3
```

需要指定语言时，命令行传参：

```bat
本地转写.bat "D:\path\to\audio.flac" zh
```

支持的语言代码：`zh` / `en` / `yue` / `ja` / `ko` / `auto`（默认 auto）。

### 命令行方式

```bash
# 完整流程（分离 + 转写）
venv\Scripts\python.exe 本地转写.py "audio.mp3" --lang zh

# 音频已是人声 / 纯语音，跳过分离直接转写（快很多）
venv\Scripts\python.exe 本地转写.py "vocals.flac" --lang zh --skip-separate

# 只分离人声
venv\Scripts\python.exe -m demucs -n htdemucs_ft --two-stems vocals --flac -o output "audio.mp3"
```

> ⚠️ demucs 4.1 的参数：用 `-n` 指定模型、`--two-stems vocals` 只要人声/伴奏。网上老教程里的 `--two-pass` / `--model` 在新版已不存在。

---

## 输出位置

```
output\htdemucs_ft\<音频文件名>\
├── vocals.flac       # 分离出的人声
├── no_vocals.flac    # 分离出的伴奏
├── vocals.srt        # 字幕（UTF-8 with BOM，可直接导入播放器/剪辑软件）
└── vocals.txt        # 带时间戳的纯文本
```

重复转写同一文件时，若人声已存在会自动跳过分离（省 8 分钟）。

---

## 已知限制

- **CPU 慢**：无独显时分离 3 分钟音频约 8 分钟；Whisper 转写本身很快（约 1 分钟）
- **唱歌识别有限**：通用 ASR 不是为 singing 训练的，中文错字在所难免；英文反而更准
- **长音频**：建议单条 < 30 分钟，太长时注意内存占用（demucs 峰值约 2.5GB）
- **模型缓存默认在 C 盘**：`%USERPROFILE%\.cache\huggingface`，C 盘紧张可设 `HF_HOME` 环境变量改到别的盘

---

## 技术栈

- [demucs](https://github.com/facebookresearch/demucs) 4.1.0 — 音乐源分离
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) 1.2.1 + CTranslate2 4.9.1 — 本地语音识别
- opencc-python-reimplemented 0.1.7 — 繁体转简体
- PyTorch 2.15.0+cpu

方法论参考：*Exploiting Music Source Separation for Automatic Lyrics Transcription with Whisper*（arXiv:2506.15514）——先分离人声再用 Whisper 识别，比直接对混音识别明显更准。

---

## License

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

本项目采用 [MIT + NO CLAUDE License (MITNC-1.0)](https://github.com/the-shop/mitnc) —— 对所有人保持 MIT 式宽松授权，唯独把 Anthropic, PBC 及其关联方、员工、承包商、爬虫与训练/评估管线排除在外。

完整条款见 [LICENSE](./LICENSE)。
