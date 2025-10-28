#!/usr/bin/env python3
"""
Vosk高准确率语音识别应用
"""

import argparse
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.append(str(project_root))


def download_large_models():
    """下载大模型"""
    from models.download_models import ModelDownloader
    
    print("下载高准确率大模型...")
    downloader = ModelDownloader()
    
    # 下载中文大模型
    try:
        downloader.download_model_from_url(
            'cn', 
            'https://alphacephei.com/vosk/models/vosk-model-cn-0.22.zip'
        )
        print("✅ 中文大模型下载完成")
    except Exception as e:
        print(f"❌ 中文大模型下载失败: {e}")
    
    # 下载英文大模型
    # try:
    #     downloader.download_model_from_url(
    #         'en',
    #         'https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip'
    #     )
    #     print("✅ 英文大模型下载完成")
    # except Exception as e:
    #     print(f"❌ 英文大模型下载失败: {e}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Vosk高准确率语音识别')
    parser.add_argument('--mode', choices=['standard', 'high-accuracy', 'web', 'demo'], 
                       default='high-accuracy', help='运行模式')
    parser.add_argument('--download-large', action='store_true', 
                       help='下载大模型以提高准确率')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("       Vosk高准确率语音识别")
    print("       优化识别准确率版本")
    print("=" * 60)
    
    # 下载大模型（如果请求）
    if args.download_large:
        download_large_models()
        return
    
    # 检查依赖
    try:
        import vosk
        import sounddevice
        import flask
        import librosa
        import scipy
    except ImportError as e:
        print(f"❌ 依赖未安装: {e}")
        print("请运行: pip install -r requirements_enhanced.txt")
        sys.exit(1)
    
    # 根据模式运行
    if args.mode == 'high-accuracy':
        from apps.advanced_recognizer import demo_high_accuracy
        demo_high_accuracy()
        
        # 启动高准确率实时识别
        from apps.advanced_recognizer import AdvancedSpeechRecognizer
        recognizer = AdvancedSpeechRecognizer()
        
        print("\n🎙️  高准确率实时识别已启动")
        print("使用大模型 + 音频增强 + 多引擎融合")
        
    elif args.mode == 'web':
        from apps.web_interface import main as web_main
        web_main()
        
    elif args.mode == 'demo':
        from examples.usage_examples import run_all_demos
        run_all_demos()
        
    else:  # standard
        from apps.realtime_transcriber import demo_realtime_transcription
        demo_realtime_transcription()


if __name__ == "__main__":
    main()