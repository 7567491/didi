#!/usr/bin/env python3
import fitz

# 直接从文本文件创建测试
text_content = """滴滴出行账单
快车 2024-01-15 10:30 北京 三里屯-国贸 5.2公里 ¥18.5
专车 2024-01-16 14:20 上海 陆家嘴-虹桥机场 25.8公里 ¥85.0
出租车 2024-01-17 09:15 广州 天河城-白云机场 38.5公里 ¥120.0"""

# 创建简单的PDF
import fitz

doc = fitz.open()  # 新建PDF
page = doc.new_page()  # 新页面

# 插入文本（中文）
font = fitz.Font("china-s")  # 使用中文字体
text_rect = fitz.Rect(50, 50, 550, 750)
page.insert_textbox(text_rect, text_content, fontsize=12, fontname="china-s")

# 保存PDF
doc.save("test_didi.pdf")
doc.close()

print("已创建test_didi.pdf文件")