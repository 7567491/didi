#!/bin/bash
# 滴滴出行数据处理系统自动化测试脚本

# 配置
PROJECT_DIR="/home/didi/didi"
LOG_DIR="$PROJECT_DIR/logs"
TEST_LOG="$LOG_DIR/test_$(date +%Y%m%d_%H%M%S).log"
DOMAIN="didi.linapp.fun"
TEST_RESULTS_DIR="$PROJECT_DIR/test_results"

# 创建必要目录
mkdir -p "$LOG_DIR" "$TEST_RESULTS_DIR"

# 日志函数
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$TEST_LOG"
}

# 发送通知（可选）
notify() {
    local status="$1"
    local message="$2"
    log "通知: [$status] $message"
    
    # 这里可以添加邮件、钉钉、微信等通知方式
    # 示例：curl -X POST "webhook_url" -d "{'text': '$message'}"
}

# 测试服务器连通性
test_connectivity() {
    log "=== 测试服务器连通性 ==="
    
    # 测试HTTPS访问
    if curl -s -f -m 10 https://$DOMAIN > /dev/null; then
        log "✓ HTTPS连接正常"
        return 0
    else
        log "✗ HTTPS连接失败"
        return 1
    fi
}

# 测试静态文件服务
test_static_service() {
    log "=== 测试静态文件服务 ==="
    
    local response=$(curl -s -w "%{http_code}" -m 10 https://$DOMAIN)
    local http_code="${response: -3}"
    
    if [[ "$http_code" == "200" ]]; then
        log "✓ 静态文件服务正常 (HTTP $http_code)"
        return 0
    else
        log "✗ 静态文件服务异常 (HTTP $http_code)"
        return 1
    fi
}

# 测试API服务
test_api_service() {
    log "=== 测试API服务 ==="
    
    # 测试客户列表API
    local response=$(curl -s -w "%{http_code}" -m 10 https://$DOMAIN/api/customers)
    local http_code="${response: -3}"
    local body="${response%$http_code}"
    
    if [[ "$http_code" == "200" ]]; then
        log "✓ API服务正常 (HTTP $http_code)"
        
        # 检查JSON格式
        if echo "$body" | python3 -m json.tool > /dev/null 2>&1; then
            log "✓ API响应JSON格式正确"
            return 0
        else
            log "⚠ API响应格式有问题"
            return 1
        fi
    else
        log "✗ API服务异常 (HTTP $http_code)"
        return 1
    fi
}

# 测试DeepSeek API集成
test_deepseek_integration() {
    log "=== 测试DeepSeek API集成 ==="
    
    cd "$PROJECT_DIR"
    if python3 py/test_deepseek.py > "$TEST_RESULTS_DIR/deepseek_test.log" 2>&1; then
        log "✓ DeepSeek API集成正常"
        return 0
    else
        log "✗ DeepSeek API集成失败"
        log "错误详情: $(tail -n 5 $TEST_RESULTS_DIR/deepseek_test.log)"
        return 1
    fi
}

# 测试PDF处理功能
test_pdf_processing() {
    log "=== 测试PDF处理功能 ==="
    
    # 检查测试PDF文件是否存在
    if [[ ! -f "$PROJECT_DIR/Didi.pdf" ]]; then
        log "⚠ 测试PDF文件不存在，跳过PDF处理测试"
        return 0
    fi
    
    # 使用curl模拟文件上传测试
    local response=$(curl -s -w "%{http_code}" -m 30 \
        -X POST \
        -F "pdf=@$PROJECT_DIR/Didi.pdf" \
        https://$DOMAIN/api/process-pdf)
    
    local http_code="${response: -3}"
    local body="${response%$http_code}"
    
    if [[ "$http_code" == "200" ]]; then
        # 检查响应是否包含成功标识
        if echo "$body" | grep -q '"success":true'; then
            log "✓ PDF处理功能正常"
            echo "$body" > "$TEST_RESULTS_DIR/pdf_processing_result.json"
            return 0
        else
            log "✗ PDF处理失败"
            log "响应内容: $body"
            return 1
        fi
    else
        log "✗ PDF处理API调用失败 (HTTP $http_code)"
        return 1
    fi
}

# 测试系统性能
test_performance() {
    log "=== 测试系统性能 ==="
    
    # 测试响应时间
    local start_time=$(date +%s.%N)
    curl -s -m 10 https://$DOMAIN > /dev/null
    local end_time=$(date +%s.%N)
    local response_time=$(echo "$end_time - $start_time" | bc -l)
    
    if (( $(echo "$response_time < 2.0" | bc -l) )); then
        log "✓ 响应时间良好: ${response_time}秒"
    else
        log "⚠ 响应时间较慢: ${response_time}秒"
    fi
    
    # 检查磁盘空间
    local disk_usage=$(df -h "$PROJECT_DIR" | awk 'NR==2 {print $5}' | sed 's/%//')
    if [[ $disk_usage -lt 80 ]]; then
        log "✓ 磁盘空间充足: ${disk_usage}%"
    else
        log "⚠ 磁盘空间不足: ${disk_usage}%"
    fi
    
    # 检查内存使用
    local mem_usage=$(free | grep Mem | awk '{printf "%.1f", $3/$2 * 100.0}')
    if (( $(echo "$mem_usage < 80" | bc -l) )); then
        log "✓ 内存使用正常: ${mem_usage}%"
    else
        log "⚠ 内存使用较高: ${mem_usage}%"
    fi
}

# 检查进程状态
test_process_status() {
    log "=== 检查进程状态 ==="
    
    cd "$PROJECT_DIR"
    local status_output=$($PROJECT_DIR/sh/monitor.sh status 2>&1)
    
    if echo "$status_output" | grep -q "运行中"; then
        log "✓ 应用进程运行正常"
        log "$status_output"
        return 0
    else
        log "✗ 应用进程状态异常"
        log "$status_output"
        
        # 尝试重启服务
        log "尝试自动重启服务..."
        $PROJECT_DIR/sh/monitor.sh restart >> "$TEST_LOG" 2>&1
        sleep 5
        
        # 再次检查
        local new_status=$($PROJECT_DIR/sh/monitor.sh status 2>&1)
        if echo "$new_status" | grep -q "运行中"; then
            log "✓ 服务重启成功"
            notify "WARNING" "服务异常但已自动重启恢复"
            return 0
        else
            log "✗ 服务重启失败"
            return 1
        fi
    fi
}

# 生成测试报告
generate_report() {
    local total_tests="$1"
    local passed_tests="$2"
    local failed_tests="$3"
    
    log "=== 测试报告 ==="
    log "总测试数: $total_tests"
    log "通过: $passed_tests"
    log "失败: $failed_tests"
    log "成功率: $(echo "scale=1; $passed_tests * 100 / $total_tests" | bc -l)%"
    
    # 创建简化报告
    cat > "$TEST_RESULTS_DIR/latest_report.txt" << EOF
滴滴出行数据处理系统测试报告
时间: $(date '+%Y-%m-%d %H:%M:%S')
===========================================
总测试数: $total_tests
通过测试: $passed_tests  
失败测试: $failed_tests
成功率: $(echo "scale=1; $passed_tests * 100 / $total_tests" | bc -l)%
详细日志: $TEST_LOG
EOF
    
    # 保存历史记录
    echo "$(date '+%Y-%m-%d %H:%M:%S'),$total_tests,$passed_tests,$failed_tests" >> "$TEST_RESULTS_DIR/test_history.csv"
}

# 主测试流程
main() {
    log "开始自动化测试..."
    
    local tests=()
    local results=()
    
    # 定义测试项目
    tests=(
        "test_connectivity:服务器连通性"
        "test_static_service:静态文件服务"
        "test_api_service:API服务"
        "test_deepseek_integration:DeepSeek集成"
        "test_pdf_processing:PDF处理功能"  
        "test_performance:系统性能"
        "test_process_status:进程状态"
    )
    
    local total_tests=${#tests[@]}
    local passed_tests=0
    local failed_tests=0
    
    # 执行测试
    for test_item in "${tests[@]}"; do
        local test_func="${test_item%%:*}"
        local test_name="${test_item##*:}"
        
        log "执行测试: $test_name"
        
        if $test_func; then
            results+=("✓ $test_name")
            ((passed_tests++))
        else
            results+=("✗ $test_name") 
            ((failed_tests++))
        fi
        
        echo "---" >> "$TEST_LOG"
    done
    
    # 生成报告
    generate_report "$total_tests" "$passed_tests" "$failed_tests"
    
    # 发送通知
    if [[ $failed_tests -eq 0 ]]; then
        notify "SUCCESS" "所有测试通过 ($total_tests/$total_tests)"
    elif [[ $failed_tests -lt 3 ]]; then
        notify "WARNING" "部分测试失败 ($passed_tests/$total_tests)"
    else
        notify "ERROR" "多项测试失败 ($passed_tests/$total_tests)"
    fi
    
    log "测试完成！"
    return $failed_tests
}

# 执行测试
case "${1:-full}" in
    "connectivity")
        test_connectivity
        ;;
    "api")
        test_api_service
        ;;
    "deepseek")
        test_deepseek_integration
        ;;
    "pdf")
        test_pdf_processing
        ;;
    "performance")
        test_performance
        ;;
    "process")
        test_process_status
        ;;
    "quick")
        # 快速测试
        test_connectivity && test_api_service && test_process_status
        ;;
    "full"|*)
        # 完整测试
        main
        ;;
esac