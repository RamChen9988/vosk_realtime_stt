"""
Vosk应用配置文件
"""

import os
from pathlib import Path

# 基础路径配置
BASE_DIR = Path(__file__).parent.parent
MODEL_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"

# 创建必要的目录
for directory in [MODEL_DIR, DATA_DIR, LOG_DIR]:
    directory.mkdir(exist_ok=True)

# 音频配置
AUDIO_CONFIG = {
    'sample_rate': 16000,
    'channels': 1,
    'dtype': 'int16',
    'blocksize': 8000,  # 每次处理的音频块大小
    'device': None,     # 使用默认音频设备
}

# Vosk模型配置
VOSK_CONFIG = {
    # 模型下载URLs（中文小模型）
    'model_urls': {
        # 中文模型
        'cn_small': 'https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip',  # 40MB
        'cn': 'https://alphacephei.com/vosk/models/vosk-model-cn-0.22.zip',  # 1.4GB - 推荐
        'cn_kaldi': 'https://alphacephei.com/vosk/models/vosk-model-cn-kaldi-0.15.zip',  # 1.1GB
        
        # 英文模型
        'en_small': 'https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip',  # 40MB
        'en': 'https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip',  # 1.8GB - 推荐
        'en_large': 'https://alphacephei.com/vosk/models/vosk-model-en-us-0.42-gigaspeech.zip',  # 2.3GB
        
        # 多语言模型
        'multilingual': 'https://alphacephei.com/vosk/models/vosk-model-en-us-0.42-gigaspeech.zip',
    },
    # 默认模型
    'default_model': 'cn',
    # 模型路径映射
    'model_paths': {
        'cn_small': MODEL_DIR / "vosk-model-small-cn-0.22",
        'cn': MODEL_DIR / "vosk-model-cn-0.22", 
        'en_small': MODEL_DIR / "vosk-model-small-en-us-0.15",
    }
}

# 实时识别配置
REALTIME_CONFIG = {
    'vad_threshold': 0.5,           # 语音活动检测阈值
    'silence_timeout': 2.0,         # 静音超时(秒)
    'max_phrase_length': 10.0,      # 最大短语长度(秒)
    'min_phrase_length': 0.3,       # 最小短语长度(秒)
}

# Web界面配置
WEB_CONFIG = {
    'host': 'localhost',
    'port': 5000,
    'debug': True,
}