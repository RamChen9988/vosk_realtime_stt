"""
高级语音识别器
集成多个识别引擎以提高准确率
"""

import os
import json
import threading
from typing import Dict, List, Optional, Tuple
import numpy as np

from apps.vosk_recognizer import VoskRecognizer


class AdvancedSpeechRecognizer:
    """
    高级语音识别器
    结合多个引擎和后期处理提高准确率
    """
    
    def __init__(self, model_type: str = 'ensemble'):
        self.model_type = model_type
        self.recognizers = {}
        self.is_listening = False
        
        # 准确率优化参数
        self.confidence_threshold = 0.7
        self.min_audio_length = 0.5  # 最小音频长度(秒)
        self.max_audio_length = 10.0  # 最大音频长度(秒)
        
        self._initialize_recognizers()
    
    def _initialize_recognizers(self):
        """初始化多个识别器"""
        try:
            # Vosk识别器（中文大模型）
            from config.app_config import VOSK_CONFIG
            cn_model_path = VOSK_CONFIG['model_paths']['cn']
            if cn_model_path.exists():
                self.recognizers['vosk_cn'] = VoskRecognizer(str(cn_model_path))
                print("✅ 加载Vosk中文大模型")
            
            # Vosk识别器（英文小模型）- 使用en_small而不是en
            en_model_path = VOSK_CONFIG['model_paths']['en_small']
            if en_model_path.exists():
                self.recognizers['vosk_en'] = VoskRecognizer(str(en_model_path))
                print("✅ 加载Vosk英文小模型")
                
        except Exception as e:
            print(f"识别器初始化失败: {e}")
    
    def preprocess_audio(self, audio_data: np.ndarray, sample_rate: int = 16000) -> np.ndarray:
        """
        音频预处理
        提高识别准确率的关键步骤
        """
        import librosa
        
        # 1. 噪声削减
        audio_clean = self._reduce_noise(audio_data, sample_rate)
        
        # 2. 音量归一化
        audio_normalized = self._normalize_volume(audio_clean)
        
        # 3. 预加重
        audio_preemphasized = self._preemphasis(audio_normalized)
        
        return audio_preemphasized
    
    def _reduce_noise(self, audio: np.ndarray, sr: int) -> np.ndarray:
        """噪声削减"""
        try:
            import librosa
            # 使用谱减法降噪
            stft = librosa.stft(audio)
            magnitude = np.abs(stft)
            phase = np.angle(stft)
            
            # 估计噪声（假设前0.1秒为噪声）
            noise_frames = magnitude[:, :int(0.1 * sr / 512)]
            noise_profile = np.mean(noise_frames, axis=1, keepdims=True)
            
            # 谱减法
            magnitude_clean = magnitude - 0.5 * noise_profile
            magnitude_clean = np.maximum(magnitude_clean, 0.1 * magnitude)
            
            # 重建音频
            stft_clean = magnitude_clean * np.exp(1j * phase)
            audio_clean = librosa.istft(stft_clean)
            
            return audio_clean
        except:
            return audio
    
    def _normalize_volume(self, audio: np.ndarray) -> np.ndarray:
        """音量归一化"""
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            return audio / max_val * 0.9
        return audio
    
    def _preemphasis(self, audio: np.ndarray, coefficient: float = 0.97) -> np.ndarray:
        """预加重滤波器（增强高频）"""
        return np.append(audio[0], audio[1:] - coefficient * audio[:-1])
    
    def ensemble_recognition(self, audio_data: np.ndarray, sample_rate: int = 16000) -> Dict:
        """
        集成识别 - 使用多个识别器并投票
        """
        results = []
        
        # 预处理音频
        processed_audio = self.preprocess_audio(audio_data, sample_rate)
        
        # 使用每个识别器进行识别
        for name, recognizer in self.recognizers.items():
            try:
                # 这里需要将处理后的音频转换为Vosk所需的格式
                # 实际实现中可能需要保存为临时文件或使用其他接口
                result = self._recognize_with_vosk(recognizer, processed_audio, sample_rate)
                if result and result.get('text'):
                    results.append({
                        'engine': name,
                        'text': result['text'],
                        'confidence': result.get('confidence', 0.5)
                    })
            except Exception as e:
                print(f"识别器 {name} 错误: {e}")
        
        # 结果融合
        if results:
            best_result = self._fuse_results(results)
            return best_result
        else:
            return {'text': '', 'confidence': 0, 'engine': 'none'}
    
    def _recognize_with_vosk(self, recognizer, audio_data: np.ndarray, sample_rate: int) -> Dict:
        """
        使用Vosk识别器识别音频
        注意：这需要将numpy数组转换为Vosk可接受的格式
        """
        # 将音频数据保存为临时文件进行识别
        import tempfile
        import wave
        import struct
        
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            # 写入WAV文件
            with wave.open(temp_file.name, 'w') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                
                # 将float音频转换为16位PCM
                audio_int16 = (audio_data * 32767).astype(np.int16)
                for sample in audio_int16:
                    data = struct.pack('<h', sample)
                    wf.writeframes(data)
            
            # 使用Vosk识别
            result = recognizer.recognize_audio_file(temp_file.name)
            
            # 删除临时文件
            os.unlink(temp_file.name)
            
            return result
    
    def _fuse_results(self, results: List[Dict]) -> Dict:
        """融合多个识别结果"""
        if not results:
            return {'text': '', 'confidence': 0}
        
        # 简单投票：选择出现次数最多的文本
        text_counts = {}
        for result in results:
            text = result['text'].strip().lower()
            if text:
                text_counts[text] = text_counts.get(text, 0) + 1
        
        if text_counts:
            best_text = max(text_counts, key=text_counts.get)
            confidence = text_counts[best_text] / len(results)
            
            return {
                'text': best_text,
                'confidence': confidence,
                'all_results': results
            }
        else:
            # 如果没有一致的文本，选择置信度最高的
            best_result = max(results, key=lambda x: x.get('confidence', 0))
            return {
                'text': best_result['text'],
                'confidence': best_result.get('confidence', 0),
                'all_results': results
            }
    
    def realtime_ensemble_recognition(self, audio_chunk: bytes, sample_rate: int = 16000) -> Dict:
        """
        实时集成识别
        """
        # 将字节数据转换为numpy数组
        audio_data = np.frombuffer(audio_chunk, dtype=np.int16).astype(np.float32) / 32768.0
        
        # 检查音频长度
        duration = len(audio_data) / sample_rate
        if duration < self.min_audio_length:
            return {'text': '', 'confidence': 0, 'status': 'too_short'}
        
        if duration > self.max_audio_length:
            return {'text': '', 'confidence': 0, 'status': 'too_long'}
        
        # 集成识别
        result = self.ensemble_recognition(audio_data, sample_rate)
        result['duration'] = duration
        result['status'] = 'success'
        
        return result


class HighAccuracyTranscriber:
    """
    高准确率转录器
    使用高级特征提高识别率
    """
    
    def __init__(self):
        self.recognizer = AdvancedSpeechRecognizer()
        self.language_model = self._load_language_model()
        
    def _load_language_model(self):
        """加载语言模型进行后处理"""
        # 这里可以集成一个简单的语言模型来纠正识别结果
        # 例如使用n-gram模型或规则库
        return None
    
    def transcribe_with_correction(self, audio_data: np.ndarray, sample_rate: int = 16000) -> Dict:
        """
        带纠正的转录
        """
        # 第一步：语音识别
        recognition_result = self.recognizer.ensemble_recognition(audio_data, sample_rate)
        
        # 第二步：语言模型纠正
        if recognition_result['text']:
            corrected_text = self._correct_with_language_model(recognition_result['text'])
            recognition_result['corrected_text'] = corrected_text
            recognition_result['was_corrected'] = corrected_text != recognition_result['text']
        
        return recognition_result
    
    def _correct_with_language_model(self, text: str) -> str:
        """
        使用语言模型纠正文本
        """
        # 简单的规则纠正（可以扩展为更复杂的语言模型）
        corrections = {
            # 中文常见错误纠正
            '你号': '你好',
            '斤天': '今天',
            '明听': '明天',
            '写天': '昨天',
            # 英文常见错误纠正
            'hellp': 'help',
            'wrld': 'world',
            'thnks': 'thanks'
        }
        
        corrected_text = text
        for wrong, right in corrections.items():
            corrected_text = corrected_text.replace(wrong, right)
        
        return corrected_text


def demo_high_accuracy():
    """演示高准确率识别"""
    print("高准确率语音识别演示")
    print("=" * 50)
    
    try:
        # 创建高准确率识别器
        recognizer = AdvancedSpeechRecognizer()
        
        print("已加载识别器:")
        for name in recognizer.recognizers.keys():
            print(f"  ✅ {name}")
        
        print("\n高准确率特性:")
        print("  • 多引擎集成识别")
        print("  • 音频预处理（降噪、归一化）")
        print("  • 结果投票融合")
        print("  • 语言模型后处理")
        
        # 注意：实际使用需要音频输入
        print("\n使用方法:")
        print("result = recognizer.ensemble_recognition(audio_data, sample_rate)")
        
    except Exception as e:
        print(f"初始化失败: {e}")


if __name__ == "__main__":
    demo_high_accuracy()
