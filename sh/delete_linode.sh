#!/bin/bash

# Linode服务器删除脚本
# 使用方法: ./delete_linode.sh [Linode_ID]

set -e

# 从env文件读取API密钥
if [ ! -f "../env" ]; then
    echo "❌ 错误: 找不到../env文件，请确保文件存在"
    exit 1
fi

API_TOKEN=$(grep "LINODE_API_TOKEN=" ../env | tail -1 | cut -d'=' -f2)
if [ -z "$API_TOKEN" ]; then
    echo "❌ 错误: 在env文件中找不到LINODE_API_TOKEN"
    exit 1
fi

# 参数解析
if [ -f "../server_info.txt" ]; then
    source ../server_info.txt
    LINODE_ID=${1:-$LINODE_ID}
else
    LINODE_ID=${1}
fi

if [ -z "$LINODE_ID" ]; then
    echo "❌ 错误: 请提供Linode ID"
    echo "用法: ./delete_linode.sh <Linode_ID>"
    echo ""
    echo "查看现有服务器:"
    curl -s -H "Authorization: Bearer $API_TOKEN" \
        https://api.linode.com/v4/linode/instances | \
        jq -r '.data[] | select(.tags[] | contains("didi")) | "ID: \(.id), 标签: \(.label), IP: \(.ipv4[0]), 状态: \(.status)"'
    exit 1
fi

echo "🗑️ 准备删除Linode服务器..."
echo "📋 服务器ID: $LINODE_ID"

# 获取服务器信息
echo "📡 获取服务器信息..."
RESPONSE=$(curl -s -H "Authorization: Bearer $API_TOKEN" \
    https://api.linode.com/v4/linode/instances/$LINODE_ID)

if echo "$RESPONSE" | jq -e '.id' > /dev/null 2>&1; then
    LABEL=$(echo "$RESPONSE" | jq -r '.label')
    IP_ADDRESS=$(echo "$RESPONSE" | jq -r '.ipv4[0]')
    STATUS=$(echo "$RESPONSE" | jq -r '.status')
    
    echo "   标签: $LABEL"
    echo "   IP地址: $IP_ADDRESS"
    echo "   状态: $STATUS"
    echo ""
    
    # 确认删除
    read -p "⚠️ 确定要删除这台服务器吗? (输入 'yes' 确认): " CONFIRM
    
    if [ "$CONFIRM" != "yes" ]; then
        echo "❌ 操作已取消"
        exit 0
    fi
    
    echo "🗑️ 正在删除服务器..."
    
    # 删除服务器
    DELETE_RESPONSE=$(curl -s -X DELETE -H "Authorization: Bearer $API_TOKEN" \
        https://api.linode.com/v4/linode/instances/$LINODE_ID)
    
    if [ -z "$DELETE_RESPONSE" ] || [ "$DELETE_RESPONSE" = "{}" ]; then
        echo "✅ 服务器删除成功!"
        echo "   ID: $LINODE_ID"
        echo "   标签: $LABEL"
        echo "   IP: $IP_ADDRESS"
        
        # 清理本地文件
        if [ -f "../server_info.txt" ]; then
            rm -f ../server_info.txt
            echo "🧹 已清理本地服务器信息文件"
        fi
        
    else
        echo "❌ 删除失败!"
        echo "错误信息:"
        echo "$DELETE_RESPONSE" | jq -r '.errors[]?.reason // "未知错误"'
        exit 1
    fi
else
    echo "❌ 找不到指定的服务器 (ID: $LINODE_ID)"
    echo "错误信息:"
    echo "$RESPONSE" | jq -r '.errors[]?.reason // "服务器不存在"'
    exit 1
fi