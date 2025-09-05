#!/bin/bash
# 滴滴出行数据处理系统进程监控脚本

# 配置
PROJECT_DIR="/home/didi/didi"
LOG_DIR="$PROJECT_DIR/logs"
STATIC_PID_FILE="$LOG_DIR/static.pid"
API_PID_FILE="$LOG_DIR/api.pid"
MONITOR_LOG="$LOG_DIR/monitor.log"

# 创建日志目录
mkdir -p "$LOG_DIR"

# 日志函数
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$MONITOR_LOG"
}

# 检查进程是否运行
check_process() {
    local pid_file="$1"
    local process_name="$2"
    
    if [[ -f "$pid_file" ]]; then
        local pid=$(cat "$pid_file")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0  # 进程运行中
        else
            log "警告: $process_name 进程 (PID: $pid) 已停止"
            rm -f "$pid_file"
            return 1  # 进程已停止
        fi
    else
        log "警告: $process_name PID文件不存在"
        return 1  # PID文件不存在
    fi
}

# 启动静态服务
start_static() {
    log "启动静态文件服务..."
    cd "$PROJECT_DIR"
    nohup python3 start_server.py > "$LOG_DIR/static.log" 2>&1 &
    local pid=$!
    echo "$pid" > "$STATIC_PID_FILE"
    log "静态文件服务已启动 (PID: $pid)"
}

# 启动API服务
start_api() {
    log "启动API服务..."
    cd "$PROJECT_DIR"
    nohup python3 py/server.py > "$LOG_DIR/api.log" 2>&1 &
    local pid=$!
    echo "$pid" > "$API_PID_FILE"
    log "API服务已启动 (PID: $pid)"
}

# 停止服务
stop_service() {
    local pid_file="$1"
    local service_name="$2"
    
    if [[ -f "$pid_file" ]]; then
        local pid=$(cat "$pid_file")
        if ps -p "$pid" > /dev/null 2>&1; then
            kill "$pid"
            log "$service_name 服务已停止 (PID: $pid)"
        fi
        rm -f "$pid_file"
    fi
}

# 主监控循环
case "${1:-monitor}" in
    "start")
        log "=== 启动滴滴出行数据处理系统 ==="
        
        # 安装Python依赖
        log "检查Python依赖..."
        cd "$PROJECT_DIR"
        pip3 install -r requirements.txt > /dev/null 2>&1
        
        # 启动服务
        start_static
        sleep 2
        start_api
        
        log "系统启动完成"
        log "访问地址: https://didi.linapp.fun"
        ;;
        
    "stop")
        log "=== 停止滴滴出行数据处理系统 ==="
        stop_service "$STATIC_PID_FILE" "静态文件"
        stop_service "$API_PID_FILE" "API"
        log "系统已停止"
        ;;
        
    "restart")
        log "=== 重启滴滴出行数据处理系统 ==="
        $0 stop
        sleep 3
        $0 start
        ;;
        
    "status")
        echo "=== 滴滴出行数据处理系统状态 ==="
        if check_process "$STATIC_PID_FILE" "静态文件服务"; then
            echo "静态文件服务: 运行中 (PID: $(cat $STATIC_PID_FILE))"
        else
            echo "静态文件服务: 已停止"
        fi
        
        if check_process "$API_PID_FILE" "API服务"; then
            echo "API服务: 运行中 (PID: $(cat $API_PID_FILE))"
        else
            echo "API服务: 已停止"
        fi
        ;;
        
    "monitor")
        log "开始监控进程..."
        
        while true; do
            # 检查静态服务
            if ! check_process "$STATIC_PID_FILE" "静态文件服务"; then
                log "重启静态文件服务..."
                start_static
                sleep 2
            fi
            
            # 检查API服务
            if ! check_process "$API_PID_FILE" "API服务"; then
                log "重启API服务..."
                start_api
                sleep 2
            fi
            
            # 等待30秒后再次检查
            sleep 30
        done
        ;;
        
    *)
        echo "用法: $0 {start|stop|restart|status|monitor}"
        echo "  start   - 启动所有服务"
        echo "  stop    - 停止所有服务"
        echo "  restart - 重启所有服务"
        echo "  status  - 检查服务状态"
        echo "  monitor - 监控服务并自动重启"
        exit 1
        ;;
esac