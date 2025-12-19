# Video-Toolbox 視訊工具箱

![版本](https://img.shields.io/badge/版本-1.2-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-green.svg)
![平台](https://img.shields.io/badge/平台-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![授權](https://img.shields.io/badge/授權-MIT-orange.svg)

> [English Documentation](./README.md)

一個功能強大的 FFmpeg 批次影片處理自動化工具，提供雙語命令列介面。

---

## 功能特色

### 影片補幀 (Frame Interpolation)

- 使用 AI 動態補償技術 (`minterpolate`) 生成流暢畫面
- 目標幀率選項：**24 fps** (電影感)、**30 fps** (標準)、**60 fps** (流暢)

### 影片轉檔與編碼

- **MP4 (H.264)** - 通用性最高，相容所有裝置
- **MP4 (H.265/HEVC)** - 高壓縮率，檔案更小
- **MP4 (AV1)** - 新世代編碼，卓越畫質 (GPU 需 RTX 40 系列以上獨立顯卡)
- **MKV** - 無損串流封裝
- **MOV** - Apple ProRes/H.264 相容格式
- **GIF** - 高畫質動態圖片輸出

### 音訊擷取

- 將影片音軌擷取為 **MP3** 格式，採用高品質 VBR Q2 編碼

### 硬體加速

- **CPU 模式**：畫質優先，最大相容性
- **GPU 模式**：NVIDIA NVENC 硬體編碼，極速處理

### 雙語介面

- 支援 **English** 與 **繁體中文**
- 啟動時自由選擇語言

---

## 系統需求

- **Python 3.10+**
- **FFmpeg** (透過虛擬環境的 `imageio-ffmpeg` 自動管理，或使用系統安裝版本)
- **NVIDIA 顯示卡** (選配，用於硬體加速)

---

## 快速開始

### Windows

```batch
# 雙擊執行或在終端機中執行
start.bat
```

### macOS / Linux

```bash
chmod +x start.sh
./start.sh
```

啟動腳本會自動完成以下工作：

1. 建立 Python 虛擬環境 (`venv/`)
2. 安裝必要相依套件
3. 以您選擇的語言啟動應用程式

---

## 使用方式

### 操作流程

1. **選擇語言** - 啟動時選擇 English 或繁體中文
2. **輸入來源路徑** - 單一檔案或資料夾 (支援遞迴處理)
3. **輸入輸出路徑** - 目的資料夾 (預設為 output 資料夾)
4. **選擇功能** - 補幀、轉檔或音訊擷取
5. **選擇硬體** - CPU 或 GPU (NVIDIA NVENC)
6. **設定參數** - 目標幀率或輸出格式
7. **確認並執行** - 檢視設定後開始處理
8. **查看報告** - 檢視成功/失敗統計

---

## 支援的影片格式

| 輸入格式 | 輸出格式 |
|---------|----------|
| MP4, MKV, AVI, MOV, FLV, WMV, TS, WebM, M4V | MP4, MKV, MOV, GIF, MP3 |

---

## 授權條款

MIT 授權 - 歡迎自由使用、修改及散佈。

---

## 貢獻

歡迎提交 Issue 與 Pull Request
