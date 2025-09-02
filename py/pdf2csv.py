#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
滴滴出行PDF账单转CSV脚本
专门提取：序号、车型、上车时间、城市、起点、终点、里程、金额
"""

import sys
import os
import argparse
import pandas as pd
import tabula
import fitz  # PyMuPDF
from io import StringIO
import csv
import re
from datetime import datetime

def extract_didi_data_with_tabula(pdf_path, output_path):
    """使用tabula-py提取滴滴PDF账单数据"""
    try:
        # 提取所有页面的表格
        tables = tabula.read_pdf(pdf_path, pages='all', multiple_tables=True)
        
        if not tables:
            print("未在PDF中检测到表格数据")
            return False
        
        all_records = []
        
        for table in tables:
            # 处理每个表格
            records = process_didi_table(table)
            all_records.extend(records)
        
        if not all_records:
            print("未能提取到有效的出行记录")
            return False
        
        # 创建DataFrame并保存
        df = pd.DataFrame(all_records, columns=['序号', '车型', '上车时间', '城市', '起点', '终点', '里程', '金额'])
        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        print(f"成功提取 {len(all_records)} 条出行记录，已保存到: {output_path}")
        return True
        
    except Exception as e:
        print(f"tabula提取失败: {e}")
        return False

def process_didi_table(table):
    """处理滴滴表格数据"""
    records = []
    
    for index, row in table.iterrows():
        try:
            # 跳过表头和空行
            if pd.isna(row).all() or any(str(val).strip() in ['序号', '车型', '时间', '起点', '终点'] for val in row if pd.notna(val)):
                continue
            
            # 提取各字段
            record = extract_record_from_row(row, index + 1)
            if record:
                records.append(record)
                
        except Exception as e:
            print(f"处理行数据时出错: {e}")
            continue
    
    return records

def extract_didi_data_from_text(pdf_path, output_path):
    """从PDF文本中提取滴滴出行数据"""
    try:
        # 使用PyMuPDF提取文本
        doc = fitz.open(pdf_path)
        all_text = ""
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            all_text += page.get_text() + "\n"
        
        doc.close()
        
        if not all_text.strip():
            print("无法提取PDF文本内容")
            return False
        
        print(f"提取到的文本内容：\n{all_text[:500]}...")  # 显示前500字符用于调试
        
        records = parse_didi_text(all_text)
        
        if not records:
            print("未能从文本中提取到出行记录")
            return False
        
        # 保存为CSV
        with open(output_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['序号', '车型', '上车时间', '城市', '起点', '终点', '里程', '金额'])
            writer.writerows(records)
            
        print(f"成功提取 {len(records)} 条出行记录，已保存到: {output_path}")
        return True
        
    except Exception as e:
        print(f"文本提取失败: {e}")
        return False

def parse_didi_text(text):
    """解析滴滴文本数据 - 简化版本"""
    records = []
    lines = text.split('\n')
    table_started = False
    
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue
            
        # 检测表格开始
        if '序号' in line and '车型' in line and '上车时间' in line:
            table_started = True
            continue
            
        if not table_started:
            continue
            
        # 解析表格行数据 - 数字开头的行是新记录
        if re.match(r'^\d+$', line):
            # 简化的记录提取
            record = extract_simple_record(line, i, lines)
            if record:
                records.append(record)
                print(f"提取记录: {record}")
    
    return records

def extract_simple_record(seq_num, start_index, lines):
    """简化的记录提取 - 按固定顺序提取字段"""
    # 初始化记录
    record = [seq_num, '', '', '深圳市', '', '', '', '']
    
    # 从序号后开始提取
    i = start_index + 1
    location_data = []
    
    while i < len(lines):
        line = lines[i].strip()
        
        # 遇到下一个序号就停止
        if re.match(r'^\d+$', line) and i > start_index + 1:
            break
            
        if not line:
            i += 1
            continue
            
        # 提取车型
        if not record[1] and any(car in line for car in ['快车', '专车', '出租车', '顺风车', '拼车']):
            record[1] = line
        
        # 提取时间
        elif not record[2] and re.search(r'\d{2}-\d{2}', line):
            # 查找下一行的分钟和星期
            time_match = re.search(r'(\d{2}-\d{2})\s+(\d{1,2}):', line)
            if time_match and i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                day_match = re.search(r'(\d{2})\s+(周[一二三四五六日])', next_line)
                if day_match:
                    date, hour = time_match.groups()
                    minute, weekday = day_match.groups()
                    record[2] = f"2025-{date} {hour.zfill(2)}:{minute} {weekday}"
                    i += 1  # 跳过下一行
        
        # 跳过城市行
        elif line in ['深圳', '市']:
            pass
            
        # 收集地点、里程和金额数据
        elif line not in ['页码：1/2', '页码：2/2', '起点', '终点', '里程[公里]', '金额[元]', '备注']:
            location_data.append(line)
        
        i += 1
    
    # 处理收集到的地点、里程、金额数据
    extract_location_distance_amount(record, location_data)
    
    return record if record[1] and record[2] else None

def extract_location_distance_amount(record, data_lines):
    """从收集的数据行中提取地点、里程和金额"""
    
    for line in data_lines:
        # 金额（优先识别，避免与里程混淆）
        if re.match(r'^\d+\.\d{2}$', line) and not record[7]:
            record[7] = line
            continue
            
        # 里程
        if re.match(r'^\d+\.?\d*$', line) and not record[6]:
            value = float(line)
            if value < 100:  # 里程通常小于100
                record[6] = line
                continue
        
        # 地点信息
        if '|' in line:
            parts = line.split('|')
            if len(parts) >= 2:
                if not record[4]:  # 起点
                    record[4] = parts[0].strip()
                if not record[5]:  # 终点
                    record[5] = parts[1].strip()
        elif not record[4] and len(line) > 2:
            # 如果还没有起点，设为起点
            record[4] = line
        elif not record[5] and len(line) > 2:
            # 如果有起点但没有终点，设为终点
            record[5] = line

def extract_complete_record(seq_num, start_index, lines):
    """从序号行开始，提取一个完整的记录"""
    record = [seq_num, '', '', '深圳市', '', '', '', '']  # 序号、车型、时间、城市、起点、终点、里程、金额
    
    # 预期的字段顺序和处理
    field_order = [
        'car_type',      # 车型
        'date_time',     # 日期时间 
        'minute_day',    # 分钟+星期
        'city_part1',    # 深圳
        'city_part2',    # 市
        'locations',     # 起点终点（可能多行）
        'distance',      # 里程
        'amount'         # 金额
    ]
    
    current_index = start_index + 1
    field_index = 0
    location_lines = []
    collecting_locations = False
    
    while current_index < len(lines) and field_index < len(field_order):
        line = lines[current_index].strip()
        
        if not line:
            current_index += 1
            continue
            
        # 如果遇到下一个记录的序号，停止
        if re.match(r'^\d+$', line) and current_index > start_index + 1:
            break
            
        current_field = field_order[field_index]
        
        if current_field == 'car_type':
            if any(car in line for car in ['快车', '专车', '出租车', '顺风车', '拼车', '豪华车']):
                record[1] = line
                field_index += 1
                
        elif current_field == 'date_time':
            if re.search(r'\d{2}-\d{2}', line):
                date_time = line
                # 查找下一行的分钟和星期
                if current_index + 1 < len(lines):
                    next_line = lines[current_index + 1].strip()
                    if re.search(r'\d{2}\s+周[一二三四五六日]', next_line):
                        time_match = re.search(r'(\d{2}-\d{2})\s+(\d{1,2}):', line)
                        day_match = re.search(r'(\d{2})\s+(周[一二三四五六日])', next_line)
                        if time_match and day_match:
                            date, hour = time_match.groups()
                            minute, weekday = day_match.groups()
                            record[2] = f"2025-{date} {hour.zfill(2)}:{minute} {weekday}"
                            current_index += 1  # 跳过分钟+星期行
                field_index += 1
                
        elif current_field == 'minute_day':
            field_index += 1  # 已在上一步处理
            
        elif current_field == 'city_part1':
            if '深圳' in line:
                field_index += 1
                
        elif current_field == 'city_part2':
            if line == '市':
                field_index += 1
                collecting_locations = True
                
        elif current_field == 'locations':
            if collecting_locations:
                # 检查是否是里程行
                if re.match(r'^\d+\.?\d*$', line):
                    value = float(line)
                    if value < 100:  # 里程通常小于100
                        # 处理收集到的地点行
                        process_location_lines(record, location_lines)
                        record[6] = line
                        field_index += 1
                        collecting_locations = False
                    else:  # 可能是金额，继续收集地点
                        location_lines.append(line)
                elif re.match(r'^\d+\.\d{2}$', line):  # 金额格式
                    # 处理收集到的地点行
                    process_location_lines(record, location_lines)
                    record[7] = line
                    field_index = len(field_order)  # 完成
                    break
                else:
                    # 收集地点行
                    location_lines.append(line)
                    
        elif current_field == 'distance':
            if re.match(r'^\d+\.?\d*$', line):
                value = float(line)
                if value < 100:
                    record[6] = line
                    field_index += 1
                    
        elif current_field == 'amount':
            if re.match(r'^\d+\.\d{2}$', line):
                record[7] = line
                field_index += 1
                
        current_index += 1
    
    # 处理最后收集的地点信息
    if location_lines and not record[4]:
        process_location_lines(record, location_lines)
    
    # 验证记录完整性
    if record[1] and record[2]:  # 至少有车型和时间
        return record
    return None

def process_location_lines(record, location_lines):
    """处理地点行，提取起点和终点"""
    all_text = ' '.join(location_lines)
    
    # 查找包含|的行
    for line in location_lines:
        if '|' in line:
            parts = line.split('|')
            if len(parts) >= 2:
                if not record[4]:  # 起点
                    record[4] = parts[0].strip()
                if not record[5]:  # 终点
                    record[5] = parts[1].strip()
                return
    
    # 如果没有|分隔符，尝试其他方法
    if len(location_lines) >= 2:
        # 第一个作为起点，最后一个作为终点
        record[4] = location_lines[0]
        record[5] = location_lines[-1]
    elif len(location_lines) == 1:
        # 只有一行，尝试找出起点终点的分界
        line = location_lines[0]
        if '到' in line:
            parts = line.split('到')
            if len(parts) == 2:
                record[4] = parts[0].strip()
                record[5] = parts[1].strip()
        else:
            record[4] = line

def parse_table_line(line):
    """解析表格行，提取基本信息"""
    record = {}
    
    # 尝试提取：序号 车型 日期时间 城市
    parts = line.split()
    if len(parts) >= 4:
        # 序号
        if parts[0].isdigit():
            record['序号'] = parts[0]
        
        # 车型
        for part in parts[1:]:
            if any(car_type in part for car_type in ['快车', '专车', '出租车', '顺风车', '拼车', '豪华车']):
                record['车型'] = part
                break
        
        # 日期时间匹配 
        time_pattern = r'(\d{2}-\d{2})\s+(\d{2}):\s*(\d{2})'
        time_match = re.search(time_pattern, line)
        if time_match:
            date, hour, minute = time_match.groups()
            record['上车时间'] = f"2025-{date} {hour}:{minute}"
        
        # 城市
        if '深圳' in line:
            record['城市'] = '深圳市'
        elif '北京' in line:
            record['城市'] = '北京市'
        elif '上海' in line:
            record['城市'] = '上海市'
        elif '广州' in line:
            record['城市'] = '广州市'
    
    return record

def update_record_from_line(record, line, line_index, all_lines):
    """从后续行更新记录信息"""
    print(f"处理行: {line}")
    
    # 提取车型
    for car_type in ['快车', '专车', '出租车', '顺风车', '拼车', '豪华车']:
        if car_type in line:
            record['车型'] = car_type
            return  # 处理车型后直接返回
    
    # 提取日期时间 - 格式：07-01 10: 或 07-02 11:
    time_pattern = r'(\d{2}-\d{2})\s+(\d{1,2}):'
    time_match = re.search(time_pattern, line)
    if time_match:
        date, hour = time_match.groups()
        # 找下一行获取分钟和星期
        if line_index + 1 < len(all_lines):
            next_line = all_lines[line_index + 1].strip()
            # 匹配格式：57 周二 或 43 周三
            time_day_match = re.search(r'^(\d{2})\s+(周[一二三四五六日])', next_line)
            if time_day_match:
                minute, weekday = time_day_match.groups()
                record['上车时间'] = f"2025-{date} {hour.zfill(2)}:{minute} {weekday}"
            else:
                # 如果没有星期信息，只提取分钟
                minute_match = re.search(r'^(\d{2})', next_line)
                if minute_match:
                    minute = minute_match.group(1)
                    record['上车时间'] = f"2025-{date} {hour.zfill(2)}:{minute}"
        return  # 处理时间后直接返回
    
    # 处理分钟和星期的行 - 这些行不应该被处理为地点
    if re.match(r'^\d{2}\s+周[一二三四五六日]$', line):
        return  # 直接跳过，这些已经在时间处理中合并了
    
    # 提取城市
    if '深圳' in line:
        record['城市'] = '深圳市'
        return
    elif '北京' in line:
        record['城市'] = '北京市'
        return
    elif '上海' in line:
        record['城市'] = '上海市'
        return
    elif '广州' in line:
        record['城市'] = '广州市'
        return
    
    # 处理"市"这种单独的行
    if line == '市':
        return
    
    # 检查是否是里程或金额（优先处理，避免被误认为地点）
    if re.match(r'^\d+\.\d{2}$', line) and not record.get('金额'):
        record['金额'] = line
        return
    elif re.match(r'^\d+\.?\d?$', line) and not record.get('里程'):
        value = float(line)
        if value < 100:
            record['里程'] = line
        return
    
    # 起点终点提取逻辑 - 只处理真正的地点行
    if is_valid_location_line(line):
        if '|' in line:
            # 处理包含|的行（起点|终点格式）
            parts = line.split('|')
            if len(parts) >= 2:
                if not record.get('起点'):
                    record['起点'] = parts[0].strip()
                if not record.get('终点'):
                    record['终点'] = parts[1].strip()
        else:
            # 处理不包含|的地点行
            if not record.get('起点'):
                # 尝试合并跨行的起点
                combined_location = line
                if line_index + 1 < len(all_lines):
                    next_candidate = all_lines[line_index + 1].strip()
                    if is_valid_location_line(next_candidate) and '|' not in next_candidate and not re.match(r'^\d+\.?\d*$', next_candidate):
                        combined_location = line + next_candidate
                record['起点'] = combined_location
            elif not record.get('终点'):
                record['终点'] = line

def is_valid_location_line(line):
    """判断是否是有效的地点行"""
    # 排除明显不是地点的行
    if (re.match(r'^\d+\.?\d*$', line) or  # 纯数字
        re.match(r'^\d{2}\s+周[一二三四五六日]', line) or  # 时间+星期
        re.search(r'\d{2}-\d{2}', line) or  # 日期
        line in ['市', '页码：1/2', '页码：2/2', '起点', '终点', '备注'] or  # 无关内容
        '公里' in line or '金额' in line or  # 表头
        any(car in line for car in ['快车', '专车', '出租车', '顺风车', '拼车']) or  # 车型
        any(city in line for city in ['深圳', '北京', '上海', '广州'])):  # 城市单独出现
        return False
    
    # 地点行至少要有3个字符
    return len(line.strip()) > 2

def is_location_line(line):
    """判断是否是地点行"""
    # 排除非地点行
    if (re.match(r'^\d+\.?\d*$', line) or  # 纯数字
        re.match(r'^周[一二三四五六日]', line) or  # 星期
        '公里' in line or '金额' in line or '备注' in line or  # 表头
        any(car in line for car in ['快车', '专车', '出租车', '顺风车', '拼车']) or  # 车型
        any(city in line for city in ['深圳', '北京', '上海', '广州']) or  # 城市
        re.search(r'\d{2}-\d{2}', line) or  # 日期
        line in ['市', '页码：1/2', '页码：2/2', '起点', '终点']):  # 其他无关内容
        return False
    return len(line.strip()) > 2  # 至少3个字符

def handle_location_extraction(record, line, line_index, all_lines):
    """处理地点信息提取"""
    # 处理包含|的行（起点|终点格式）
    if '|' in line:
        parts = line.split('|')
        if len(parts) >= 2:
            start_part = parts[0].strip()
            end_part = parts[1].strip()
            
            # 处理起点
            if not record.get('起点'):
                # 检查是否需要合并前面的行
                start_point = get_complete_location(start_part, line_index, all_lines, 'before')
                record['起点'] = start_point
            
            # 处理终点 
            if not record.get('终点'):
                # 检查是否需要合并后面的行
                end_point = get_complete_location(end_part, line_index, all_lines, 'after')
                record['终点'] = end_point
    else:
        # 处理不包含|的地点行 - 更谨慎的策略
        if not record.get('起点'):
            # 收集连续的地点行作为起点
            start_point = collect_consecutive_location_lines(line, line_index, all_lines)
            record['起点'] = start_point
        elif not record.get('终点'):
            # 如果已有起点，当前地点行作为终点
            end_point = collect_consecutive_location_lines(line, line_index, all_lines)
            record['终点'] = end_point

def get_complete_location(location_part, line_index, all_lines, direction):
    """获取完整的地点信息（处理跨行）"""
    if direction == 'before':
        # 检查前面的行是否是地点的开始部分
        for i in range(max(0, line_index - 3), line_index):
            prev_line = all_lines[i].strip()
            if is_location_line(prev_line) and '|' not in prev_line:
                return prev_line + location_part
    elif direction == 'after':
        # 检查后面的行是否是地点的继续部分
        for i in range(line_index + 1, min(line_index + 3, len(all_lines))):
            next_line = all_lines[i].strip()
            if is_location_line(next_line) and '|' not in next_line and not re.match(r'^\d+\.?\d*$', next_line):
                return location_part + next_line
    
    return location_part

def collect_consecutive_location_lines(start_line, start_index, all_lines):
    """收集连续的地点行"""
    location_parts = [start_line]
    
    # 向后查找连续的地点行
    for i in range(start_index + 1, min(start_index + 3, len(all_lines))):
        next_line = all_lines[i].strip()
        if is_location_line(next_line) and '|' not in next_line:
            location_parts.append(next_line)
        else:
            break
    
    return ''.join(location_parts)

def create_record_from_dict(record_dict):
    """从字典创建记录列表"""
    if not record_dict.get('序号'):
        return None
        
    record = [
        record_dict.get('序号', ''),
        record_dict.get('车型', ''),
        record_dict.get('上车时间', ''),
        record_dict.get('城市', ''),
        record_dict.get('起点', ''),
        record_dict.get('终点', ''),
        record_dict.get('里程', ''),
        record_dict.get('金额', '')
    ]
    
    # 至少要有序号、车型、时间中的一个
    if any(record[i] for i in [0, 1, 2]):
        return record
    
    return None

def parse_line_data(line, patterns):
    """解析单行数据"""
    data = {}
    
    # 提取时间
    time_match = re.search(patterns['time'], line)
    if time_match:
        data['time'] = time_match.group(1)
    
    # 提取金额
    money_match = re.search(patterns['money'], line)
    if money_match:
        data['amount'] = money_match.group(1)
    
    # 提取里程
    distance_match = re.search(patterns['distance'], line)
    if distance_match:
        data['distance'] = distance_match.group(1)
    
    # 提取车型
    car_match = re.search(patterns['car_type'], line)
    if car_match:
        data['car_type'] = car_match.group(1)
    
    # 提取起点终点
    if '-' in line and not re.search(r'\d{4}-\d{2}-\d{2}', line):
        parts = line.split('-')
        if len(parts) >= 2:
            data['start'] = parts[0].strip()
            data['end'] = parts[1].strip()
    
    return data

def extract_record_from_row(row, index):
    """从表格行中提取记录"""
    try:
        # 转换为字符串列表
        row_data = [str(val) if pd.notna(val) else '' for val in row]
        
        record = [
            index,  # 序号
            '',     # 车型
            '',     # 上车时间
            '',     # 城市
            '',     # 起点
            '',     # 终点
            '',     # 里程
            ''      # 金额
        ]
        
        # 尝试从行数据中识别各字段
        for cell in row_data:
            cell = str(cell).strip()
            if not cell or cell == 'nan':
                continue
            
            # 识别车型
            if any(car_type in cell for car_type in ['快车', '专车', '出租车', '顺风车', '拼车']):
                record[1] = cell
            
            # 识别时间
            elif re.search(r'\d{4}-\d{2}-\d{2}|\d{2}-\d{2}|\d{2}:\d{2}', cell):
                record[2] = cell
            
            # 识别金额
            elif re.search(r'¥?\d+\.?\d*', cell) and '公里' not in cell:
                record[7] = re.search(r'(\d+\.?\d*)', cell).group(1)
            
            # 识别里程
            elif '公里' in cell or 'km' in cell:
                distance_match = re.search(r'(\d+\.?\d*)', cell)
                if distance_match:
                    record[6] = distance_match.group(1)
            
            # 识别地点（包含"-"的通常是起点-终点）
            elif '-' in cell and not re.search(r'\d{4}-\d{2}-\d{2}', cell):
                parts = cell.split('-')
                if len(parts) >= 2:
                    record[4] = parts[0].strip()  # 起点
                    record[5] = parts[1].strip()  # 终点
        
        # 如果关键字段不为空，返回记录
        if any(record[i] for i in [1, 2, 4, 5, 7]):  # 车型、时间、起点、终点、金额至少有一个
            return record
        
        return None
        
    except Exception as e:
        print(f"处理记录时出错: {e}")
        return None

def finalize_record(data, index):
    """完善记录数据"""
    record = [
        index + 1,  # 序号
        data.get('car_type', ''),  # 车型
        data.get('time', ''),      # 上车时间
        '',                        # 城市（通常需要从起点推断）
        data.get('start', ''),     # 起点
        data.get('end', ''),       # 终点
        data.get('distance', ''),  # 里程
        data.get('amount', '')     # 金额
    ]
    
    # 如果有起点信息，尝试推断城市
    if record[4]:
        # 简单的城市推断逻辑
        for city in ['北京', '上海', '广州', '深圳', '杭州', '南京', '成都', '重庆']:
            if city in record[4]:
                record[3] = city
                break
    
    return record if any(record[i] for i in [1, 2, 4, 5, 7]) else None

def main():
    parser = argparse.ArgumentParser(description='提取滴滴出行PDF账单数据转换为CSV格式')
    parser.add_argument('input_pdf', help='输入的滴滴PDF账单文件路径')
    parser.add_argument('-o', '--output', help='输出的CSV文件路径（可选）')
    parser.add_argument('--text-mode', action='store_true', 
                       help='使用文本提取模式（默认优先使用表格提取）')
    
    args = parser.parse_args()
    
    # 检查输入文件
    if not os.path.exists(args.input_pdf):
        print(f"错误: 找不到文件 {args.input_pdf}")
        sys.exit(1)
        
    if not args.input_pdf.lower().endswith('.pdf'):
        print("错误: 输入文件必须是PDF格式")
        sys.exit(1)
    
    # 确定输出文件路径
    if args.output:
        output_path = args.output
    else:
        # 使用源文件名（不包含路径），输出到csv目录
        base_name = os.path.splitext(os.path.basename(args.input_pdf))[0]
        output_path = f"csv/{base_name}.csv"
    
    print(f"开始提取滴滴出行数据: {args.input_pdf} -> {output_path}")
    print("提取字段: 序号、车型、上车时间、城市、起点、终点、里程、金额")
    
    success = False
    
    if args.text_mode:
        # 仅使用文本提取模式
        success = extract_didi_data_from_text(args.input_pdf, output_path)
    else:
        # 优先尝试表格提取
        success = extract_didi_data_with_tabula(args.input_pdf, output_path)
        
        # 如果表格提取失败，尝试文本提取
        if not success:
            print("尝试使用文本提取模式...")
            success = extract_didi_data_from_text(args.input_pdf, output_path)
    
    if success:
        print("数据提取完成！")
        print(f"CSV文件已保存: {output_path}")
        print("包含字段: 序号、车型、上车时间、城市、起点、终点、里程、金额")
    else:
        print("提取失败，请检查PDF文件是否为滴滴出行账单格式")
        sys.exit(1)

if __name__ == "__main__":
    main()