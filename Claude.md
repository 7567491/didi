# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

请使用中文和我对话

## 项目概述
这是一个滴滴出行PDF账单智能处理系统，支持本地和云端部署。系统采用前后端分离架构，前端使用纯HTML/JS实现，后端使用Python提供API服务。

## 核心架构

### 双模式架构
1. **纯前端模式**: didi_processor.html直接在浏览器中运行，通过start_server.py提供静态文件服务
2. **API服务模式**: py/server.py提供Flask API服务，支持文件上传和AI处理

### 关键组件
- **主应用**: didi_processor.html（推荐使用，功能最完整）
- **本地服务器**: start_server.py（端口8001，自动打开浏览器）  
- **API服务器**: py/server.py（Flask后端，处理PDF上传和AI调用）
- **部署工具**: sh/目录下的Linode自动化部署脚本

### 文件组织
```
didi/
├── didi_processor.html    # 主应用（推荐入口）
├── start_server.py        # 本地静态服务器
├── py/
│   ├── server.py         # Flask API服务器
│   ├── pdf2csv.py        # PDF批量处理脚本
│   └── process_*.py      # 数据处理脚本
├── csv/
│   ├── accdi.csv         # 客户数据（重要：用于下拉匹配）
│   └── *.csv             # 处理结果
└── sh/                   # Linode部署脚本
```

## 常用命令

### 本地开发
```bash
# 快速启动（推荐）
python start_server.py
# 自动访问: http://localhost:8001/didi_processor.html

# 安装依赖
pip install -r requirements.txt

# 运行Flask API服务器
python py/server.py

# 批量PDF处理
python py/pdf2csv.py input.pdf output.csv
```

### 云端部署
```bash
# Linode服务器创建和部署
cd sh && ./create_linode.sh [标签] [地区] [配置]
./deploy.sh [IP] [密码] [用户名]

# 服务器管理
./manage_server.sh status [IP]
./manage_server.sh restart [IP] 
./manage_server.sh logs [IP]
```

### 测试命令
```bash
# 简单功能测试
python py/test_simple.py

# 文本处理测试
python py/test_with_text.py
```

## API配置
系统支持多个API，配置存储在env文件中：
- **DeepSeek API**: DEEPSEEK_API_KEY1, DEEPSEEK_API_KEY2（智能PDF解析）
- **Linode API**: 云服务器管理
- **GitHub API**: 代码仓库操作

## 核心数据流程
1. **PDF上传** → PDF.js客户端解析 
2. **文本提取** → DeepSeek API智能处理
3. **数据结构化** → 表格展示和客户匹配
4. **Excel导出** → SheetJS生成下载文件

## 部署架构
### 本地部署
- Python HTTP服务器（8001端口）
- 纯前端处理，无需数据库

### 云端部署（Linode）
- Nginx代理（80端口）→ Python服务（8080端口）
- Systemd服务管理
- 自动CORS配置

## 关键文件说明
- **accdi.csv**: 客户数据文件，包含客户名、城市、收入信息，直接影响前端下拉选择功能
- **env**: API密钥配置，系统自动读取DEEPSEEK_API_KEY
- **xlsx.full.min.js**: Excel生成库，支持客户端导出功能
