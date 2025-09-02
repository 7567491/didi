#!/bin/bash

# 服务器管理脚本
# 使用方法: ./manage_server.sh [命令] [IP地址]

set -e

# 从server_info.txt读取服务器信息
if [ -f "../server_info.txt" ]; then
    source ../server_info.txt
    SERVER_IP=${2:-$SERVER_IP}
    SERVER_PASS=${SERVER_PASS}
    SERVER_USER=${SERVER_USER:-"root"}
else
    SERVER_IP=${2}
    SERVER_PASS="DiDi@Proc2024!"
    SERVER_USER="root"
fi

COMMAND=${1}

if [ -z "$COMMAND" ] || [ -z "$SERVER_IP" ]; then
    echo "用法: ./manage_server.sh <命令> [IP地址]"
    echo ""
    echo "可用命令:"
    echo "  status    - 查看服务状态"
    echo "  restart   - 重启服务"
    echo "  logs      - 查看服务日志"
    echo "  ssh       - SSH连接到服务器"
    echo "  info      - 显示服务器信息"
    echo "  update    - 更新应用文件"
    echo "  stop      - 停止服务"
    echo "  start     - 启动服务"
    exit 1
fi

echo "🔧 服务器管理 - $COMMAND"
echo "📡 服务器: $SERVER_IP"
echo ""

case $COMMAND in
    "status")
        echo "📊 查看服务状态..."
        sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'EOF'
echo "=== Nginx 服务状态 ==="
systemctl status nginx --no-pager -l
echo ""
echo "=== Didi 服务状态 ==="
systemctl status didi-server --no-pager -l
echo ""
echo "=== 磁盘使用情况 ==="
df -h /var/www/didi
echo ""
echo "=== 内存使用情况 ==="
free -h
EOF
        ;;
    
    "restart")
        echo "🔄 重启所有服务..."
        sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'EOF'
systemctl restart nginx
systemctl restart didi-server
echo "✅ 服务重启完成"
EOF
        ;;
    
    "logs")
        echo "📋 查看服务日志 (按Ctrl+C退出)..."
        sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP "journalctl -u didi-server -f"
        ;;
    
    "ssh")
        echo "🔗 连接到服务器..."
        echo "密码: $SERVER_PASS"
        ssh $SERVER_USER@$SERVER_IP
        ;;
    
    "info")
        echo "📋 服务器信息..."
        sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'EOF'
echo "=== 系统信息 ==="
uname -a
echo ""
echo "=== 服务端口监听 ==="
netstat -tlnp | grep -E ':80|:8080'
echo ""
echo "=== 应用文件 ==="
ls -la /var/www/didi/
echo ""
echo "=== 服务状态简览 ==="
systemctl is-active nginx didi-server
EOF
        ;;
    
    "update")
        echo "🔄 更新应用文件..."
        
        # 检查必要文件
        REQUIRED_FILES=("../didi_processor.html" "../start_server.py")
        for file in "${REQUIRED_FILES[@]}"; do
            if [ ! -f "$file" ]; then
                echo "❌ 错误: 找不到必要文件 $file"
                exit 1
            fi
        done
        
        # 上传更新的文件
        sshpass -p "$SERVER_PASS" scp -o StrictHostKeyChecking=no ../didi_processor.html $SERVER_USER@$SERVER_IP:/var/www/didi/
        sshpass -p "$SERVER_PASS" scp -o StrictHostKeyChecking=no ../start_server.py $SERVER_USER@$SERVER_IP:/var/www/didi/
        
        # 重启服务
        sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'EOF'
systemctl restart didi-server
systemctl reload nginx
echo "✅ 应用更新完成"
EOF
        ;;
    
    "stop")
        echo "⏹️ 停止服务..."
        sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'EOF'
systemctl stop didi-server
systemctl stop nginx
echo "✅ 服务已停止"
EOF
        ;;
    
    "start")
        echo "▶️ 启动服务..."
        sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'EOF'
systemctl start nginx
systemctl start didi-server
echo "✅ 服务已启动"
EOF
        ;;
    
    *)
        echo "❌ 未知命令: $COMMAND"
        echo "运行 ./manage_server.sh 查看可用命令"
        exit 1
        ;;
esac