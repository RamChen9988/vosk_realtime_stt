"""
实时语音转文字应用
提供完整的实时转录功能
"""

import time
import threading
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

from apps.vosk_recognizer import AdvancedVoskRecognizer
from config.app_config import VOSK_CONFIG, DATA_DIR


class RealtimeTranscriber:
    """
    实时语音转文字应用
    """
    
    def __init__(self, model_name: str = None):
        """
        初始化转录器
        
        Args:
            model_name: 模型名称，为None时使用默认模型
        """
        if model_name is None:
            model_name = VOSK_CONFIG['default_model']
        
        model_path = VOSK_CONFIG['model_paths'][model_name]
        
        if not model_path.exists():
            raise FileNotFoundError(
                f"模型不存在: {model_path}\n"
                f"请先运行: python models/download_models.py"
            )
        
        # 初始化识别器
        self.recognizer = AdvancedVoskRecognizer(str(model_path))
        
        # 转录状态
        self.is_transcribing = False
        self.transcript = []
        self.current_session = None
        
        # 设置回调
        self.recognizer.set_callbacks(
            on_partial=self._on_partial_result,
            on_final=self._on_final_result,
            on_error=self._on_error
        )
        
        print(f"✅ 实时转录器初始化完成 - 模型: {model_name}")
    
    def _on_partial_result(self, text: str, result: Dict[str, Any]):
        """
        处理部分识别结果
        """
        if text:
            print(f"⏳ 部分结果: {text}")
            
            # 更新当前会话的部分结果
            if self.current_session:
                self.current_session['partial'] = text
    
    def _on_final_result(self, text: str, result: Dict[str, Any]):
        """
        处理最终识别结果
        """
        if text:
            timestamp = datetime.now().strftime("%H:%M:%S")
            transcript_entry = {
                'timestamp': timestamp,
                'text': text,
                'words': result.get('result', [])
            }
            
            self.transcript.append(transcript_entry)
            
            print(f"✅ [{timestamp}] {text}")
            
            # 更新当前会话
            if self.current_session:
                self.current_session['transcript'].append(transcript_entry)
                self.current_session['partial'] = ""  # 清空部分结果
    
    def _on_error(self, error: Exception):
        """
        处理错误
        """
        print(f"❌ 识别错误: {error}")
    
    def start_transcription(self, session_name: str = None):
        """
        开始实时转录
        
        Args:
            session_name: 会话名称，用于保存转录结果
        """
        if self.is_transcribing:
            print("转录已在运行中")
            return
        
        if session_name is None:
            session_name = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # 初始化新会话
        self.current_session = {
            'name': session_name,
            'start_time': datetime.now().isoformat(),
            'transcript': [],
            'partial': ''
        }
        
        self.is_transcribing = True
        
        print(f"🎙️  开始实时转录 - 会话: {session_name}")
        print("=" * 50)
        
        # 在单独的线程中启动识别
        self.recognition_thread = threading.Thread(target=self._run_recognition)
        self.recognition_thread.daemon = True
        self.recognition_thread.start()
    
    def _run_recognition(self):
        """在单独线程中运行识别"""
        try:
            self.recognizer.start_listening()
        except Exception as e:
            print(f"识别线程错误: {e}")
            self.is_transcribing = False
    
    def stop_transcription(self) -> Dict[str, Any]:
        """
        停止转录并返回结果
        
        Returns:
            转录结果
        """
        if not self.is_transcribing:
            return self.get_transcript()
        
        print("停止转录...")
        self.is_transcribing = False
        
        # 停止识别器
        results = self.recognizer.stop_listening()
        
        # 等待识别线程结束
        if hasattr(self, 'recognition_thread') and self.recognition_thread.is_alive():
            self.recognition_thread.join(timeout=3.0)
            if self.recognition_thread.is_alive():
                print("警告: 识别线程未在超时时间内结束")
        
        # 完成当前会话
        if self.current_session:
            self.current_session['end_time'] = datetime.now().isoformat()
            self.current_session['total_phrases'] = len(self.current_session['transcript'])
            
            # 保存会话
            self._save_session(self.current_session)
        
        print("=" * 50)
        print(f"📄 转录完成 - 共识别 {len(self.transcript)} 个短语")
        
        return self.get_transcript()
    
    def get_transcript(self) -> Dict[str, Any]:
        """
        获取当前转录结果
        
        Returns:
            转录结果
        """
        return {
            'transcript': self.transcript.copy(),
            'current_session': self.current_session,
            'total_phrases': len(self.transcript)
        }
    
    def get_realtime_updates(self) -> Dict[str, Any]:
        """
        获取实时更新（用于Web界面）

        Returns:
            实时状态
        """
        partial = ""
        current_session_name = None
        
        if self.current_session:
            partial = self.current_session.get('partial', '')
            current_session_name = self.current_session.get('name')
        
        return {
            'is_transcribing': self.is_transcribing,
            'partial_result': partial,
            'total_phrases': len(self.transcript),
            'current_session': current_session_name
        }
    
    def _save_session(self, session: Dict[str, Any]):
        """
        保存会话到文件
        """
        try:
            import json
            
            # 确保数据目录存在
            DATA_DIR.mkdir(exist_ok=True)
            
            filename = f"{session['name']}.json"
            filepath = DATA_DIR / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(session, f, ensure_ascii=False, indent=2)
            
            print(f"💾 会话已保存: {filepath}")
            
        except Exception as e:
            print(f"保存会话失败: {e}")
    
    def load_session(self, session_name: str) -> Optional[Dict[str, Any]]:
        """
        加载之前的会话
        
        Args:
            session_name: 会话名称
            
        Returns:
            会话数据
        """
        try:
            import json
            
            filepath = DATA_DIR / f"{session_name}.json"
            
            with open(filepath, 'r', encoding='utf-8') as f:
                session = json.load(f)
            
            return session
            
        except Exception as e:
            print(f"加载会话失败: {e}")
            return None
    
    def list_sessions(self) -> List[str]:
        """
        列出所有保存的会话
        
        Returns:
            会话名称列表
        """
        sessions = []
        
        for filepath in DATA_DIR.glob("*.json"):
            sessions.append(filepath.stem)
        
        return sorted(sessions)


def demo_realtime_transcription():
    """
    演示实时转录功能
    """
    print("Vosk实时语音转文字演示")
    print("=" * 50)
    
    try:
        # 创建转录器
        transcriber = RealtimeTranscriber()
        
        print("功能说明:")
        print("• 自动检测语音开始和结束")
        print("• 实时显示识别结果") 
        print("• 支持中英文识别")
        print("• 自动保存转录记录")
        print()
        
        input("按 Enter 键开始转录...")
        
        # 开始转录
        transcriber.start_transcription()
        
    except Exception as e:
        print(f"初始化失败: {e}")
        print("请确保已下载Vosk模型:")
        print("python models/download_models.py")


if __name__ == "__main__":
    demo_realtime_transcription()
