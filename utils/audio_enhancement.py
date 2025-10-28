"""
音频增强工具
提高输入音频质量以提升识别率
"""

import numpy as np
import librosa
import scipy.signal as signal


class AudioEnhancer:
    """音频增强器"""
    
    def __init__(self):
        self.sample_rate = 16000
    
    def enhance_audio(self, audio: np.ndarray, sr: int = None) -> np.ndarray:
        """
        全面增强音频质量
        """
        if sr is None:
            sr = self.sample_rate
        
        enhanced = audio.copy()
        
        # 1. 重采样到16kHz（如果需要）
        if sr != 16000:
            enhanced = librosa.resample(enhanced, orig_sr=sr, target_sr=16000)
            sr = 16000
        
        # 2. 自动增益控制
        enhanced = self.automatic_gain_control(enhanced)
        
        # 3. 噪声抑制
        enhanced = self.suppress_noise(enhanced, sr)
        
        # 4. 频段增强（语音频段）
        enhanced = self.enhance_speech_band(enhanced, sr)
        
        # 5. 动态范围压缩
        enhanced = self.dynamic_range_compression(enhanced)
        
        return enhanced
    
    def automatic_gain_control(self, audio: np.ndarray) -> np.ndarray:
        """自动增益控制"""
        rms = np.sqrt(np.mean(audio**2))
        if rms > 0:
            target_rms = 0.1  # 目标RMS值
            gain = target_rms / rms
            # 限制最大增益
            gain = min(gain, 10.0)
            return audio * gain
        return audio
    
    def suppress_noise(self, audio: np.ndarray, sr: int) -> np.ndarray:
        """噪声抑制"""
        try:
            # 使用谱减法
            stft = librosa.stft(audio)
            magnitude = np.abs(stft)
            phase = np.angle(stft)
            
            # 估计噪声谱（前5%作为噪声）
            noise_frames = magnitude[:, :int(0.05 * len(audio) / 512)]
            noise_estimate = np.mean(noise_frames, axis=1, keepdims=True)
            
            # 谱减法
            magnitude_clean = magnitude - 0.8 * noise_estimate
            magnitude_clean = np.maximum(magnitude_clean, 0.2 * magnitude)
            
            # 重建信号
            stft_clean = magnitude_clean * np.exp(1j * phase)
            audio_clean = librosa.istft(stft_clean)
            
            return audio_clean
        except:
            return audio
    
    def enhance_speech_band(self, audio: np.ndarray, sr: int) -> np.ndarray:
        """增强语音频段（300-3400Hz）"""
        # 设计带通滤波器
        nyquist = sr / 2
        low = 300 / nyquist
        high = 3400 / nyquist
        
        # 使用巴特沃斯滤波器
        b, a = signal.butter(4, [low, high], btype='band')
        filtered = signal.filtfilt(b, a, audio)
        
        return filtered
    
    def dynamic_range_compression(self, audio: np.ndarray, threshold: float = 0.1, ratio: float = 4.0) -> np.ndarray:
        """动态范围压缩"""
        compressed = audio.copy()
        
        # 简单的软压缩
        above_threshold = np.abs(audio) > threshold
        compressed[above_threshold] = (
            threshold + (audio[above_threshold] - threshold) / ratio * np.sign(audio[above_threshold])
        )
        
        return compressed
    
    def real_time_enhancement(self, audio_chunk: np.ndarray) -> np.ndarray:
        """实时音频增强"""
        return self.enhance_audio(audio_chunk)


def test_enhancement():
    """测试音频增强效果"""
    # 生成测试音频
    duration = 3.0
    sr = 16000
    t = np.linspace(0, duration, int(sr * duration))
    
    # 干净的语音信号
    clean_speech = 0.5 * np.sin(2 * np.pi * 440 * t)
    
    # 添加噪声
    noise = 0.1 * np.random.randn(len(t))
    noisy_audio = clean_speech + noise
    
    # 增强音频
    enhancer = AudioEnhancer()
    enhanced_audio = enhancer.enhance_audio(noisy_audio, sr)
    
    print("音频增强测试:")
    print(f"原始音频RMS: {np.sqrt(np.mean(noisy_audio**2)):.4f}")
    print(f"增强音频RMS: {np.sqrt(np.mean(enhanced_audio**2)):.4f}")
    print(f"噪声水平: {np.sqrt(np.mean(noise**2)):.4f}")
    
    return enhanced_audio


if __name__ == "__main__":
    test_enhancement()