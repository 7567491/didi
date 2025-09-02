# 滴滴数据处理系统部署指南

本文档详细说明如何使用自动化脚本在Linode云服务器上部署滴滴数据处理系统。

## 🚀 快速部署

### 一键部署流程

```bash
# 1. 创建服务器
cd sh
./create_linode.sh

# 2. 等待服务器启动
sleep 90

# 3. 部署应用
./deploy.sh

# 4. 测试访问
curl -I http://服务器IP地址/
```

## 📋 前置要求

### 系统要求
- macOS 或 Linux 系统
- 已安装 `curl`、`jq`、`sshpass`

### 账号要求
- Linode账户和API密钥
- DeepSeek API密钥

### 安装依赖

**macOS:**
```bash
brew install sshpass jq
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install sshpass jq curl
```

## 🔧 配置文件

### env文件配置

确保项目根目录有 `env` 文件，包含以下密钥：

```bash
# Linode API密钥 (亲友账号)
LINODE_API_TOKEN=6be2b0a818c1c828d69e029311f6147e36d98061a5db1d216ca0c71851696494

# DeepSeek API密钥
DEEPSEEK_API_KEY=sk-your-deepseek-api-key-here
```

## 📜 部署脚本详解

### 1. create_linode.sh - 创建服务器

**功能**: 使用Linode API创建新的云服务器

**用法**:
```bash
./create_linode.sh [标签名] [地区] [机型] [镜像]
```

**参数说明**:
- `标签名`: 服务器标签 (默认: didi-processor)
- `地区`: 服务器地区 (默认: ap-south 新加坡)
- `机型`: 服务器配置 (默认: g6-standard-2 即2核4G)
- `镜像`: 操作系统 (默认: linode/ubuntu22.04)

**示例**:
```bash
# 使用默认配置创建
./create_linode.sh

# 自定义配置创建
./create_linode.sh my-didi-server ap-southeast g6-standard-4 linode/ubuntu22.04
```

**输出**: 创建成功后会生成 `server_info.txt` 文件保存服务器信息

### 2. deploy.sh - 部署应用

**功能**: 在服务器上安装和配置滴滴数据处理系统

**用法**:
```bash
./deploy.sh [IP地址] [密码] [用户名]
```

**部署内容**:
- 更新系统并安装依赖 (Python3, pip, nginx)
- 安装Python包 (flask, requests, PyPDF2, pandas, openpyxl)
- 上传应用文件到 `/var/www/didi/`
- 配置Nginx反向代理
- 配置systemd服务自动启动
- 设置防火墙规则

**服务配置**:
- **Nginx**: 端口80，主要Web服务
- **Python服务**: 端口8080，备用访问

### 3. manage_server.sh - 服务器管理

**功能**: 提供服务器运维管理功能

**可用命令**:

```bash
# 查看服务状态
./manage_server.sh status [IP地址]

# 重启所有服务
./manage_server.sh restart [IP地址]

# 查看实时日志
./manage_server.sh logs [IP地址]

# SSH连接服务器
./manage_server.sh ssh [IP地址]

# 显示服务器详细信息
./manage_server.sh info [IP地址]

# 更新应用文件
./manage_server.sh update [IP地址]

# 停止服务
./manage_server.sh stop [IP地址]

# 启动服务
./manage_server.sh start [IP地址]
```

### 4. delete_linode.sh - 删除服务器

**功能**: 安全删除Linode服务器

**用法**:
```bash
./delete_linode.sh [Linode_ID]
```

**安全特性**:
- 显示服务器详细信息
- 需要手动确认 (输入 'yes')
- 自动清理本地配置文件

## 🗂️ 文件结构

部署后的服务器文件结构：

```
/var/www/didi/
├── didi_processor.html    # 主应用页面
├── start_server.py        # Python服务器
├── env                    # API密钥配置
├── Didi.pdf              # 示例PDF文件
├── README.md              # 项目文档
└── csv/
    ├── accdi.csv         # 客户数据
    └── didi.csv          # 处理结果
```

## 🌐 服务配置

### Nginx配置
```nginx
server {
    listen 80;
    server_name _;
    
    location / {
        root /var/www/didi;
        index didi_processor.html;
        try_files $uri $uri/ =404;
        
        add_header Access-Control-Allow-Origin "*";
        add_header Access-Control-Allow-Methods "GET, POST, OPTIONS";
        add_header Access-Control-Allow-Headers "Content-Type";
    }
}
```

### Systemd服务配置
```ini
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
```

## 🔍 常见问题

### Q: 服务器创建失败
**A**: 检查以下项目：
- Linode API密钥是否正确
- 账户余额是否充足
- 地区是否支持所选机型

### Q: 部署失败
**A**: 检查以下项目：
- 服务器是否完全启动 (等待1-2分钟)
- SSH密码是否正确
- 网络连接是否稳定

### Q: 无法访问网站
**A**: 检查以下项目：
```bash
# 检查服务状态
./manage_server.sh status IP地址

# 查看日志
./manage_server.sh logs IP地址

# 检查端口
curl -I http://IP地址/
curl -I http://IP地址:8080/didi_processor.html
```

### Q: API密钥加载失败
**A**: 检查以下项目：
- env文件是否存在
- DEEPSEEK_API_KEY格式是否正确
- 服务器上的env文件是否正确上传

## 📊 成本估算

**Linode g6-standard-2 (2核4G):**
- 小时费用: $0.036
- 月费用: $24.0
- 适合: 轻度到中度使用

**数据传输:**
- 月流量: 4TB (包含)
- 超额费用: $0.01/GB

## 🔒 安全注意事项

1. **API密钥安全**:
   - 不要将API密钥提交到公共代码仓库
   - 定期轮换API密钥
   - 使用最小权限原则

2. **服务器安全**:
   - 定期更新系统安全补丁
   - 考虑设置SSH密钥认证
   - 配置防火墙规则

3. **数据安全**:
   - 定期备份重要数据
   - 确保HTTPS访问 (生产环境)

## 🛠️ 高级配置

### 自定义域名

1. 在域名DNS中添加A记录指向服务器IP
2. 修改Nginx配置中的server_name
3. 配置SSL证书 (推荐Let's Encrypt)

### 性能优化

1. **增加服务器配置**:
   ```bash
   ./create_linode.sh didi-pro ap-south g6-standard-4
   ```

2. **启用Gzip压缩**:
   ```bash
   # 在Nginx配置中添加
   gzip on;
   gzip_types text/css application/javascript;
   ```

3. **配置缓存**:
   ```bash
   # 静态文件缓存
   location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
       expires 1y;
       add_header Cache-Control "public, immutable";
   }
   ```

## 📈 监控和日志

### 查看系统状态
```bash
# 查看服务状态
./manage_server.sh status IP地址

# 查看资源使用
./manage_server.sh info IP地址
```

### 日志管理
```bash
# 实时查看应用日志
./manage_server.sh logs IP地址

# 查看Nginx错误日志
ssh root@IP地址 "tail -f /var/log/nginx/error.log"

# 查看系统日志
ssh root@IP地址 "journalctl -f"
```

## 🔄 维护和更新

### 应用更新
```bash
# 更新应用文件
./manage_server.sh update IP地址

# 重启服务
./manage_server.sh restart IP地址
```

### 系统维护
```bash
# SSH连接到服务器
./manage_server.sh ssh IP地址

# 系统更新
sudo apt update && sudo apt upgrade -y

# 清理日志
sudo journalctl --vacuum-time=7d
```

## 📞 技术支持

如果遇到问题，请检查：
1. 本文档的常见问题部分
2. 服务器日志信息
3. 网络连接状态
4. API密钥有效性

---

**享受自动化部署的便利！** 🎉