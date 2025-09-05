#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import http.server
import socketserver
import os
import webbrowser
from threading import Timer

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # 添加CORS头部以允许跨域请求
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_GET(self):
        # 如果访问根路径，重定向到didi_processor.html
        if self.path == '/':
            self.send_response(302)
            self.send_header('Location', '/didi_processor.html')
            self.end_headers()
            return
        
        # 其他请求使用默认处理
        super().do_GET()

def load_env_config():
    """从env文件加载配置"""
    config = {}
    try:
        with open('env', 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    config[key.strip()] = value.strip()
        return config
    except FileNotFoundError:
        print("错误: 找不到env配置文件")
        return {}

def open_browser():
    """3秒后自动打开浏览器"""
    config = load_env_config()
    port = config.get('STATIC_PORT', '8001')
    webbrowser.open(f'http://localhost:{port}/didi_processor.html')

if __name__ == "__main__":
    # 加载配置
    config = load_env_config()
    PORT = int(config.get('STATIC_PORT', '8001'))
    DOMAIN = config.get('DOMAIN', '')
    
    print("=" * 50)
    print("滴滴出行数据处理系统 - 静态服务")
    print("=" * 50)
    print(f"启动静态服务器在端口 {PORT}...")
    if DOMAIN:
        print(f"域名访问: https://{DOMAIN}")
    print(f"本地访问: http://localhost:{PORT}/didi_processor.html")
    print("按 Ctrl+C 停止服务")
    print("=" * 50)
    
    # 只在本地开发时自动打开浏览器
    if not DOMAIN:
        Timer(3, open_browser).start()
    
    with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n服务器已停止")
            httpd.shutdown()