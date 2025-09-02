#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import numpy as np

def process_guangdong_customers():
    """处理广东地区客户数据，提取收入最大的30家客户"""
    
    # 读取CSV文件
    df = pd.read_csv('./csv/acc-rev8.csv')
    
    # 筛选广东地区的客户（Primary State/Province列包含"guangdong"或"Guangdong"）
    guangdong_df = df[df['Primary State/Province'].str.contains('guangdong|Guangdong', case=False, na=False)]
    
    # 获取最近3个月的收入列（2025年5月、6月、7月）
    recent_months = ['收入_2025年5月', '收入_2025年6月', '收入_2025年7月']
    
    # 计算最近3个月平均收入
    guangdong_df = guangdong_df.copy()
    guangdong_df['最近3个月平均收入'] = guangdong_df[recent_months].replace(0, np.nan).mean(axis=1, skipna=True)
    
    # 处理NaN值，将其设为0
    guangdong_df['最近3个月平均收入'] = guangdong_df['最近3个月平均收入'].fillna(0)
    
    # 按收入排序并选择前30家客户
    top_30 = guangdong_df.nlargest(30, '最近3个月平均收入')
    
    # 提取城市信息（从Primary Street地址中提取）
    def extract_city(row):
        if pd.notna(row['Primary  Street']):
            street = str(row['Primary  Street'])
            # 尝试提取常见的城市信息
            if 'Shenzhen' in street or '深圳' in street:
                return 'Shenzhen'
            elif 'Guangzhou' in street or '广州' in street:
                return 'Guangzhou'
            elif 'Dongguan' in street or '东莞' in street:
                return 'Dongguan'
            elif 'Foshan' in street or '佛山' in street:
                return 'Foshan'
            elif 'Zhuhai' in street or '珠海' in street:
                return 'Zhuhai'
        
        # 如果地址中没有明确城市，根据客户名推断
        customer_name = str(row['Customer_Name']).upper()
        if 'SHENZHEN' in customer_name:
            return 'Shenzhen'
        elif 'GUANGZHOU' in customer_name:
            return 'Guangzhou'
        elif 'HONG KONG' in customer_name or 'HONGKONG' in customer_name:
            return 'Hong Kong'
        else:
            return 'Guangdong'  # 默认为广东
    
    top_30_copy = top_30.copy()
    top_30_copy['城市'] = top_30_copy.apply(extract_city, axis=1)
    
    # 创建输出数据框
    output_df = pd.DataFrame({
        '英文客户名': top_30_copy['Customer_Name'],
        '所在城市': top_30_copy['城市'],
        '最近3个月平均收入': top_30_copy['最近3个月平均收入'].round().astype(int)
    })
    
    # 保存到CSV文件
    output_df.to_csv('./csv/accdi.csv', index=False, encoding='utf-8-sig')
    
    print(f"成功处理了{len(guangdong_df)}家广东地区客户")
    print(f"生成了收入最大的30家客户数据到 accdi.csv")
    
    return output_df

if __name__ == "__main__":
    result = process_guangdong_customers()
    print("\n前10家客户预览:")
    print(result.head(10))