#!/bin/bash

# 滴滴数据处理系统 - 主控制脚本
# 使用方法: ./didi.sh [命令] [参数...]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# 显示帮助信息
show_help() {
    cat << EOF
🚗 滴滴数据处理系统 - 主控制脚本

用法: ./didi.sh <命令> [参数...]

📋 可用命令:

部署管理:
  create [标签] [地区] [机型]     创建新的Linode服务器
  deploy [IP] [密码]             部署应用到服务器
  delete [Linode_ID]             删除Linode服务器

服务管理:
  status [IP]                    查看服务状态
  restart [IP]                   重启服务
  start [IP]                     启动服务
  stop [IP]                      停止服务
  logs [IP]                      查看实时日志
  update [IP]                    更新应用文件

服务器管理:
  ssh [IP]                       SSH连接到服务器
  info [IP]                      显示服务器详细信息

工具命令:
  list                          列出所有Linode服务器
  test [IP]                     测试服务器连通性
  backup [IP]                   备份服务器数据
  help                          显示此帮助信息

📖 示例:
  ./didi.sh create                     # 创建默认配置服务器
  ./didi.sh deploy 139.162.46.225     # 部署到指定IP
  ./didi.sh status                     # 查看当前服务器状态
  ./didi.sh logs                       # 查看当前服务器日志

📚 详细文档: 
  查看 ../deploy.md 获取完整部署指南

EOF
}

# 获取服务器IP (从server_info.txt或参数)
get_server_ip() {
    if [ -f "$PROJECT_DIR/server_info.txt" ]; then
        source "$PROJECT_DIR/server_info.txt"
        echo "${1:-$SERVER_IP}"
    else
        echo "${1}"
    fi
}

# 检查必要工具
check_dependencies() {
    local missing_tools=()
    
    if ! command -v curl &> /dev/null; then
        missing_tools+=("curl")
    fi
    
    if ! command -v jq &> /dev/null; then
        missing_tools+=("jq")
    fi
    
    if ! command -v sshpass &> /dev/null; then
        missing_tools+=("sshpass")
    fi
    
    if [ ${#missing_tools[@]} -ne 0 ]; then
        echo "❌ 缺少必要工具: ${missing_tools[*]}"
        echo "请安装: brew install ${missing_tools[*]} (macOS)"
        echo "或: sudo apt install ${missing_tools[*]} (Ubuntu)"
        exit 1
    fi
}

# 主命令处理
COMMAND=${1}
shift || true  # 移除第一个参数，剩余参数传递给子脚本

case $COMMAND in
    "create")
        check_dependencies
        echo "🚀 创建Linode服务器..."
        cd "$SCRIPT_DIR"
        ./create_linode.sh "$@"
        ;;
    
    "deploy")
        check_dependencies
        echo "📦 部署应用..."
        cd "$SCRIPT_DIR"
        ./deploy.sh "$@"
        ;;
    
    "delete")
        check_dependencies
        echo "🗑️ 删除服务器..."
        cd "$SCRIPT_DIR"
        ./delete_linode.sh "$@"
        ;;
    
    "status"|"restart"|"start"|"stop"|"logs"|"ssh"|"info"|"update")
        check_dependencies
        SERVER_IP=$(get_server_ip "$1")
        if [ -z "$SERVER_IP" ]; then
            echo "❌ 错误: 无法确定服务器IP地址"
            echo "请提供IP地址或确保server_info.txt文件存在"
            exit 1
        fi
        echo "🔧 服务器管理: $COMMAND"
        cd "$SCRIPT_DIR"
        ./manage_server.sh "$COMMAND" "$SERVER_IP"
        ;;
    
    "list")
        check_dependencies
        echo "📋 列出所有Linode服务器..."
        
        if [ ! -f "$PROJECT_DIR/env" ]; then
            echo "❌ 错误: 找不到env文件"
            exit 1
        fi
        
        API_TOKEN=$(grep "LINODE_API_TOKEN=" "$PROJECT_DIR/env" | tail -1 | cut -d'=' -f2)
        if [ -z "$API_TOKEN" ]; then
            echo "❌ 错误: 在env文件中找不到LINODE_API_TOKEN"
            exit 1
        fi
        
        echo "所有Linode服务器:"
        curl -s -H "Authorization: Bearer $API_TOKEN" \
            https://api.linode.com/v4/linode/instances | \
            jq -r '.data[] | "ID: \(.id), 标签: \(.label), IP: \(.ipv4[0]), 状态: \(.status), 地区: \(.region)"'
        
        echo ""
        echo "带有didi标签的服务器:"
        curl -s -H "Authorization: Bearer $API_TOKEN" \
            https://api.linode.com/v4/linode/instances | \
            jq -r '.data[] | select(.tags[] | contains("didi")) | "ID: \(.id), 标签: \(.label), IP: \(.ipv4[0]), 状态: \(.status)"'
        ;;
    
    "test")
        SERVER_IP=$(get_server_ip "$1")
        if [ -z "$SERVER_IP" ]; then
            echo "❌ 错误: 请提供服务器IP地址"
            exit 1
        fi
        
        echo "🔍 测试服务器连通性: $SERVER_IP"
        echo ""
        
        echo "📡 Ping测试..."
        if ping -c 3 "$SERVER_IP" > /dev/null 2>&1; then
            echo "✅ Ping通过"
        else
            echo "❌ Ping失败"
        fi
        
        echo ""
        echo "🌐 HTTP测试..."
        if curl -s -I "http://$SERVER_IP/" | head -1 | grep -q "200"; then
            echo "✅ HTTP访问正常"
        else
            echo "❌ HTTP访问失败"
        fi
        
        echo ""
        echo "🐍 Python服务测试..."
        if curl -s -I "http://$SERVER_IP:8080/" | head -1 | grep -q "200"; then
            echo "✅ Python服务正常"
        else
            echo "❌ Python服务异常"
        fi
        ;;
    
    "backup")
        check_dependencies
        SERVER_IP=$(get_server_ip "$1")
        if [ -z "$SERVER_IP" ]; then
            echo "❌ 错误: 请提供服务器IP地址"
            exit 1
        fi
        
        if [ ! -f "$PROJECT_DIR/server_info.txt" ]; then
            echo "❌ 错误: 找不到server_info.txt文件"
            exit 1
        fi
        
        source "$PROJECT_DIR/server_info.txt"
        
        BACKUP_DIR="$PROJECT_DIR/backup/$(date +%Y%m%d_%H%M%S)"
        mkdir -p "$BACKUP_DIR"
        
        echo "💾 备份服务器数据到: $BACKUP_DIR"
        
        # 备份应用文件
        sshpass -p "$SERVER_PASS" scp -r -o StrictHostKeyChecking=no \
            "$SERVER_USER@$SERVER_IP:/var/www/didi/" "$BACKUP_DIR/"
        
        # 备份配置文件
        sshpass -p "$SERVER_PASS" scp -o StrictHostKeyChecking=no \
            "$SERVER_USER@$SERVER_IP:/etc/nginx/sites-available/didi" \
            "$BACKUP_DIR/nginx_didi.conf" 2>/dev/null || true
        
        sshpass -p "$SERVER_PASS" scp -o StrictHostKeyChecking=no \
            "$SERVER_USER@$SERVER_IP:/etc/systemd/system/didi-server.service" \
            "$BACKUP_DIR/didi-server.service" 2>/dev/null || true
        
        echo "✅ 备份完成: $BACKUP_DIR"
        ;;
    
    "help"|"--help"|"-h")
        show_help
        ;;
    
    "")
        echo "❌ 错误: 请提供命令"
        echo "运行 './didi.sh help' 查看可用命令"
        exit 1
        ;;
    
    *)
        echo "❌ 未知命令: $COMMAND"
        echo "运行 './didi.sh help' 查看可用命令"
        exit 1
        ;;
esac