#!/usr/bin/env python3
"""
日志分析工具 - AI辅助开发示例
使用Claude Code辅助编写，展示了AI工具在日志分析中的应用
"""

import re
from collections import defaultdict
from datetime import datetime
import argparse
from pathlib import Path

class LogAnalyzer:
    """智能日志分析工具"""
    
    def __init__(self, log_file):
        """初始化日志分析器
        
        Args:
            log_file: 日志文件路径
        """
        self.log_file = log_file
        self.error_patterns = defaultdict(int)
        self.time_distribution = defaultdict(int)
        self.ip_requests = defaultdict(int)
        self.status_codes = defaultdict(int)
    
    def analyze(self):
        """分析日志文件，提取关键信息
        
        Returns:
            dict: 分析结果
        """
        print(f"开始分析日志文件：{self.log_file}")
        
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                line_count = 0
                for line in f:
                    line_count += 1
                    self._extract_error_pattern(line)
                    self._extract_timestamp(line)
                    self._extract_ip_and_status(line)
                    
                    if line_count % 10000 == 0:
                        print(f"已处理 {line_count} 行...")
        
        except FileNotFoundError:
            print(f"错误：文件未找到 - {self.log_file}")
            return None
        except Exception as e:
            print(f"错误：处理文件时发生异常 - {e}")
            return None
        
        print(f"分析完成！共处理 {line_count} 行日志")
        
        return {
            'total_lines': line_count,
            'error_patterns': dict(self.error_patterns),
            'time_distribution': dict(self.time_distribution),
            'top_ips': dict(sorted(self.ip_requests.items(), key=lambda x: x[1], reverse=True)[:10]),
            'status_codes': dict(self.status_codes),
            'top_errors': self._get_top_errors(5)
        }
    
    def _extract_error_pattern(self, log_line):
        """提取错误模式 - AI优化了正则表达式
        
        Args:
            log_line: 日志行
        """
        # AI建议：使用更通用的错误模式匹配
        patterns = [
            (r'ERROR.*?(\w+Exception)', 'Java异常'),
            (r'ERROR.*?(\w+Error)', '错误'),
            (r'Failed to (\w+)', '失败操作'),
            (r'Timeout: (.+)', '超时'),
            (r'Connection refused: (.+)', '连接拒绝'),
            (r'OutOfMemoryError', '内存溢出'),
            (r'NullPointerException', '空指针异常'),
            (r'404 Not Found', '404错误'),
            (r'500 Internal Server Error', '500错误')
        ]
        
        for pattern, error_type in patterns:
            if re.search(pattern, log_line, re.IGNORECASE):
                self.error_patterns[error_type] += 1
                break
    
    def _extract_timestamp(self, log_line):
        """提取时间戳，分析时间分布
        
        Args:
            log_line: 日志行
        """
        # AI建议：支持多种时间格式
        time_patterns = [
            r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})',  # 2026-04-30 10:30:00
            r'(\w{3} \d{2} \d{2}:\d{2}:\d{2})',  # Apr 30 10:30:00
            r'(\d{2}/\w{3}/\d{4}:\d{2}:\d{2}:\d{2})'  # 30/Apr/2026:10:30:00
        ]
        
        for pattern in time_patterns:
            match = re.search(pattern, log_line)
            if match:
                timestamp_str = match.group(1)
                try:
                    # 尝试解析时间戳
                    if '-' in timestamp_str and ':' in timestamp_str:
                        # 格式：2026-04-30 10:30:00
                        hour = timestamp_str[11:13]
                    else:
                        # 其他格式，提取小时
                        parts = timestamp_str.split()
                        if len(parts) >= 2:
                            time_part = parts[1] if ':' in parts[1] else parts[2]
                            hour = time_part.split(':')[0]
                        else:
                            hour = 'unknown'
                    
                    self.time_distribution[hour] += 1
                except:
                    self.time_distribution['unknown'] += 1
                
                break
    
    def _extract_ip_and_status(self, log_line):
        """提取IP地址和状态码 - 适用于Nginx/Apache日志格式
        
        Args:
            log_line: 日志行
        """
        # Nginx日志格式：IP - - [timestamp] "method URL protocol" status bytes "referer" "user_agent"
        nginx_pattern = r'(\d+\.\d+\.\d+\.\d+).*?"\w+ .*?" (\d{3})'
        match = re.search(nginx_pattern, log_line)
        
        if match:
            ip = match.group(1)
            status = match.group(2)
            
            self.ip_requests[ip] += 1
            self.status_codes[status] += 1
    
    def _get_top_errors(self, n):
        """获取出现次数最多的错误
        
        Args:
            n: 返回前n个
            
        Returns:
            list: 前n个错误及其出现次数
        """
        sorted_errors = sorted(
            self.error_patterns.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_errors[:n]
    
    def generate_report(self, result, output_file=None):
        """生成分析报告
        
        Args:
            result: 分析结果
            output_file: 输出文件路径（可选）
        """
        if not result:
            print("错误：没有分析结果可生成报告")
            return
        
        report = []
        report.append("=" * 60)
        report.append("日志分析报告")
        report.append("=" * 60)
        report.append("")
        
        report.append(f"📊 总体统计")
        report.append(f"  总日志行数：{result['total_lines']}")
        report.append(f"  发现错误模式：{len(result['error_patterns'])} 种")
        report.append("")
        
        report.append(f"🔴 高频错误 TOP {len(result['top_errors'])}")
        for i, (error_type, count) in enumerate(result['top_errors'], 1):
            report.append(f"  {i}. {error_type}: {count} 次")
        report.append("")
        
        report.append("📈 状态码分布")
        for status, count in sorted(result['status_codes'].items()):
            report.append(f"  {status}: {count} 次")
        report.append("")
        
        report.append("🕐 请求时间分布（按小时）")
        for hour in sorted(result['time_distribution'].keys()):
            if hour != 'unknown':
                count = result['time_distribution'][hour]
                report.append(f"  {hour}:00 - {hour}:59 : {count} 次")
        report.append("")
        
        report.append("🌐 最活跃IP TOP 10")
        for i, (ip, count) in enumerate(list(result['top_ips'].items())[:10], 1):
            report.append(f"  {i}. {ip}: {count} 次请求")
        report.append("")
        
        report.append("=" * 60)
        report.append("报告生成完成")
        report.append("=" * 60)
        
        report_text = "\n".join(report)
        print(report_text)
        
        # 保存到文件
        if output_file:
            try:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(report_text)
                print(f"\n报告已保存到：{output_file}")
            except Exception as e:
                print(f"\n警告：保存报告失败 - {e}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='智能日志分析工具')
    parser.add_argument('--log-file', required=True, help='日志文件路径')
    parser.add_argument('--output', help='输出报告文件路径')
    
    args = parser.parse_args()
    
    # 检查文件是否存在
    if not Path(args.log_file).exists():
        print(f"错误：文件不存在 - {args.log_file}")
        return
    
    # 创建分析器
    analyzer = LogAnalyzer(args.log_file)
    
    # 分析日志
    result = analyzer.analyze()
    
    if result:
        # 生成报告
        analyzer.generate_report(result, args.output)
    else:
        print("分析失败，请检查日志文件格式")

if __name__ == "__main__":
    main()
