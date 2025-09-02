#!/bin/bash

# Linode服务器创建脚本
# 使用方法: ./create_linode.sh [标签名] [地区] [机型] [镜像]

set -e  # 遇到错误立即退出

# 默认参数
DEFAULT_LABEL="didi-processor"
DEFAULT_REGION="ap-south"  # 新加坡
DEFAULT_TYPE="g6-standard-2"  # 2C4G
DEFAULT_IMAGE="linode/ubuntu22.04"
DEFAULT_ROOT_PASS="DiDi@Proc2024!"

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
LABEL=${1:-$DEFAULT_LABEL}
REGION=${2:-$DEFAULT_REGION}
TYPE=${3:-$DEFAULT_TYPE}
IMAGE=${4:-$DEFAULT_IMAGE}
ROOT_PASS=${5:-$DEFAULT_ROOT_PASS}

echo "🚀 开始创建Linode服务器..."
echo "📋 配置信息:"
echo "   标签: $LABEL"
echo "   地区: $REGION"
echo "   机型: $TYPE"
echo "   镜像: $IMAGE"
echo ""

# 创建临时JSON文件
JSON_FILE="/tmp/linode_config_$(date +%s).json"
cat > "$JSON_FILE" << EOF
{
  "label": "$LABEL",
  "region": "$REGION",
  "type": "$TYPE",
  "image": "$IMAGE",
  "tags": ["didi"],
  "root_pass": "$ROOT_PASS",
  "booted": true
}
EOF

echo "📡 正在创建服务器..."

# 调用Linode API
RESPONSE=$(curl -s -X POST -H "Authorization: Bearer $API_TOKEN" \
    -H "Content-Type: application/json" \
    -d @"$JSON_FILE" \
    https://api.linode.com/v4/linode/instances)

# 清理临时文件
rm -f "$JSON_FILE"

# 检查是否创建成功
if echo "$RESPONSE" | jq -e '.id' > /dev/null 2>&1; then
    LINODE_ID=$(echo "$RESPONSE" | jq -r '.id')
    IP_ADDRESS=$(echo "$RESPONSE" | jq -r '.ipv4[0]')
    
    echo "✅ 服务器创建成功!"
    echo "📋 服务器信息:"
    echo "   ID: $LINODE_ID"
    echo "   IP: $IP_ADDRESS"
    echo "   用户名: root"
    echo "   密码: $ROOT_PASS"
    echo ""
    echo "⏳ 服务器正在启动中，请等待1-2分钟后再进行部署..."
    echo ""
    echo "🔧 下一步操作:"
    echo "   等待服务器启动: sleep 90"
    echo "   执行部署: ./deploy.sh $IP_ADDRESS $ROOT_PASS"
    
    # 保存服务器信息到文件
    cat > ../server_info.txt << EOF
LINODE_ID=$LINODE_ID
SERVER_IP=$IP_ADDRESS
SERVER_USER=root
SERVER_PASS=$ROOT_PASS
CREATED_TIME=$(date)
EOF
    echo "📝 服务器信息已保存到 server_info.txt"
    
else
    echo "❌ 服务器创建失败!"
    echo "错误信息:"
    echo "$RESPONSE" | jq -r '.errors[]?.reason // "未知错误"'
    exit 1
fi