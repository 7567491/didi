#!/bin/bash

# 滴滴数据处理系统部署脚本
# 使用方法: ./deploy.sh [IP地址] [密码] [用户名]

set -e  # 遇到错误立即退出

# 参数解析
if [ -f "../server_info.txt" ]; then
    source ../server_info.txt
    SERVER_IP=${1:-$SERVER_IP}
    SERVER_PASS=${2:-$SERVER_PASS}
    SERVER_USER=${3:-$SERVER_USER}
else
    SERVER_IP=${1:-"139.162.46.225"}
    SERVER_PASS=${2:-"DiDi@Proc2024!"}
    SERVER_USER=${3:-"root"}
fi

if [ -z "$SERVER_IP" ]; then
    echo "❌ 错误: 请提供服务器IP地址"
    echo "用法: ./deploy.sh <IP地址> [密码] [用户名]"
    exit 1
fi

echo "🚀 开始部署滴滴数据处理系统到 Linode 服务器..."
echo "📋 部署信息:"
echo "   服务器IP: $SERVER_IP"
echo "   用户名: $SERVER_USER"
echo "   密码: [已隐藏]"
echo ""

# 检查依赖
if ! command -v sshpass &> /dev/null; then
    echo "❌ 错误: 需要安装sshpass"
    echo "安装方法: brew install sshpass (macOS) 或 sudo apt install sshpass (Ubuntu)"
    exit 1
fi

# 检查必要文件
REQUIRED_FILES=("../didi_processor.html" "../start_server.py" "../Didi.pdf" "../csv/accdi.csv")
for file in "${REQUIRED_FILES[@]}"; do
    if [ ! -f "$file" ]; then
        echo "❌ 错误: 找不到必要文件 $file"
        exit 1
    fi
done

# 检查env文件并创建部署版本
if [ ! -f "../env" ]; then
    echo "❌ 错误: 找不到../env文件"
    exit 1
fi

DEEPSEEK_KEY=$(grep "DEEPSEEK_API_KEY=" ../env | head -1 | cut -d'=' -f2)
if [ -z "$DEEPSEEK_KEY" ]; then
    echo "❌ 错误: 在env文件中找不到DEEPSEEK_API_KEY"
    exit 1
fi

# 创建部署用的env文件
echo "DEEPSEEK_API_KEY=$DEEPSEEK_KEY" > /tmp/deploy_env

echo "✅ 环境检查通过"
echo ""

# 测试SSH连接
echo "📡 测试服务器连接..."
sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP "echo '服务器连接成功'"

if [ $? -ne 0 ]; then
    echo "❌ 无法连接到服务器，请检查网络或密码"
    exit 1
fi

# 更新系统并安装必要软件
echo "📦 更新系统并安装必要软件..."
sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'EOF'
apt update
apt install -y python3 python3-pip nginx curl
pip3 install flask requests PyPDF2 pandas openpyxl
EOF

# 创建应用目录
echo "📁 创建应用目录..."
sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP "mkdir -p /var/www/didi"

# 上传必要文件
echo "📤 上传应用文件..."
sshpass -p "$SERVER_PASS" scp -o StrictHostKeyChecking=no ../didi_processor.html $SERVER_USER@$SERVER_IP:/var/www/didi/
sshpass -p "$SERVER_PASS" scp -o StrictHostKeyChecking=no ../start_server.py $SERVER_USER@$SERVER_IP:/var/www/didi/
sshpass -p "$SERVER_PASS" scp -o StrictHostKeyChecking=no /tmp/deploy_env $SERVER_USER@$SERVER_IP:/var/www/didi/env
sshpass -p "$SERVER_PASS" scp -o StrictHostKeyChecking=no ../Didi.pdf $SERVER_USER@$SERVER_IP:/var/www/didi/
sshpass -p "$SERVER_PASS" scp -o StrictHostKeyChecking=no ../README.md $SERVER_USER@$SERVER_IP:/var/www/didi/

# 上传CSV目录
sshpass -p "$SERVER_PASS" scp -r -o StrictHostKeyChecking=no ../csv/ $SERVER_USER@$SERVER_IP:/var/www/didi/

# 清理临时文件
rm -f /tmp/deploy_env

# 配置Nginx
echo "🌐 配置Nginx..."
sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'EOF'
cat > /etc/nginx/sites-available/didi << 'NGINX_CONFIG'
server {
    listen 80;
    server_name _;
    
    location / {
        root /var/www/didi;
        index didi_processor.html;
        try_files $uri $uri/ =404;
        
        # 允许跨域访问
        add_header Access-Control-Allow-Origin "*";
        add_header Access-Control-Allow-Methods "GET, POST, OPTIONS";
        add_header Access-Control-Allow-Headers "Content-Type";
    }
    
    # 处理PDF文件
    location ~ \.(pdf|csv|env)$ {
        root /var/www/didi;
        add_header Access-Control-Allow-Origin "*";
    }
}
NGINX_CONFIG

ln -sf /etc/nginx/sites-available/didi /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl reload nginx
EOF

# 启动Python服务器（备用）
echo "🐍 配置Python服务器..."
sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'EOF'
cd /var/www/didi

# 修改start_server.py端口避免冲突
sed -i 's/PORT = 8001/PORT = 8080/' start_server.py

# 创建systemd服务
cat > /etc/systemd/system/didi-server.service << 'SERVICE_CONFIG'
[Unit]
Description=Didi Data Processor Server
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/var/www/didi
ExecStart=/usr/bin/python3 start_server.py
Restart=always

[Install]
WantedBy=multi-user.target
SERVICE_CONFIG

systemctl daemon-reload
systemctl enable didi-server
systemctl start didi-server
EOF

echo "✅ 部署完成！"
echo "🌐 访问地址："
echo "   主要访问: http://$SERVER_IP/"
echo "   备用访问: http://$SERVER_IP:8080/didi_processor.html"
echo ""
echo "📋 服务器信息："
echo "   IP地址: $SERVER_IP"
echo "   用户名: $SERVER_USER"
echo "   密码: $SERVER_PASS"
echo "   地区: 新加坡"
echo "   配置: 2核4G"
echo ""
echo "🔧 管理命令："
echo "   SSH连接: ssh root@$SERVER_IP"
echo "   查看日志: systemctl status didi-server"
echo "   重启服务: systemctl restart didi-server"