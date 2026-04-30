#!/bin/bash
# 服务器性能监控脚本 - AI辅助优化
# 功能：监控CPU、内存、磁盘、网络等性能指标，异常情况自动告警

# ==================== 配置部分 ====================

# 阈值配置
CPU_THRESHOLD=80          # CPU使用率阈值（%）
MEM_THRESHOLD=90          # 内存使用率阈值（%）
DISK_THRESHOLD=85         # 磁盘使用率阈值（%）
NET_THRESHOLD=1000000     # 网络流量阈值（bytes/s），这里设置为1MB/s

# 告警配置
ALERT_EMAIL="admin@example.com"   # 告警邮件地址
ALERT_WECOM_WEBHOOK=""           # 企业微信Webhook地址（可选）
LOG_FILE="/var/log/monitor.log"  # 监控日志文件

# 检测间隔（秒）
CHECK_INTERVAL=60

# ==================== 函数定义 ====================

# AI优化：使用更精确的性能指标获取方式
get_cpu_usage() {
    local cpu_usage=""
    
    # 根据不同操作系统选择不同的CPU使用率获取方式
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS系统
        cpu_usage=$(top -l 1 | grep "CPU usage" | awk '{print $3}' | sed 's/%//')
    elif [[ "$OSTYPE" == "linux"* ]]; then
        # Linux系统
        cpu_usage=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}')
    else
        # 其他系统，尝试使用sysstat包的mpstat
        if command -v mpstat &> /dev/null; then
            cpu_usage=$(mpstat 1 1 | tail -1 | awk '{print 100 - $NF}')
        else
            echo "0"  # 无法获取，返回0
            return
        fi
    fi
    
    echo $cpu_usage
}

get_mem_usage() {
    local mem_usage=""
    
    # 根据不同操作系统选择不同的内存使用率获取方式
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS系统 - 使用vm_stat
        mem_usage=$(ps -A -o %mem | awk '{s+=$1} END {print s}')
    elif [[ "$OSTYPE" == "linux"* ]]; then
        # Linux系统 - 使用free
        mem_usage=$(free | grep Mem | awk '{print $3/$2 * 100.0}')
    else
        # 其他系统
        if command -v free &> /dev/null; then
            mem_usage=$(free | grep Mem | awk '{print $3/$2 * 100.0}')
        else
            echo "0"  # 无法获取，返回0
            return
        fi
    fi
    
    echo $mem_usage
}

get_disk_usage() {
    # 获取根分区的磁盘使用率
    local disk_usage=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
    echo $disk_usage
}

get_net_traffic() {
    # 获取网络流量（需要两次采样）
    local interface=""
    
    # 自动检测主要网络接口
    if [[ "$OSTYPE" == "darwin"* ]]; then
        interface=$(route -n get default 2>/dev/null | grep interface | awk '{print $2}')
    elif [[ "$OSTYPE" == "linux"* ]]; then
        interface=$(route -n | grep '^0.0.0.0' | awk '{print $8}')
    fi
    
    if [[ -z "$interface" ]]; then
        echo "0"
        return
    fi
    
    # 第一次采样
    if [[ "$OSTYPE" == "darwin"* ]]; then
        local rx1=$(netstat -ib -I $interface | awk 'NR==2 {print $7}')
        local tx1=$(netstat -ib -I $interface | awk 'NR==2 {print $10}')
    elif [[ "$OSTYPE" == "linux"* ]]; then
        local rx1=$(cat /sys/class/net/$interface/statistics/rx_bytes)
        local tx1=$(cat /sys/class/net/$interface/statistics/tx_bytes)
    fi
    
    sleep 1
    
    # 第二次采样
    if [[ "$OSTYPE" == "darwin"* ]]; then
        local rx2=$(netstat -ib -I $interface | awk 'NR==2 {print $7}')
        local tx2=$(netstat -ib -I $interface | awk 'NR==2 {print $10}')
    elif [[ "$OSTYPE" == "linux"* ]]; then
        local rx2=$(cat /sys/class/net/$interface/statistics/rx_bytes)
        local tx2=$(cat /sys/class/net/$interface/statistics/tx_bytes)
    fi
    
    # 计算流量（bytes/s）
    local rx_rate=$((rx2 - rx1))
    local tx_rate=$((tx2 - tx1))
    local total_rate=$((rx_rate + tx_rate))
    
    echo $total_rate
}

# AI建议：统一日志记录函数
log_message() {
    local level="$1"
    local message="$2"
    local timestamp=$(date "+%Y-%m-%d %H:%M:%S")
    
    # 输出到控制台
    echo "[$timestamp] [$level] $message"
    
    # 写入日志文件
    if [[ -n "$LOG_FILE" ]]; then
        echo "[$timestamp] [$level] $message" >> "$LOG_FILE"
    fi
}

# AI建议：支持多种告警方式
send_alert() {
    local subject="$1"
    local message="$2"
    local timestamp=$(date "+%Y-%m-%d %H:%M:%S")
    
    log_message "ALERT" "$subject - $message"
    
    # 发送邮件告警（需要配置mail命令）
    if command -v mail &> /dev/null; then
        echo "$message" | mail -s "[监控告警] $subject" "$ALERT_EMAIL" 2>/dev/null
    fi
    
    # 发送企业微信告警（需要配置webhook）
    if [[ -n "$ALERT_WECOM_WEBHOOK" ]]; then
        curl -s -X POST "$ALERT_WECOM_WEBHOOK" \
             -H "Content-Type: application/json" \
             -d "{\"msgtype\":\"text\",\"text\":{\"content\":\"[监控告警] $subject\n$message\n时间：$timestamp\"}}" 2>/dev/null
    fi
    
    # 可以添加其他告警方式，如短信、电话等
}

# AI建议：性能数据记录函数
record_metrics() {
    local cpu_usage="$1"
    local mem_usage="$2"
    local disk_usage="$3"
    local net_traffic="$4"
    local timestamp=$(date "+%Y-%m-%d %H:%M:%S")
    
    # 记录到日志文件
    log_message "INFO" "CPU: ${cpu_usage}%, MEM: ${mem_usage}%, DISK: ${disk_usage}%, NET: ${net_traffic} bytes/s"
    
    # 可以在这里添加将数据写入数据库或发送到监控系统的代码
}

# ==================== 主监控逻辑 ====================

main() {
    log_message "INFO" "监控脚本启动"
    log_message "INFO" "阈值配置 - CPU: ${CPU_THRESHOLD}%, MEM: ${MEM_THRESHOLD}%, DISK: ${DISK_THRESHOLD}%, NET: ${NET_THRESHOLD} bytes/s"
    
    # 无限循环，持续监控
    while true; do
        # 获取当前时间戳
        TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")
        
        # 获取性能指标
        cpu_usage=$(get_cpu_usage)
        mem_usage=$(get_mem_usage)
        disk_usage=$(get_disk_usage)
        net_traffic=$(get_net_traffic)
        
        # 记录性能指标
        record_metrics "$cpu_usage" "$mem_usage" "$disk_usage" "$net_traffic"
        
        # 检查CPU使用率
        if (( $(echo "$cpu_usage > $CPU_THRESHOLD" | bc -l) )); then
            send_alert "CPU使用率告警" "当前CPU使用率：${cpu_usage}%，超过阈值${CPU_THRESHOLD}%"
        fi
        
        # 检查内存使用率
        if (( $(echo "$mem_usage > $MEM_THRESHOLD" | bc -l) )); then
            send_alert "内存使用率告警" "当前内存使用率：${mem_usage}%，超过阈值${MEM_THRESHOLD}%"
        fi
        
        # 检查磁盘使用率
        if (( $(echo "$disk_usage > $DISK_THRESHOLD" | bc -l) )); then
            send_alert "磁盘使用率告警" "当前磁盘使用率：${disk_usage}%，超过阈值${DISK_THRESHOLD}%"
        fi
        
        # 检查网络流量
        if (( $(echo "$net_traffic > $NET_THRESHOLD" | bc -l) )); then
            send_alert "网络流量告警" "当前网络流量：${net_traffic} bytes/s，超过阈值${NET_THRESHOLD} bytes/s"
        fi
        
        # 等待下次检测
        sleep $CHECK_INTERVAL
    done
}

# ==================== 脚本入口 ====================

# 检查依赖工具
check_dependencies() {
    local missing_deps=""
    
    # 检查bc命令（用于浮点数比较）
    if ! command -v bc &> /dev/null; then
        missing_deps="$missing_deps bc"
    fi
    
    # 检查curl命令（用于发送告警）
    if ! command -v curl &> /dev/null; then
        missing_deps="$missing_deps curl"
    fi
    
    # 如果有缺失的依赖，尝试安装或提示
    if [[ -n "$missing_deps" ]]; then
        log_message "WARN" "缺失依赖工具：$missing_deps"
        log_message "INFO" "尝试安装缺失的依赖..."
        
        # 尝试自动安装（需要sudo权限）
        if command -v apt-get &> /dev/null; then
            sudo apt-get update && sudo apt-get install -y $missing_deps
        elif command -v yum &> /dev/null; then
            sudo yum install -y $missing_deps
        elif command -v brew &> /dev/null; then
            brew install $missing_deps
        else
            log_message "ERROR" "无法自动安装依赖，请手动安装：$missing_deps"
            exit 1
        fi
    fi
}

# 显示帮助信息
show_help() {
    echo "用法: $0 [选项]"
    echo ""
    echo "选项："
    echo "  -h, --help      显示帮助信息"
    echo "  -t, --test      测试模式，只运行一次检测"
    echo "  -c, --config    显示当前配置"
    echo ""
    echo "示例："
    echo "  $0              # 正常模式，持续监控"
    echo "  $0 -t           # 测试模式，只运行一次"
    echo "  $0 -c           # 显示配置"
}

# 测试模式
test_mode() {
    log_message "INFO" "测试模式：只运行一次检测"
    
    # 获取性能指标
    cpu_usage=$(get_cpu_usage)
    mem_usage=$(get_mem_usage)
    disk_usage=$(get_disk_usage)
    net_traffic=$(get_net_traffic)
    
    # 显示结果
    echo "================ 性能检测结果 ================"
    echo "CPU使用率:   ${cpu_usage}%"
    echo "内存使用率: ${mem_usage}%"
    echo "磁盘使用率: ${disk_usage}%"
    echo "网络流量:   ${net_traffic} bytes/s"
    echo "============================================"
    echo ""
    echo "阈值配置："
    echo "  CPU阈值: ${CPU_THRESHOLD}%"
    echo "  内存阈值: ${MEM_THRESHOLD}%"
    echo "  磁盘阈值: ${DISK_THRESHOLD}%"
    echo "  网络阈值: ${NET_THRESHOLD} bytes/s"
    echo "============================================"
}

# 显示配置
show_config() {
    echo "================ 当前配置 ================"
    echo "CPU阈值: ${CPU_THRESHOLD}%"
    echo "内存阈值: ${MEM_THRESHOLD}%"
    echo "磁盘阈值: ${DISK_THRESHOLD}%"
    echo "网络阈值: ${NET_THRESHOLD} bytes/s"
    echo "检测间隔: ${CHECK_INTERVAL}秒"
    echo "告警邮件: ${ALERT_EMAIL}"
    echo "企业微信: ${ALERT_WECOM_WEBHOOK:-未配置}"
    echo "日志文件: ${LOG_FILE:-未配置}"
    echo "========================================"
}

# 处理命令行参数
if [[ $# -gt 0 ]]; then
    case "$1" in
        -h|--help)
            show_help
            exit 0
            ;;
        -t|--test)
            check_dependencies
            test_mode
            exit 0
            ;;
        -c|--config)
            show_config
            exit 0
            ;;
        *)
            echo "未知选项: $1"
            show_help
            exit 1
            ;;
    esac
fi

# 检查依赖
check_dependencies

# 执行主逻辑
main
