#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import csv
import json
import requests
from datetime import datetime
import re

def load_env_config():
    """从env文件加载配置"""
    config = {}
    try:
        with open('env', 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    config[key] = value
        return config
    except FileNotFoundError:
        print("错误: 找不到env配置文件")
        return None

def call_deepseek_api(content, api_key):
    """调用DeepSeek API进行文本处理"""
    url = "https://api.deepseek.com/v1/chat/completions"
    
    prompt = f"""
请分析以下滴滴出行行程单的文本内容，并提取出行程信息，按照以下CSV格式整理：

CSV字段要求：
- 序号: 记录编号（数字）
- 车型: 快车/专车/出租车/顺风车/拼车/豪华车
- 上车时间: YYYY-MM-DD HH:MM 格式
- 城市: 出行城市
- 起点: 出发地点
- 终点: 目的地
- 里程: 行程距离（浮点数，单位公里）
- 金额: 费用（浮点数，单位人民币元）

请直接返回CSV格式的数据，包含表头行。注意：
1. 时间格式统一为2025-MM-DD HH:MM
2. 地点名称要清理，去除多余的符号和描述
3. 里程和金额只保留数字
4. 每行一条记录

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
            return result['choices'][0]['message']['content'].strip()
        else:
            print("API响应中没有找到choices字段")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"调用DeepSeek API时发生错误: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"解析API响应时发生错误: {e}")
        return None

def read_markdown_file(file_path):
    """读取Markdown文件内容"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"错误: 找不到文件 {file_path}")
        return None
    except Exception as e:
        print(f"读取文件时发生错误: {e}")
        return None

def save_csv_data(csv_content, output_path):
    """保存CSV数据到文件"""
    try:
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # 清理CSV内容，去除可能的markdown代码块标记
        lines = csv_content.split('\n')
        clean_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('```') and not line.startswith('csv'):
                clean_lines.append(line)
        
        # 写入CSV文件
        with open(output_path, 'w', encoding='utf-8', newline='') as f:
            for line in clean_lines:
                f.write(line + '\n')
        
        print(f"CSV文件已保存到: {output_path}")
        return True
        
    except Exception as e:
        print(f"保存CSV文件时发生错误: {e}")
        return False

def main():
    """主函数"""
    print("开始处理滴滴行程单MD文件...")
    
    # 加载配置
    config = load_env_config()
    if not config:
        return
    
    # 获取DeepSeek API密钥
    api_key = config.get('DEEPSEEK_API_KEY')
    if not api_key:
        print("错误: 在env文件中找不到DEEPSEEK_API_KEY")
        return
    
    # 设置文件路径
    md_file_path = "md/didi.md"
    csv_output_path = "csv/didi.csv"
    
    # 读取Markdown文件
    print(f"读取文件: {md_file_path}")
    md_content = read_markdown_file(md_file_path)
    if not md_content:
        return
    
    # 调用DeepSeek API处理
    print("调用DeepSeek API进行文本处理...")
    csv_content = call_deepseek_api(md_content, api_key)
    if not csv_content:
        print("API调用失败")
        return
    
    # 保存CSV文件
    print("保存处理结果...")
    success = save_csv_data(csv_content, csv_output_path)
    
    if success:
        print("\n任务完成！")
        print(f"输入文件: {md_file_path}")
        print(f"输出文件: {csv_output_path}")
        
        # 显示生成的CSV内容预览
        try:
            with open(csv_output_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                print(f"\n生成的CSV文件预览（前5行）:")
                for i, line in enumerate(lines[:5]):
                    print(f"{i+1}: {line.strip()}")
                if len(lines) > 5:
                    print(f"... 总共{len(lines)}行")
        except:
            pass
    else:
        print("任务失败！")

if __name__ == "__main__":
    main()