#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import csv
import json
import requests
import PyPDF2
import pandas as pd
from flask import Flask, request, jsonify, send_file, send_from_directory
from werkzeug.utils import secure_filename
from datetime import datetime
import tempfile
import io

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size

def load_env_config():
    """从env文件和系统环境变量加载配置"""
    config = {}
    
    # 首先从系统环境变量读取
    for key in ['DEEPSEEK_API_KEY', 'DEEPSEEK_API_KEY1', 'DEEPSEEK_API_KEY2', 'FLASK_ENV', 'FLASK_HOST', 'FLASK_PORT', 'STATIC_PORT', 'DOMAIN']:
        value = os.environ.get(key)
        if value:
            config[key] = value
    
    # 然后从env文件读取（会覆盖系统变量）
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'env')
    try:
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    config[key.strip()] = value.strip()
    except FileNotFoundError:
        print(f"警告: 找不到env配置文件 {env_path}，使用系统环境变量")
    
    # 如果没有找到DEEPSEEK_API_KEY，尝试使用备用密钥
    if 'DEEPSEEK_API_KEY' not in config or not config['DEEPSEEK_API_KEY'] or config['DEEPSEEK_API_KEY'] == 'your_deepseek_api_key_here':
        for backup_key in ['DEEPSEEK_API_KEY1', 'DEEPSEEK_API_KEY2']:
            if backup_key in config and config[backup_key]:
                config['DEEPSEEK_API_KEY'] = config[backup_key]
                print(f"使用备用API密钥: {backup_key}")
                break
    
    return config if config else None

def extract_text_from_pdf(pdf_path):
    """从PDF文件中提取文字"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            extracted_text = ""
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                extracted_text += f"\n\n--- 第 {page_num + 1} 页 ---\n\n"
                extracted_text += page_text
            
            return extracted_text
    except Exception as e:
        print(f"PDF提取错误: {e}")
        return None

def call_deepseek_api(content, api_key):
    """调用DeepSeek API进行文本处理"""
    url = "https://api.deepseek.com/v1/chat/completions"
    
    prompt = f"""
请分析以下滴滴出行行程单的文本内容，并提取出行程信息，按照以下JSON格式返回数组：

JSON字段要求：
- 序号: 记录编号（数字）
- 车型: 快车/专车/出租车/顺风车/拼车/豪华车
- 上车时间: YYYY-MM-DD HH:MM 格式
- 周几: 周一/周二/周三/周四/周五/周六/周日
- 城市: 出行城市
- 起点: 出发地点
- 终点: 目的地
- 里程: 行程距离（浮点数，单位公里）
- 金额: 费用（浮点数，单位人民币元）

请直接返回JSON数组格式，不要包含任何其他文字。注意：
1. 时间格式统一为2025-MM-DD HH:MM
2. 地点名称要清理，去除多余的符号和描述
3. 里程和金额只保留数字
4. 每个对象一条记录

文本内容：
{content}
"""

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    data = {
        "model": "deepseek-chat",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.1,
        "max_tokens": 2000
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        if 'choices' in result and len(result['choices']) > 0:
            content = result['choices'][0]['message']['content'].strip()
            # 尝试解析JSON
            try:
                if content.startswith('```json'):
                    content = content.replace('```json', '').replace('```', '').strip()
                elif content.startswith('```'):
                    content = content.replace('```', '').strip()
                
                return json.loads(content)
            except json.JSONDecodeError:
                print("API返回的不是有效JSON格式")
                return None
        else:
            print("API响应中没有找到choices字段")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"调用DeepSeek API时发生错误: {e}")
        return None

def load_customers():
    """加载客户数据"""
    try:
        customers = []
        with open('csv/accdi.csv', 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                customers.append(row)
        return customers
    except Exception as e:
        print(f"加载客户数据错误: {e}")
        return []

@app.route('/')
def index():
    """提供主页"""
    return send_from_directory('.', 'index.html')

@app.route('/api/customers')
def get_customers():
    """获取客户列表"""
    customers = load_customers()
    return jsonify(customers)

@app.route('/api/process-pdf', methods=['POST'])
def process_pdf():
    """处理PDF文件"""
    try:
        # 检查是否有上传的文件
        if 'pdf' in request.files:
            file = request.files['pdf']
            if file.filename != '':
                # 保存上传的文件
                filename = secure_filename(file.filename)
                temp_path = os.path.join(tempfile.gettempdir(), filename)
                file.save(temp_path)
                pdf_path = temp_path
            else:
                # 使用默认文件
                pdf_path = 'Didi.pdf'
        else:
            # 使用默认文件
            pdf_path = 'Didi.pdf'
        
        # 检查文件是否存在
        if not os.path.exists(pdf_path):
            return jsonify({'success': False, 'message': f'PDF文件不存在: {pdf_path}'})
        
        # 提取PDF文字
        extracted_text = extract_text_from_pdf(pdf_path)
        if not extracted_text:
            return jsonify({'success': False, 'message': 'PDF文字提取失败'})
        
        # 加载API配置
        config = load_env_config()
        if not config:
            return jsonify({'success': False, 'message': '配置文件加载失败'})
        
        api_key = config.get('DEEPSEEK_API_KEY')
        if not api_key:
            return jsonify({'success': False, 'message': '找不到DEEPSEEK_API_KEY'})
        
        # 调用API处理
        trip_data = call_deepseek_api(extracted_text, api_key)
        if not trip_data:
            return jsonify({'success': False, 'message': 'API处理失败'})
        
        # 清理临时文件
        if 'pdf' in request.files and os.path.exists(temp_path):
            os.remove(temp_path)
        
        return jsonify({
            'success': True,
            'data': trip_data,
            'message': f'成功处理 {len(trip_data)} 条行程记录'
        })
        
    except Exception as e:
        print(f"处理PDF错误: {e}")
        return jsonify({'success': False, 'message': f'处理失败: {str(e)}'})

@app.route('/api/generate-excel', methods=['POST'])
def generate_excel():
    """生成Excel文件"""
    try:
        data = request.json.get('data', [])
        
        if not data:
            return jsonify({'success': False, 'message': '没有数据可以导出'})
        
        # 创建DataFrame
        df = pd.DataFrame(data)
        
        # 重新排列列的顺序
        columns_order = ['序号', '车型', '上车时间', '周几', '城市', '起点', '终点', '里程', '金额', '客户']
        df = df.reindex(columns=columns_order)
        
        # 生成Excel文件
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='滴滴行程报告', index=False)
            
            # 获取工作表并格式化
            worksheet = writer.sheets['滴滴行程报告']
            
            # 设置列宽
            column_widths = {
                'A': 8,   # 序号
                'B': 10,  # 车型
                'C': 18,  # 上车时间
                'D': 8,   # 周几
                'E': 12,  # 城市
                'F': 30,  # 起点
                'G': 30,  # 终点
                'H': 10,  # 里程
                'I': 10,  # 金额
                'J': 25   # 客户
            }
            
            for col, width in column_widths.items():
                worksheet.column_dimensions[col].width = width
        
        output.seek(0)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f'滴滴行程报告_{timestamp}.xlsx'
        
        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        print(f"生成Excel错误: {e}")
        return jsonify({'success': False, 'message': f'生成Excel失败: {str(e)}'})

@app.errorhandler(413)
def too_large(e):
    return jsonify({'success': False, 'message': '文件太大，请上传小于10MB的文件'})

if __name__ == '__main__':
    # 加载环境配置
    config = load_env_config() or {}
    
    host = config.get('FLASK_HOST', '0.0.0.0')
    port = int(config.get('FLASK_PORT', '8080'))
    debug = config.get('FLASK_ENV', 'production') != 'production'
    
    print("=" * 50)
    print("滴滴出行数据处理系统 - API服务")
    print("=" * 50)
    print(f"启动API服务器...")
    print(f"监听地址: {host}:{port}")
    if config.get('DOMAIN'):
        print(f"域名访问: https://{config.get('DOMAIN')}/api/")
    print("按 Ctrl+C 停止服务")
    print("=" * 50)
    
    app.run(debug=debug, host=host, port=port, threaded=True)