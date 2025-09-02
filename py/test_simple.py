#!/usr/bin/env python3
import re

def test_parse_didi_text():
    text = """滴滴出行账单
快车 2024-01-15 10:30 北京 三里屯-国贸 5.2公里 ¥18.5
专车 2024-01-16 14:20 上海 陆家嘴-虹桥机场 25.8公里 ¥85.0
出租车 2024-01-17 09:15 广州 天河城-白云机场 38.5公里 ¥120.0"""
    
    lines = text.split('\n')
    records = []
    
    for line in lines:
        line = line.strip()
        if not line or '滴滴出行' in line:
            continue
            
        # 模式：车型 日期 时间 城市 起点-终点 距离 金额
        pattern = r'(快车|专车|出租车|顺风车|拼车)\s+(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})\s+(\S+)\s+([^-\s]+)-([^-\s]+)\s+(\d+\.?\d*)(公里|km)\s+¥?(\d+\.?\d*)'
        
        match = re.search(pattern, line)
        if match:
            car_type, date, time, city, start, end, distance, unit, amount = match.groups()
            record = [
                len(records) + 1,  # 序号
                car_type,          # 车型
                f"{date} {time}",  # 上车时间
                city,              # 城市
                start,             # 起点
                end,               # 终点
                distance,          # 里程
                amount             # 金额
            ]
            records.append(record)
            print(f"提取记录: {record}")
        else:
            print(f"无法匹配: {line}")
    
    return records

if __name__ == "__main__":
    records = test_parse_didi_text()
    print(f"\n总共提取到 {len(records)} 条记录")