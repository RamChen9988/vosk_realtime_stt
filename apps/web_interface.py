"""
Web界面 for Vosk实时语音转文字
提供浏览器端的实时转录界面
"""

import os
import json
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from threading import Lock
import time

from apps.realtime_transcriber import RealtimeTranscriber
from config.app_config import WEB_CONFIG

# 初始化Flask应用
app = Flask(__name__)
app.config['SECRET_KEY'] = 'vosk_realtime_stt'
socketio = SocketIO(app, cors_allowed_origins="*")

# 全局变量
transcriber = None
thread = None
thread_lock = Lock()


def create_transcriber():
    """创建转录器实例"""
    global transcriber
    try:
        transcriber = RealtimeTranscriber()
        return True
    except Exception as e:
        print(f"创建转录器失败: {e}")
        return False


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/api/status')
def api_status():
    """API状态检查"""
    return jsonify({
        'status': 'ok',
        'transcriber_ready': transcriber is not None,
        'is_transcribing': transcriber.is_transcribing if transcriber else False
    })


@app.route('/api/start', methods=['POST'])
def api_start():
    """开始转录"""
    global transcriber
    
    if transcriber is None:
        if not create_transcriber():
            return jsonify({'success': False, 'error': '转录器初始化失败'})
    
    if transcriber.is_transcribing:
        return jsonify({'success': False, 'error': '转录已在运行中'})
    
    try:
        session_name = request.json.get('session_name')
        transcriber.start_transcription(session_name)
        
        # 启动后台更新线程
        start_background_updates()
        
        return jsonify({'success': True, 'session': transcriber.current_session['name']})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/stop', methods=['POST'])
def api_stop():
    """停止转录"""
    global transcriber
    
    if transcriber is None or not transcriber.is_transcribing:
        return jsonify({'success': False, 'error': '没有正在进行的转录'})
    
    try:
        results = transcriber.stop_transcription()
        return jsonify({'success': True, 'results': results})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/transcript')
def api_transcript():
    """获取转录结果"""
    global transcriber
    
    if transcriber is None:
        return jsonify({'transcript': [], 'is_transcribing': False})
    
    transcript_data = transcriber.get_transcript()
    return jsonify(transcript_data)


@app.route('/api/sessions')
def api_sessions():
    """获取所有会话"""
    global transcriber
    
    if transcriber is None:
        if not create_transcriber():
            return jsonify({'sessions': []})
    
    sessions = transcriber.list_sessions()
    return jsonify({'sessions': sessions})


@app.route('/api/session/<session_name>')
def api_session(session_name):
    """获取特定会话"""
    global transcriber
    
    if transcriber is None:
        if not create_transcriber():
            return jsonify({'error': '转录器未就绪'})
    
    session = transcriber.load_session(session_name)
    if session:
        return jsonify(session)
    else:
        return jsonify({'error': '会话不存在'}), 404


@socketio.on('connect')
def handle_connect():
    """WebSocket连接处理"""
    print('客户端连接')
    emit('status', {'message': '连接成功'})


@socketio.on('disconnect')
def handle_disconnect():
    """WebSocket断开处理"""
    print('客户端断开')


def background_updates():
    """后台更新线程"""
    global transcriber
    
    while True:
        socketio.sleep(0.5)  # 每500毫秒更新一次
        
        if transcriber and transcriber.is_transcribing:
            try:
                updates = transcriber.get_realtime_updates()
                socketio.emit('realtime_update', updates)
            except Exception as e:
                print(f"后台更新错误: {e}")


def start_background_updates():
    """启动后台更新线程"""
    global thread
    
    with thread_lock:
        if thread is None:
            thread = socketio.start_background_task(background_updates)


def main():
    """启动Web服务器"""
    print("启动Vosk实时语音转文字Web界面")
    print(f"访问地址: http://{WEB_CONFIG['host']}:{WEB_CONFIG['port']}")
    
    # 确保模板目录存在
    template_dir = os.path.join(os.path.dirname(__file__), '../templates')
    static_dir = os.path.join(os.path.dirname(__file__), '../static')
    
    app.template_folder = template_dir
    app.static_folder = static_dir
    
    # 启动应用
    socketio.run(
        app,
        host=WEB_CONFIG['host'],
        port=WEB_CONFIG['port'],
        debug=WEB_CONFIG['debug']
    )


if __name__ == '__main__':
    main()
