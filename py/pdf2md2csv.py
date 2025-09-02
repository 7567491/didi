#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import csv
import json
import requests
import PyPDF2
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

def extract_text_from_pdf(pdf_path, md_output_path):
    """
    从PDF文件中提取文字并保存为Markdown格式
    
    Args:
        pdf_path (str): PDF文件路径
        md_output_path (str): 输出Markdown文件路径
    
    Returns:
        str: 提取的文本内容
    """
    try:
        # 打开PDF文件
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            # 获取PDF总页数
            num_pages = len(pdf_reader.pages)
            print(f"PDF文件共有 {num_pages} 页")
            
            # 提取所有文字
            extracted_text = ""
            
            for page_num in range(num_pages):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                
                # 添加页面分隔符
                extracted_text += f"\n\n--- 第 {page_num + 1} 页 ---\n\n"
                extracted_text += page_text
                
                print(f"已处理第 {page_num + 1} 页")
            
            # 确保输出目录存在
            os.makedirs(os.path.dirname(md_output_path), exist_ok=True)
            
            # 写入Markdown文件
            with open(md_output_path, 'w', encoding='utf-8') as md_file:
                md_file.write(f"# Didi PDF 文档内容\n\n")
                md_file.write(f"**来源文件**: {os.path.basename(pdf_path)}\n\n")
                md_file.write(f"**总页数**: {num_pages}\n\n")
                md_file.write("---\n\n")
                md_file.write(extracted_text)
            
            print(f"PDF文字提取完成！已保存到: {md_output_path}")
            return extracted_text
            
    except FileNotFoundError:
        print(f"错误: 找不到PDF文件 {pdf_path}")
        return None
    except Exception as e:
        print(f"处理PDF时发生错误: {str(e)}")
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
- 周几: 周一/周二/周三/周四/周五/周六/周日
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
        print("正在调用DeepSeek API处理文本...")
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
    print("=" * 50)
    print("PDF → Markdown → CSV 处理流程开始")
    print("=" * 50)
    
    # 设置文件路径
    pdf_path = "Didi.pdf"
    md_path = "md/didi.md"
    csv_path = "csv/didi.csv"
    
    # 步骤1: 检查PDF文件是否存在
    if not os.path.exists(pdf_path):
        print(f"错误: PDF文件 {pdf_path} 不存在")
        return
    
    # 步骤2: 提取PDF文字到Markdown
    print(f"\n步骤1: 从 {pdf_path} 提取文字...")
    extracted_text = extract_text_from_pdf(pdf_path, md_path)
    if not extracted_text:
        print("PDF文字提取失败！")
        return
    
    # 步骤3: 加载配置
    print(f"\n步骤2: 加载API配置...")
    config = load_env_config()
    if not config:
        return
    
    # 获取DeepSeek API密钥
    api_key = config.get('DEEPSEEK_API_KEY')
    if not api_key:
        print("错误: 在env文件中找不到DEEPSEEK_API_KEY")
        return
    
    # 步骤4: 调用API处理文本
    print(f"\n步骤3: 使用DeepSeek API处理文本...")
    csv_content = call_deepseek_api(extracted_text, api_key)
    if not csv_content:
        print("API调用失败")
        return
    
    # 步骤5: 保存CSV文件
    print(f"\n步骤4: 保存CSV文件...")
    success = save_csv_data(csv_content, csv_path)
    
    if success:
        print("\n" + "=" * 50)
        print("处理完成！")
        print("=" * 50)
        print(f"源文件: {pdf_path}")
        print(f"中间文件: {md_path}")
        print(f"目标文件: {csv_path}")
        
        # 显示生成的CSV内容预览
        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                print(f"\n生成的CSV文件预览:")
                print("-" * 50)
                for i, line in enumerate(lines[:6]):
                    print(f"{line.strip()}")
                if len(lines) > 6:
                    print(f"... 总共{len(lines)}行数据")
                print("-" * 50)
        except Exception as e:
            print(f"读取CSV预览时出错: {e}")
    else:
        print("处理失败！")

if __name__ == "__main__":
    main()