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

def open_browser():
    """3秒后自动打开浏览器"""
    webbrowser.open('http://localhost:8001/didi_processor.html')

def find_free_port(start_port=8001):
    """寻找可用端口"""
    import socket
    port = start_port
    while port < start_port + 100:  # 尝试100个端口
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('', port))
                return port
        except OSError:
            port += 1
    raise RuntimeError("无法找到可用端口")

def open_browser_with_port(port):
    """用指定端口打开浏览器"""
    webbrowser.open(f'http://localhost:{port}/didi_processor.html')

if __name__ == "__main__":
    try:
        PORT = find_free_port(8001)
    except RuntimeError as e:
        print(f"错误: {e}")
        exit(1)
    
    print("=" * 50)
    print("滴滴出行数据处理系统 - 本地服务器")
    print("=" * 50)
    print(f"启动服务器在端口 {PORT}...")
    print(f"访问地址: http://localhost:{PORT}/didi_processor.html")
    print("按 Ctrl+C 停止服务")
    print("=" * 50)
    
    # 3秒后自动打开浏览器
    Timer(3, lambda: open_browser_with_port(PORT)).start()
    
    with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n服务器已停止")
            httpd.shutdown()