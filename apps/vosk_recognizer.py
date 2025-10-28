"""
Vosk语音识别器核心模块
提供离线语音识别功能
"""

import json
import queue
import threading
import time
from typing import Optional, Callable, Dict, Any
import vosk
import sounddevice as sd
import numpy as np

from config.app_config import AUDIO_CONFIG, REALTIME_CONFIG


class VoskRecognizer:
    """
    Vosk语音识别器
    提供实时和离线的语音识别功能
    """
    
    def __init__(self, model_path: str, sample_rate: int = 16000):
        """
        初始化Vosk识别器
        
        Args:
            model_path: Vosk模型路径
            sample_rate: 音频采样率
        """
        self.sample_rate = sample_rate
        self.model = vosk.Model(model_path)
        self.recognizer = vosk.KaldiRecognizer(self.model, sample_rate)
        self.recognizer.SetWords(True)  # 启用单词时间戳
        
        # 识别状态
        self.is_listening = False
        self.audio_queue = queue.Queue()
        self.partial_results = []
        self.final_results = []
        
        # 回调函数
        self.on_partial_result: Optional[Callable] = None
        self.on_final_result: Optional[Callable] = None
        self.on_error: Optional[Callable] = None
        
        print(f"Vosk识别器初始化完成 - 模型: {model_path}")
    
    def audio_callback(self, indata, frames, time_info, status):
        """
        音频输入回调函数
        """
        if status:
            print(f"音频输入状态: {status}")
        
        # 将音频数据放入队列
        if self.is_listening:
            self.audio_queue.put(bytes(indata))
    
    def process_audio_chunks(self):
        """
        处理音频块的线程函数
        """
        while self.is_listening:
            try:
                # 获取音频数据（非阻塞）
                audio_data = self.audio_queue.get(timeout=1.0)
                
                # 使用Vosk识别
                if self.recognizer.AcceptWaveform(audio_data):
                    # 最终结果
                    result = json.loads(self.recognizer.Result())
                    text = result.get('text', '').strip()
                    
                    if text:
                        self.final_results.append(text)
                        if self.on_final_result:
                            self.on_final_result(text, result)
                        
                        print(f"🔊 识别结果: {text}")
                
                else:
                    # 部分结果
                    partial_result = json.loads(self.recognizer.PartialResult())
                    partial_text = partial_result.get('partial', '').strip()
                    
                    if partial_text and self.on_partial_result:
                        self.on_partial_result(partial_text, partial_result)
                        
            except queue.Empty:
                continue
            except Exception as e:
                if self.on_error:
                    self.on_error(e)
                else:
                    print(f"音频处理错误: {e}")
    
    def start_listening(self):
        """
        开始实时语音识别
        """
        if self.is_listening:
            print("已经在监听中")
            return
        
        print("开始语音识别...")
        self.is_listening = True
        
        # 启动处理线程
        self.processing_thread = threading.Thread(target=self.process_audio_chunks)
        self.processing_thread.daemon = True
        self.processing_thread.start()
        
        # 开始音频流
        try:
            with sd.RawInputStream(
                samplerate=self.sample_rate,
                blocksize=AUDIO_CONFIG['blocksize'],
                dtype=AUDIO_CONFIG['dtype'],
                channels=AUDIO_CONFIG['channels'],
                callback=self.audio_callback
            ):
                print("✅ 音频流已启动，请开始说话...")
                print("按 Ctrl+C 停止识别")
                
                # 保持运行
                while self.is_listening:
                    time.sleep(0.1)
                    
        except KeyboardInterrupt:
            print("\n用户中断")
        except Exception as e:
            print(f"音频流错误: {e}")
        finally:
            self.stop_listening()
    
    def stop_listening(self):
        """
        停止语音识别
        """
        print("停止语音识别")
        self.is_listening = False
        
        # 等待处理线程结束
        if hasattr(self, 'processing_thread'):
            self.processing_thread.join(timeout=2.0)
        
        # 清空队列
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
        
        return self.get_all_results()
    
    def recognize_audio_file(self, file_path: str) -> Dict[str, Any]:
        """
        识别音频文件
        
        Args:
            file_path: 音频文件路径
            
        Returns:
            识别结果
        """
        try:
            import wave
            import json
            
            # 打开音频文件
            wf = wave.open(file_path, "rb")
            
            # 检查音频格式
            if wf.getnchannels() != 1:
                raise ValueError("只支持单声道音频")
            if wf.getsampwidth() != 2:
                raise ValueError("只支持16位PCM音频")
            if wf.getframerate() not in [8000, 16000]:
                raise ValueError("只支持8kHz或16kHz采样率")
            
            results = []
            recognizer = vosk.KaldiRecognizer(self.model, wf.getframerate())
            recognizer.SetWords(True)
            
            print(f"处理音频文件: {file_path}")
            
            # 读取并识别音频数据
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                
                if recognizer.AcceptWaveform(data):
                    result = json.loads(recognizer.Result())
                    results.append(result)
            
            # 获取最终结果
            final_result = json.loads(recognizer.FinalResult())
            results.append(final_result)
            
            wf.close()
            
            # 合并所有文本结果
            all_text = " ".join([r.get('text', '') for r in results if r.get('text')])
            
            return {
                'success': True,
                'text': all_text.strip(),
                'results': results,
                'file': file_path
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'file': file_path
            }
    
    def get_all_results(self) -> Dict[str, Any]:
        """
        获取所有识别结果
        
        Returns:
            包含所有结果的字典
        """
        return {
            'final_results': self.final_results.copy(),
            'partial_results': self.partial_results.copy(),
            'total_phrases': len(self.final_results)
        }
    
    def set_callbacks(self, 
                     on_partial: Optional[Callable] = None,
                     on_final: Optional[Callable] = None,
                     on_error: Optional[Callable] = None):
        """
        设置回调函数
        
        Args:
            on_partial: 部分结果回调
            on_final: 最终结果回调  
            on_error: 错误回调
        """
        self.on_partial_result = on_partial
        self.on_final_result = on_final
        self.on_error = on_error


class AdvancedVoskRecognizer(VoskRecognizer):
    """
    高级Vosk识别器
    添加语音活动检测和智能分段功能
    """
    
    def __init__(self, model_path: str, sample_rate: int = 16000):
        super().__init__(model_path, sample_rate)
        
        # VAD参数
        self.vad_threshold = REALTIME_CONFIG['vad_threshold']
        self.silence_timeout = REALTIME_CONFIG['silence_timeout']
        self.max_phrase_length = REALTIME_CONFIG['max_phrase_length']
        
        # VAD状态
        self.last_voice_time = 0
        self.current_phrase_start = 0
        self.in_phrase = False
        
    def audio_callback_advanced(self, indata, frames, time_info, status):
        """
        带VAD的音频回调
        """
        if status:
            print(f"音频输入状态: {status}")
        
        if self.is_listening:
            # 简单的能量检测VAD
            audio_data = np.frombuffer(indata, dtype=np.int16)
            energy = np.sqrt(np.mean(audio_data.astype(np.float32) ** 2))
            
            current_time = time.time()
            
            # 检测语音活动
            if energy > self.vad_threshold:
                if not self.in_phrase:
                    self.in_phrase = True
                    self.current_phrase_start = current_time
                    print("🎤 检测到语音开始")
                
                self.last_voice_time = current_time
                self.audio_queue.put(bytes(indata))
                
            else:
                # 静音处理
                if self.in_phrase:
                    silence_duration = current_time - self.last_voice_time
                    phrase_duration = current_time - self.current_phrase_start
                    
                    # 检查是否应该结束当前短语
                    if (silence_duration > self.silence_timeout or 
                        phrase_duration > self.max_phrase_length):
                        self.in_phrase = False
                        print("🔇 检测到语音结束")
                        
                        # 强制获取最终结果
                        self.audio_queue.put(b'')  # 空数据触发最终结果
    
    def start_listening(self):
        """使用高级VAD开始监听"""
        self.is_listening = True
        
        # 启动处理线程
        self.processing_thread = threading.Thread(target=self.process_audio_chunks)
        self.processing_thread.daemon = True
        self.processing_thread.start()
        
        # 开始音频流（使用高级回调）
        try:
            with sd.RawInputStream(
                samplerate=self.sample_rate,
                blocksize=AUDIO_CONFIG['blocksize'],
                dtype=AUDIO_CONFIG['dtype'],
                channels=AUDIO_CONFIG['channels'],
                callback=self.audio_callback_advanced
            ):
                print("✅ 高级语音识别已启动")
                print("📊 启用语音活动检测(VAD)")
                print("按 Ctrl+C 停止识别")
                
                while self.is_listening:
                    time.sleep(0.1)
                    
        except KeyboardInterrupt:
            print("\n用户中断")
        except Exception as e:
            print(f"音频流错误: {e}")
        finally:
            self.stop_listening()