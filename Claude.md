# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

请使用中文和我对话

## 项目概述
这是一个滴滴出行PDF账单智能处理系统，采用完全本地化架构。系统通过nginx反向代理实现互联网访问，集成DeepSeek AI进行智能数据解析，支持32家客户公司的自动匹配。

## 核心架构

### 本地化部署架构 (2025-09-05最新)
1. **静态文件服务**: start_server.py (端口9001) - 服务主应用和静态资源
2. **API服务**: py/server.py (端口9080) - Flask后端，处理PDF和AI调用
3. **nginx反向代理**: 将https://didi.linapp.fun代理到本地服务
4. **系统监控**: sh/monitor.sh提供服务监控和自动重启

### 关键组件
- **主应用**: didi_processor.html（完整功能，支持DeepSeek AI）
- **静态服务器**: start_server.py（端口9001，支持根路径重定向）
- **API服务器**: py/server.py（Flask后端，端口9080标准化）
- **系统监控**: sh/monitor.sh（服务状态监控和管理）
- **自动测试**: sh/auto_test.sh（系统健康检查）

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

### 系统启动和管理
```bash
# 启动完整系统（推荐）
./sh/monitor.sh start
# 访问: https://didi.linapp.fun 或 http://localhost:9001/didi_processor.html

# 检查服务状态
./sh/monitor.sh status

# 重启所有服务
./sh/monitor.sh restart

# 停止所有服务  
./sh/monitor.sh stop

# 系统健康检查
./sh/auto_test.sh full

# 手动启动服务
python start_server.py  # 静态服务 (端口9001)
python py/server.py     # API服务 (端口9080)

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
