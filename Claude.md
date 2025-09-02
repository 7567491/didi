# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

请使用中文和我对话

## 项目架构
这是一个滴滴出行PDF账单智能处理系统，支持本地和云端部署。

### 目录结构
- csv文件放在./csv （处理结果和客户数据）
- pdf文件放在./pdf  
- 脚本文件放在./py （核心处理脚本）
- md文件放在./md
- html文件放在./html
- excel文件放在./xlsx
- 部署脚本放在./sh （Linode云端部署）

## 常用命令

### 本地开发
```bash
# 启动本地服务器
python start_server.py
# 访问: http://localhost:8001/didi_processor.html

# 安装依赖
pip install -r requirements.txt

# PDF处理
python py/pdf2csv.py input.pdf output.csv
```

### 云端部署  
```bash
# 创建Linode服务器
cd sh && ./create_linode.sh [标签] [地区] [配置]

# 自动部署应用
./deploy.sh [IP] [密码] [用户名] 

# 服务器管理
./manage_server.sh status [IP]
./manage_server.sh restart [IP] 
./manage_server.sh logs [IP]
```

## 技术架构
- **前端**: 纯HTML/JS，使用PDF.js和XLSX.js，主应用为didi_processor.html
- **后端**: Python HTTP Server（本地8001端口，云端8080端口）
- **AI处理**: DeepSeek API智能解析PDF内容
- **云部署**: Linode + Nginx（80端口）+ Systemd服务管理

## API配置
系统使用多个云平台API，主要配置在env文件中：
- DeepSeek API: 智能数据处理
- Linode API: 云服务器管理
- GitHub API: 代码仓库操作

## 数据流程
PDF上传 → PDF.js解析 → DeepSeek AI处理 → 数据表格化 → 客户匹配 → Excel导出
