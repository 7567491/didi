# 滴滴出行数据处理系统

一个纯前端的PDF数据处理工具，能够智能解析滴滴出行PDF文件，提取行程数据，并生成Excel报告。

## ✨ 主要特性

- 🖥️ **纯前端架构** - 无需后端服务器，直接在浏览器中运行
- 📄 **PDF智能解析** - 使用PDF.js提取PDF文字内容
- 🤖 **AI数据处理** - 集成DeepSeek API智能解析行程信息
- 📊 **Excel报告生成** - 一键导出格式化的Excel文件
- 🎯 **客户关联** - 自动匹配客户信息，支持下拉选择
- 📱 **响应式设计** - 支持桌面和移动设备
- ⚡ **智能进度条** - 自适应进度显示，优秀的用户体验


部署完成！

我已经成功使用Linode
API在新加坡区域创建了服务器并部署了滴滴数据处理系统。

📋 部署详情

🖥️ 服务器信息

- IP地址: 139.162.46.225
- 地区: 新加坡 (ap-south)
- 配置: 2核4G (g6-standard-2)
- 标签: didi
- 系统: Ubuntu 22.04 LTS

🌐 访问地址

- 主要访问: http://139.162.46.225/
- 备用访问: http://139.162.46.225:8080/didi_processor.html

🔧 已部署文件

- ✅ didi_processor.html - 主要应用页面
- ✅ env - 仅包含DeepSeek API密钥
- ✅ Didi.pdf - 示例PDF文件
- ✅ csv/ - 客户数据目录
- ✅ README.md - 项目文档
- ✅ start_server.py - Python服务器

🚀 运行状态

- ✅ Nginx服务正常运行 (端口80)
- ✅ Python服务正常运行 (端口8080)
- ✅ 跨域访问已配置
- ✅ API密钥自动加载测试通过

🔑 管理信息

SSH连接
ssh root@139.162.46.225
密码: DiDi@Proc2024!

服务管理命令

# 查看服务状态

systemctl status nginx
systemctl status didi-server

# 重启服务

systemctl restart nginx
systemctl restart didi-server

# 查看日志

journalctl -u didi-server -f

🧪 系统测试

系统已经可以正常访问，具备以下功能：

1. 📄 PDF文件上传和解析
2. 🤖 DeepSeek API智能数据处理
3. 📊 交互式数据展示和客户匹配
4. 📥 Excel文件生成和下载
5. 📱 响应式移动端适配

现在您可以通过浏览器访问 http://139.162.46.225/
开始使用滴滴数据处理系统了！

## 🚀 快速开始

### 1. 环境准备

确保您有：

- Python 3.7+
- DeepSeek API密钥

### 2. 配置API密钥

在项目根目录创建或编辑 `env` 文件：

```
DEEPSEEK_API_KEY=sk-your-api-key-here
```

### 3. 启动服务

```bash
# 安装依赖（如果使用Python脚本）
pip install -r requirements.txt

# 启动本地服务器
python start_server.py
```

服务器将自动在 `http://localhost:8001` 启动并打开浏览器。

### 4. 使用系统

1. **上传PDF文件** - 选择滴滴出行的PDF文件
2. **智能处理** - 系统自动解析PDF并调用AI处理
3. **客户匹配** - 为每条行程选择对应的客户
4. **导出Excel** - 一键生成格式化的Excel报告

## 📋 数据格式

系统处理的CSV数据包含以下字段：


| 字段名   | 类型     | 说明                  |
| -------- | -------- | --------------------- |
| 序号     | 数字     | 行程记录编号          |
| 车型     | 文本     | 快车/专车/出租车等    |
| 上车时间 | 日期时间 | YYYY-MM-DD HH:MM 格式 |
| 周几     | 文本     | 周一到周日            |
| 城市     | 文本     | 出行城市              |
| 起点     | 文本     | 出发地点              |
| 终点     | 文本     | 目的地                |
| 里程     | 浮点数   | 距离（公里）          |
| 金额     | 浮点数   | 费用（人民币元）      |
| 客户     | 文本     | 关联的客户名称        |

## 🗂️ 项目结构

```
didi/
├── README.md              # 项目说明文档
├── didi_processor.html    # 主要的处理页面（推荐使用）
├── start_server.py        # 本地服务器启动脚本
├── env                    # API密钥配置文件
├── Didi.pdf              # 示例PDF文件
├── csv/
│   ├── accdi.csv         # 客户数据
│   └── didi.csv          # 处理结果示例
└── requirements.txt       # Python依赖包
```

## 🔧 系统要求

- **浏览器**: Chrome 80+, Firefox 75+, Safari 13+
- **Python**: 3.7+ (仅用于本地服务器)
- **网络**: 需要访问DeepSeek API

## 🎯 技术架构

- **前端**: 纯HTML/CSS/JavaScript
- **PDF处理**: PDF.js
- **AI服务**: DeepSeek API
- **Excel生成**: SheetJS (xlsx.js)
- **本地服务**: Python HTTP服务器

## ⚙️ 配置选项

### API配置

系统会自动从 `env` 文件读取以下配置：

```bash
DEEPSEEK_API_KEY=sk-your-api-key-here
```

### 客户数据

客户信息存储在 `csv/accdi.csv` 文件中，包含：

- 英文客户名
- 所在城市
- 最近3个月平均收入

## 🔍 使用说明

### 处理流程

1. **PDF上传** - 选择滴滴出行PDF文件
2. **文本提取** - 自动解析PDF内容
3. **AI处理** - 调用DeepSeek API解析行程数据
4. **数据展示** - 在表格中显示解析结果
5. **客户匹配** - 为每条记录选择对应客户
6. **Excel导出** - 生成格式化的Excel文件

### 进度指示

系统提供智能进度显示：

- 📄 PDF解析（0-15%）
- ⚙️ 准备请求（15-25%）
- 🤖 AI处理（25-85%）
- 📋 结果解析（85-100%）

## 📊 示例数据

处理后的数据示例：

```csv
序号,车型,上车时间,周几,城市,起点,终点,里程,金额,客户
1,专车,2025-07-01 10:57,周二,深圳市,宝安机场,湖北大厦,30.8,107.10,TENCENT
2,快车,2025-07-02 11:43,周三,深圳市,湖北大厦,蛇口邮轮中心,20.9,77.10,SHENZHEN ZEGO
```

## 🚨 注意事项

1. **API密钥安全** - 请妥善保管您的DeepSeek API密钥
2. **文件大小** - 支持最大10MB的PDF文件
3. **网络连接** - 需要稳定的网络连接调用AI服务
4. **浏览器兼容** - 建议使用现代浏览器以获得最佳体验

## 🆘 常见问题

### Q: API密钥加载失败怎么办？

A: 检查 `env` 文件是否存在且格式正确，确保包含 `DEEPSEEK_API_KEY=your-key`

### Q: PDF解析失败怎么办？

A: 确保PDF文件是标准的滴滴出行格式，文件大小不超过10MB

### Q: 处理时间很长怎么办？

A: 这是正常现象，AI处理通常需要45秒-2分钟，请耐心等待

### Q: 如何修改客户列表？

A: 编辑 `csv/accdi.csv` 文件，添加或修改客户信息

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目！

---

**享受智能的PDF数据处理体验！** 🎉
