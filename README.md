# Vosk 实时语音转文字 (Vosk Real-time Speech-to-Text)

一个基于 Vosk 的离线实时语音识别系统，提供完整的实时转录功能和现代化的 Web 界面。

## 🎯 项目简介

本项目是一个功能完整的实时语音转文字解决方案，具有以下特点：

- **离线识别**: 基于 Vosk 开源语音识别引擎，无需网络连接
- **实时转录**: 支持实时语音输入和即时文字转换
- **多语言支持**: 支持中文、英文等多种语言
- **Web 界面**: 提供现代化的浏览器界面，操作简单直观
- **会话管理**: 支持转录会话的保存、加载和管理
- **音频增强**: 内置音频处理功能，提升识别准确率

## 🚀 快速开始

### 环境要求

- Python 3.7+
- 麦克风设备
- 至少 2GB 可用磁盘空间（用于模型下载）

### 安装步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd vosk_realtime_stt
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **下载语音模型**
   ```bash
   python run_app.py
   ```
   首次运行时会自动下载默认的中文语音模型。

### 运行应用

#### 方式一：Web 界面（推荐）
```bash
python run_app.py --mode web
```
访问 `http://localhost:5000` 使用 Web 界面。

#### 方式二：命令行实时转录
```bash
python run_app.py --mode realtime
```

#### 方式三：演示模式
```bash
python run_app.py --mode demo
```

## 📁 项目结构

```
vosk_realtime_stt/
├── apps/                    # 应用模块
│   ├── realtime_transcriber.py    # 实时转录器
│   ├── vosk_recognizer.py         # Vosk 识别器封装
│   ├── advanced_recognizer.py     # 高级识别器
│   └── web_interface.py           # Web 界面
├── config/
│   └── app_config.py              # 应用配置
├── templates/
│   └── index.html                 # Web 界面模板
├── utils/
│   └── audio_enhancement.py       # 音频增强工具
├── models/                        # 语音模型目录
├── data/                          # 转录数据目录
├── logs/                          # 日志目录
├── examples/                      # 使用示例
├── run_app.py                     # 主启动脚本
├── run_app2.py                    # 备用启动脚本
└── requirements.txt               # Python 依赖
```

## 🔧 核心功能

### 1. 实时语音识别
- 自动检测语音开始和结束
- 实时显示识别结果
- 支持部分结果和最终结果
- 智能静音检测

### 2. Web 界面功能
- 实时转录状态显示
- 会话管理
- 历史记录查看
- 响应式设计，支持移动设备

### 3. 会话管理
- 自动保存转录会话
- 支持会话重命名
- 历史会话加载和查看
- 会话统计信息

### 4. 音频处理
- 音频质量增强
- 噪声抑制
- 音量标准化
- 格式转换支持

## ⚙️ 配置说明

### 模型配置
项目支持多种 Vosk 语音模型：

- **中文模型**: `cn_small` (40MB), `cn` (1.4GB, 推荐), `cn_kaldi` (1.1GB)
- **英文模型**: `en_small` (40MB), `en` (1.8GB, 推荐), `en_large` (2.3GB)

### 音频配置
```python
AUDIO_CONFIG = {
    'sample_rate': 16000,      # 采样率
    'channels': 1,             # 声道数
    'blocksize': 8000,         # 音频块大小
    'device': None,            # 音频设备（None 为默认设备）
}
```

### 实时识别配置
```python
REALTIME_CONFIG = {
    'vad_threshold': 0.5,      # 语音活动检测阈值
    'silence_timeout': 2.0,    # 静音超时（秒）
    'max_phrase_length': 10.0, # 最大短语长度（秒）
    'min_phrase_length': 0.3,  # 最小短语长度（秒）
}
```

## 🎮 使用方法

### Web 界面操作

1. **启动应用**: 运行 `python run_app.py --mode web`
2. **访问界面**: 在浏览器中打开 `http://localhost:5000`
3. **开始转录**: 点击"开始转录"按钮
4. **开始说话**: 系统会自动检测语音并实时转换
5. **停止转录**: 点击"停止转录"按钮保存结果

### 命令行操作

```bash
# 使用特定模型
python run_app.py --mode realtime --model cn

# 使用英文模型
python run_app.py --mode realtime --model en_small
```

### API 接口

项目提供 RESTful API 接口：

- `GET /api/status` - 获取应用状态
- `POST /api/start` - 开始转录
- `POST /api/stop` - 停止转录
- `GET /api/transcript` - 获取转录结果
- `GET /api/sessions` - 获取所有会话
- `GET /api/session/<name>` - 获取特定会话

## 🔍 技术架构

### 核心组件

1. **Vosk 识别引擎**: 提供离线语音识别能力
2. **Flask Web 框架**: 提供 Web 界面和 API
3. **Socket.IO**: 实现实时数据传输
4. **SoundDevice**: 处理音频输入输出
5. **音频处理库**: 提供音频增强功能

### 数据处理流程

1. **音频采集** → 2. **预处理** → 3. **Vosk 识别** → 4. **结果处理** → 5. **实时显示/保存**

## 🛠️ 开发指南

### 添加新功能

1. **扩展识别器**: 修改 `apps/vosk_recognizer.py`
2. **添加新模型**: 更新 `config/app_config.py` 中的模型配置
3. **自定义界面**: 修改 `templates/index.html` 和对应的 JavaScript
4. **添加音频处理**: 扩展 `utils/audio_enhancement.py`

### 调试技巧

- 启用调试模式：设置 `WEB_CONFIG['debug'] = True`
- 查看详细日志：检查 `logs/` 目录
- 测试音频设备：使用 `python -c "import sounddevice; print(sounddevice.query_devices())"`

## 📊 性能优化

### 内存优化
- 使用流式处理，避免加载完整音频文件
- 及时清理临时数据
- 配置合适的音频块大小

### 识别准确率提升
- 选择合适的语音模型
- 调整 VAD 阈值
- 使用音频增强功能
- 在安静环境下使用

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 📄 许可证

本项目基于 MIT 许可证开源。

## 🙏 致谢

- [Vosk](https://alphacephei.com/vosk/) - 开源语音识别引擎
- [Flask](https://flask.palletsprojects.com/) - Python Web 框架
- [SoundDevice](https://python-sounddevice.readthedocs.io/) - 音频处理库

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 GitHub Issue
- 发送邮件至项目维护者

---

**注意**: 首次使用时需要下载语音模型，请确保网络连接正常。模型文件较大，下载可能需要一些时间。
