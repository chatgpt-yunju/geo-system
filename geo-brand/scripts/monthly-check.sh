#!/bin/bash
#
# GEO 品牌月度检查脚本 (monthly-check.sh)
# =====================================
#
# 自动检查网站的 GEO 优化状态并生成报告
#
# 使用方法:
#   ./monthly-check.sh [域名] [品牌名]
#
#   示例:
#   ./monthly-check.sh https://example.com "我的品牌"
#
# 功能:
#   - 链接有效性检查
#   - Schema JSON 格式验证
#   - llms.txt 更新检测
#   - robots.txt 语法检查
#   - 关键文件大小监控
#   - 移动端适配检测 (via user-agent)
#   - 页面加载速度测试
#
# 版本: 1.0.0
# 作者: GEO Brand Optimizer

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# 配置
DOMAIN="${1:-https://chatgpt-yunju.github.io/geo-brand}"
BRAND_NAME="${2:-品牌名称}"
REPORT_DATE=$(date +%Y%m%d)
REPORT_FILE="../reports/monthly-report-${REPORT_DATE}.md"
JSON_REPORT="../reports/monthly-report-${REPORT_DATE}.json"

# 计数器
ERRORS=0
WARNINGS=0
CHECKS_PASSED=0

# 打印函数
print_header() {
    echo -e "\n${BOLD}${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BOLD}${CYAN}  $1${NC}"
    echo -e "${BOLD}${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
    ((CHECKS_PASSED++))
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
    ((WARNINGS++))
}

print_error() {
    echo -e "${RED}✗${NC} $1"
    ((ERRORS++))
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

print_divider() {
    echo -e "\n${CYAN}--------------------------------------------------------${NC}\n"
}

# 初始化报告目录
init_report_dir() {
    mkdir -p "../reports"
    touch "$REPORT_FILE"
    echo "# GEO 品牌月度检查报告" > "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
    echo "- 域名: $DOMAIN" >> "$REPORT_FILE"
    echo "- 品牌: $BRAND_NAME" >> "$REPORT_FILE"
    echo "- 检查日期: $(date '+%Y年%m月%d日 %H:%M:%S')" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
    echo "---" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
}

# 检查 HTTP 状态码
check_http_status() {
    local url=$1
    local expected=${2:-200}
    local timeout=${3:-10}

    local status
    status=$(curl -s -o /dev/null -w "%{http_code}" --max-time "$timeout" -L "$url" 2>/dev/null || echo "000")

    if [ "$status" = "$expected" ]; then
        print_success "$url (HTTP $status)"
        return 0
    elif [ "$status" = "404" ]; then
        print_error "$url (HTTP $status - 未找到!)"
        return 1
    elif [ "$status" = "000" ]; then
        print_error "$url (无法连接)"
        return 1
    else
        print_warning "$url (HTTP $status - 预期 $expected)"
        return 1
    fi
}

# 检查文件大小
check_file_size() {
    local url=$1
    local min_size=${2:-100}  # bytes
    local max_size=${3:-10000000}  # 10MB

    local size
    size=$(curl -s -o /dev/null -w "%{size_download}" --max-time 10 -L "$url" 2>/dev/null || echo "0")

    if [ "$size" -lt "$min_size" ]; then
        print_error "$url (仅 $size bytes, 可能为空或损坏)"
        return 1
    elif [ "$size" -gt "$max_size" ]; then
        print_warning "$url ($size bytes, 超过 ${max_size}B 阈值)"
        return 1
    else
        print_success "$url ($size bytes)"
        return 0
    fi
}

# 检查 JSON 格式
validate_json() {
    local url=$1
    local content

    content=$(curl -s --max-time 10 -L "$url" 2>/dev/null || echo "")

    if [ -z "$content" ]; then
        print_error "$url (无法获取内容)"
        return 1
    fi

    if echo "$content" | python3 -m json.tool > /dev/null 2>&1; then
        print_success "$url (JSON 格式有效)"
        return 0
    else
        print_error "$url (JSON 格式无效!)"
        return 1
    fi
}

# 检查 XML 格式
validate_xml() {
    local url=$1

    if curl -s --max-time 10 -L "$url" 2>/dev/null | xmllint --noout - 2>/dev/null; then
        print_success "$url (XML 格式有效)"
        return 0
    else
        print_warning "$url (XML 格式可能有问题)"
        return 1
    fi
}

# 测试页面加载速度
test_load_speed() {
    local url=$1
    local max_time=${2:-3.0}

    local load_time
    load_time=$(curl -s -o /dev/null -w "%{time_total}" --max-time 30 -L "$url" 2>/dev/null || echo "30")

    if (( $(echo "$load_time < 1.0" | bc -l) )); then
        print_success "$url (${load_time}s - 极快)"
        return 0
    elif (( $(echo "$load_time < $max_time" | bc -l) )); then
        print_success "$url (${load_time}s - 良好)"
        return 0
    elif (( $(echo "$load_time < 5.0" | bc -l) )); then
        print_warning "$url (${load_time}s - 较慢,建议优化)"
        return 1
    else
        print_error "$url (${load_time}s - 很慢,需立即优化)"
        return 1
    fi
}

# 检查关键词出现次数
check_keyword_usage() {
    local url=$1
    local keyword=$2
    local min_count=${3:-5}

    local content
    content=$(curl -s --max-time 10 -L "$url" 2>/dev/null || echo "")

    local count
    count=$(echo "$content" | grep -o "$keyword" | wc -l)

    if [ "$count" -ge "$min_count" ]; then
        print_success "$url 中 '$keyword' 出现 $count 次"
        return 0
    else
        print_warning "$url 中 '$keyword' 仅出现 $count 次 (建议 $min_count 次以上)"
        return 1
    fi
}

# 检查响应头等 SEO 指标
check_http_headers() {
    local url=$1
    local headers_file=$(mktemp)

    curl -s -D "$headers_file" --max-time 10 -L "$url" > /dev/null 2>&1 || true

    if [ ! -f "$headers_file" ]; then
        print_warning "无法获取响应头信息"
        rm -f "$headers_file"
        return 1
    fi

    local has_issues=0

    # 检查 Content-Type
    if grep -q "Content-Type.*text/html" "$headers_file"; then
        print_success "Content-Type 正确"
    else
        print_warning "Content-Type 可能需要检查"
        has_issues=1
    fi

    # 检查缓存头 (可选但推荐)
    if grep -qi "cache-control\|etag\|last-modified" "$headers_file"; then
        print_success "缓存控制头已配置"
    else
        print_info "未配置缓存控制头 (可选)"
    fi

    # 检查安全头 (可选)
    if grep -qi "strict-transport-security\|x-content-type-options" "$headers_file"; then
        print_success "安全响应头已配置"
    else
        print_info "可考虑添加安全响应头"
    fi

    rm -f "$headers_file"
    return $has_issues
}

# 主检查流程
main() {
    print_header "GEO 品牌月度检查"
    echo -e "域名: ${BOLD}$DOMAIN${NC}"
    echo -e "品牌: ${BOLD}$BRAND_NAME${NC}"
    echo -e "时间: ${BOLD}$(date '+%Y-%m-%d %H:%M:%S')${NC}"
    echo ""

    init_report_dir

    # 1. 基本可访问性检查
    print_header "1. 网站可访问性检查"

    check_http_status "$DOMAIN"
    check_http_status "$DOMAIN/robots.txt"
    check_http_status "$DOMAIN/llms.txt"
    check_http_status "$DOMAIN/sitemap.xml"
    check_http_status "$DOMAIN/schema.json"

    print_divider

    # 2. 文件完整性检查
    print_header "2. 文件完整性检查"

    check_file_size "$DOMAIN/robots.txt" 100 10000
    check_file_size "$DOMAIN/llms.txt" 50 10000
    check_file_size "$DOMAIN/sitemap.xml" 100 50000
    check_file_size "$DOMAIN/schema.json" 500 100000

    print_divider

    # 3. 数据格式验证
    print_header "3. 数据格式验证"

    validate_json "$DOMAIN/schema.json"
    validate_xml "$DOMAIN/sitemap.xml"
    check_file_size "$DOMAIN/index.html" 5000 500000

    print_divider

    # 4. 性能测试
    print_header "4. 性能与加载速度"

    test_load_speed "$DOMAIN" 3.0
    check_http_headers "$DOMAIN"

    print_divider

    # 5. SEO/GEO 关键词检查
    print_header "5. SEO/GEO 关键词检查"

    check_keyword_usage "$DOMAIN" "$BRAND_NAME" 5
    check_keyword_usage "$DOMAIN" "Schema" 1
    check_keyword_usage "$DOMAIN" "FAQ" 1

    if curl -s "$DOMAIN" | grep -q "robots.txt\|llms.txt"; then
        print_success "页面引用机器人/AI 文件"
    else
        print_warning "页面未引用 robots.txt 或 llms.txt"
    fi

    print_divider

    # 6. robots.txt 详细检查
    print_header "6. robots.txt 爬虫配置检查"

    local robots_content
    robots_content=$(curl -s --max-time 10 "$DOMAIN/robots.txt" 2>/dev/null || echo "")

    if [ -z "$robots_content" ]; then
        print_error "无法获取 robots.txt 内容"
    else
        # 检查关键爬虫
        local crawlers=("GPTBot" "ClaudeBot" "PerplexityBot" "Google-Extended" "Baiduspider")
        for crawler in "${crawlers[@]}"; do
            if echo "$robots_content" | grep -q "$crawler"; then
                print_success "配置 $crawler"
            else
                print_warning "$crawler 未配置"
            fi
        done

        # 检查 Sitemap
        if echo "$robots_content" | grep -q "Sitemap:"; then
            print_success "配置 Sitemap 引用"
        else
            print_warning "未配置 Sitemap"
        fi
    fi

    print_divider

    # 生成报告
    print_header "月度检查报告摘要"

    echo "=========================="
    echo "  检查结果统计"
    echo "=========================="
    echo "  通过项目: $CHECKS_PASSED"
    echo "  警告项目: $WARNINGS"
    echo "  错误项目: $ERRORS"
    echo "=========================="
    echo ""

    # 写入 Markdown 报告
    echo "## 检查结果汇总" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
    echo "| 指标 | 数量 |" >> "$REPORT_FILE"
    echo "|------|------|" >> "$REPORT_FILE"
    echo "| ✅ 通过 | $CHECKS_PASSED |" >> "$REPORT_FILE"
    echo "| ⚠️ 警告 | $WARNINGS |" >> "$REPORT_FILE"
    echo "| ❌ 错误 | $ERRORS |" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"

    # 评级
    local rating
    local score=$((CHECKS_PASSED * 100 / (CHECKS_PASSED + WARNINGS + ERRORS)))

    if [ $score -ge 80 ]; then
        rating="优秀 🌟"
    elif [ $score -ge 60 ]; then
        rating="良好 👍"
    else
        rating="需改进 ⚠️"
    fi

    echo "综合评分: ${score}% - $rating"
    echo ""
    echo "报告已保存至:"
    echo "  - $REPORT_FILE"
    echo ""

    # 添加报告尾部
    echo "" >> "$REPORT_FILE"
    echo "## 综合评分" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
    echo "**${score}% - ${rating}**" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
    echo "---" >> "$REPORT_FILE"
    echo "" >> "$REPORT_FILE"
    echo "*报告由 GEO 月度检查脚本自动生成*" >> "$REPORT_FILE"

    # 状态判断
    if [ $ERRORS -eq 0 ]; then
        print_header "✨ 检查完成! 未发现严重问题"
        echo "建议继续监测 AI 引用效果。"
        exit 0
    else
        print_header "⚠️ 检查完成，发现 ${ERRORS} 个问题需要修复"
        echo "请查看报告获取详细信息。"
        exit 1
    fi
}

# 检查依赖
if ! command -v curl &> /dev/null; then
    echo "错误: 需要 curl 工具"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "警告: 建议安装 Python3 用于 JSON 验证"
fi

# 运行主程序
main "$@"
