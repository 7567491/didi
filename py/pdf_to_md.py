#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import PyPDF2
import os

def extract_text_from_pdf(pdf_path, output_path):
    """
    从PDF文件中提取文字并保存为Markdown格式
    
    Args:
        pdf_path (str): PDF文件路径
        output_path (str): 输出Markdown文件路径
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
            
            # 写入Markdown文件
            with open(output_path, 'w', encoding='utf-8') as md_file:
                md_file.write(f"# Didi PDF 文档内容\n\n")
                md_file.write(f"**来源文件**: {os.path.basename(pdf_path)}\n\n")
                md_file.write(f"**总页数**: {num_pages}\n\n")
                md_file.write("---\n\n")
                md_file.write(extracted_text)
            
            print(f"文字提取完成！已保存到: {output_path}")
            return True
            
    except FileNotFoundError:
        print(f"错误: 找不到PDF文件 {pdf_path}")
        return False
    except Exception as e:
        print(f"处理PDF时发生错误: {str(e)}")
        return False

def main():
    # 设置文件路径
    pdf_path = "Didi.pdf"
    md_output_path = "md/didi.md"
    
    # 检查PDF文件是否存在
    if not os.path.exists(pdf_path):
        print(f"错误: PDF文件 {pdf_path} 不存在")
        return
    
    # 确保输出目录存在
    os.makedirs(os.path.dirname(md_output_path), exist_ok=True)
    
    # 执行文字提取
    success = extract_text_from_pdf(pdf_path, md_output_path)
    
    if success:
        print("PDF文字提取任务完成！")
    else:
        print("PDF文字提取任务失败！")

if __name__ == "__main__":
    main()