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

if __name__ == "__main__":
    PORT = 8001
    
    print("=" * 50)
    print("滴滴出行数据处理系统 - 本地服务器")
    print("=" * 50)
    print(f"启动服务器在端口 {PORT}...")
    print(f"访问地址: http://localhost:{PORT}/didi_processor.html")
    print("按 Ctrl+C 停止服务")
    print("=" * 50)
    
    # 3秒后自动打开浏览器
    Timer(3, open_browser).start()
    
    with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n服务器已停止")
            httpd.shutdown()