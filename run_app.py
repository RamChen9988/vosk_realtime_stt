#!/usr/bin/env python3
"""
Vosk实时语音转文字应用启动脚本
"""

import argparse
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.append(str(project_root))


def check_dependencies():
    """检查依赖是否安装"""
    try:
        import vosk
        import sounddevice
        import flask
        return True
    except ImportError as e:
        print(f"❌ 依赖未安装: {e}")
        print("请运行: pip install -r requirements.txt")
        return False


def download_models_if_needed():
    """如果需要，下载模型"""
    from config.app_config import VOSK_CONFIG
    
    default_model = VOSK_CONFIG['default_model']
    model_path = VOSK_CONFIG['model_paths'][default_model]
    
    if not model_path.exists():
        print(f"模型不存在: {model_path}")
        print("正在下载模型...")
        
        from models.download_models import ModelDownloader
        downloader = ModelDownloader()
        
        try:
            downloader.download_model(default_model)
            print("✅ 模型下载完成!")
            return True
        except Exception as e:
            print(f"❌ 模型下载失败: {e}")
            return False
    else:
        print(f"✅ 模型已存在: {model_path}")
        return True


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Vosk实时语音转文字应用')
    parser.add_argument('--mode', choices=['realtime', 'web', 'demo'], 
                       default='web', help='运行模式')
    parser.add_argument('--model', choices=['cn_small', 'cn', 'en_small'], 
                       default='cn', help='语音识别模型')

    args = parser.parse_args()
    
    print("=" * 60)
    print("       Vosk实时语音转文字应用")
    print("       离线语音识别解决方案")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 检查模型
    if not download_models_if_needed():
        sys.exit(1)
    
    # 根据模式运行
    if args.mode == 'realtime':
        from apps.realtime_transcriber import demo_realtime_transcription
        demo_realtime_transcription()
        
    elif args.mode == 'web':
        from apps.web_interface import main as web_main
        web_main()
        
    elif args.mode == 'demo':
        from examples.usage_examples import run_all_demos
        run_all_demos()


if __name__ == "__main__":
    main()
