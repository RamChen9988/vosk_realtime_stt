"""
Vosk应用使用示例
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from apps.vosk_recognizer import VoskRecognizer
from apps.realtime_transcriber import RealtimeTranscriber
from config.app_config import VOSK_CONFIG


def example_basic_usage():
    """示例1: 基础使用"""
    print("示例1: Vosk基础使用")
    print("-" * 40)
    
    model_path = VOSK_CONFIG['model_paths']['cn']
    
    # 创建识别器
    recognizer = VoskRecognizer(str(model_path))
    
    print("基础功能:")
    print("• 实时语音识别")
    print("• 音频文件识别") 
    print("• 部分结果回调")
    print("• 最终结果回调")
    
    # 设置回调函数
    def on_partial(text, result):
        print(f"部分结果: {text}")
    
    def on_final(text, result):
        print(f"最终结果: {text}")
    
    def on_error(error):
        print(f"错误: {error}")
    
    recognizer.set_callbacks(on_partial, on_final, on_error)
    
    print("\n使用方法:")
    print("recognizer.start_listening()  # 开始识别")
    print("recognizer.stop_listening()   # 停止识别")


def example_file_recognition():
    """示例2: 文件识别"""
    print("\n示例2: 音频文件识别")
    print("-" * 40)
    
    model_path = VOSK_CONFIG['model_paths']['cn']
    recognizer = VoskRecognizer(str(model_path))
    
    # 创建测试音频文件
    test_audio_path = create_test_audio()
    
    if test_audio_path:
        print(f"识别音频文件: {test_audio_path}")
        result = recognizer.recognize_audio_file(test_audio_path)
        
        if result['success']:
            print(f"✅ 识别成功: {result['text']}")
        else:
            print(f"❌ 识别失败: {result['error']}")


def example_advanced_features():
    """示例3: 高级功能"""
    print("\n示例3: 高级功能")
    print("-" * 40)
    
    transcriber = RealtimeTranscriber()
    
    print("高级功能:")
    print("• 语音活动检测(VAD)")
    print("• 自动会话管理") 
    print("• 转录结果保存")
    print("• 历史会话加载")
    print("• 实时状态监控")
    
    print("\n创建转录器:")
    print("transcriber = RealtimeTranscriber()")
    print("transcriber.start_transcription('我的会话')")
    print("transcriber.stop_transcription()")


def create_test_audio():
    """创建测试音频文件"""
    try:
        import wave
        import struct
        import math
        
        # 创建简单的音频文件
        sample_rate = 16000
        duration = 2.0  # 2秒
        freq = 440  # 440Hz (A音)
        
        # 生成音频数据
        num_samples = int(sample_rate * duration)
        audio_data = []
        
        for i in range(num_samples):
            # 简单的正弦波
            sample = math.sin(2 * math.pi * freq * i / sample_rate)
            # 转换为16位PCM
            pcm_sample = int(sample * 32767)
            audio_data.append(pcm_sample)
        
        # 保存为WAV文件
        test_dir = Path("test_audio")
        test_dir.mkdir(exist_ok=True)
        
        file_path = test_dir / "test_tone.wav"
        
        with wave.open(str(file_path), 'w') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            
            # 写入数据
            for sample in audio_data:
                data = struct.pack('<h', sample)
                wf.writeframes(data)
        
        print(f"创建测试音频: {file_path}")
        return file_path
        
    except Exception as e:
        print(f"创建测试音频失败: {e}")
        return None


def run_all_demos():
    """运行所有演示"""
    print("Vosk实时语音转文字 - 功能演示")
    print("=" * 50)
    
    example_basic_usage()
    example_file_recognition() 
    example_advanced_features()
    
    print("\n" + "=" * 50)
    print("快速开始:")
    print("1. python run_app.py --mode web    # 启动Web界面")
    print("2. python run_app.py --mode realtime # 命令行实时识别")
    print("3. 访问 http://localhost:5000 使用Web界面")


if __name__ == "__main__":
    run_all_demos()