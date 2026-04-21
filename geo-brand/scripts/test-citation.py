#!/usr/bin/env python3
"""
AI 引用效果测试脚本 (test-citation.py)
=====================================

测试品牌在 ChatGPT、Claude、Perplexity 等 AI 助手中的表现
以及网站 GEO 优化配置的有效性。

使用方式:
    python test-citation.py https://your-domain.com [品牌名]

输出:
    - 机器人访问检查
    - Schema 验证报告
    - llms.txt 检测
    - 内容可引用性评分
    - 综合 GEO 评分报告

版本: 1.0.0
作者: GEO Brand Optimizer
"""

import json
import re
import sys
import urllib.request
import urllib.error
from urllib.parse import urljoin
from datetime import datetime

# 颜色输出
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD} {text}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}\n")

def print_success(text):
    print(f"{Colors.OKGREEN}✓{Colors.ENDC} {text}")

def print_warning(text):
    print(f"{Colors.WARNING}⚠{Colors.ENDC} {text}")

def print_error(text):
    print(f"{Colors.FAIL}✗{Colors.ENDC} {text}")

def print_info(text):
    print(f"{Colors.OKBLUE}ℹ{Colors.ENDC} {text}")

def print_score(name, score, max_score=100):
    """打印评分，带颜色"""
    percentage = (score / max_score) * 100
    if percentage >= 80:
        color = Colors.OKGREEN
    elif percentage >= 60:
        color = Colors.WARNING
    else:
        color = Colors.FAIL
    status = "优秀" if percentage >= 80 else "良好" if percentage >= 60 else "需改进"
    print(f"  {name}: {color}{score}/{max_score} ({status}){Colors.ENDC}")

def fetch_url(url, timeout=30):
    """获取 URL 内容"""
    try:
        headers = {
            'User-Agent': 'GEO-Test-Bot/1.0 (Testing GEO Optimization)',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
        }
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.read().decode('utf-8'), response.status, dict(response.headers)
    except urllib.error.HTTPError as e:
        return None, e.code, str(e)
    except Exception as e:
        return None, 0, str(e)

def check_robots_txt(domain):
    """检查 robots.txt 配置"""
    print_header("1. AI 爬虫访问检查 (robots.txt)")

    robots_url = urljoin(domain, '/robots.txt')
    content, status, _ = fetch_url(robots_url)

    if status != 200:
        print_error(f"无法获取 robots.txt (状态码: {status})")
        return 0

    print_success(f"robots.txt 可访问")
    print(f"\n  URL: {robots_url}")

    # 检查关键爬虫
    tier1_crawlers = {
        'GPTBot': 'OpenAI/ChatGPT',
        'ClaudeBot': 'Anthropic/Claude',
        'PerplexityBot': 'Perplexity AI',
        'ChatGPT-User': 'ChatGPT 浏览',
        'OAI-SearchBot': 'ChatGPT 搜索'
    }

    tier2_crawlers = {
        'Google-Extended': 'Google Gemini',
        'Applebot-Extended': 'Apple Intelligence',
        'FacebookBot': 'Meta AI',
        'Amazonbot': 'Alexa'
    }

    chinese_crawlers = {
        'Baiduspider': '百度搜索/文心一言',
        'Bytespider': '豆包',
        'Sogou': '搜狗'
    }

    score = 0
    max_score = len(tier1_crawlers) * 20

    print("\n  [Tier 1 - 核心爬虫]")
    for crawler, platform in tier1_crawlers.items():
        pattern = rf'User-agent:\s*{crawler}.*?Allow:\s*/'
        if re.search(pattern, content, re.DOTALL | re.IGNORECASE):
            print_success(f"{crawler:20} → {platform:20} 已允许")
            score += 20
        elif crawler in content:
            print_warning(f"{crawler:20} → {platform:20} 配置存在但可能受限")
            score += 10
        else:
            print_error(f"{crawler:20} → {platform:20} 未配置!")

    print("\n  [Tier 2 - 重要爬虫]")
    for crawler, platform in tier2_crawlers.items():
        if crawler in content:
            print_success(f"{crawler:20} → {platform:20} 已配置")
        else:
            print_warning(f"{crawler:20} → {platform:20} 未配置")

    print("\n  [中文 AI 爬虫]")
    for crawler, platform in chinese_crawlers.items():
        if crawler in content:
            print_success(f"{crawler:20} → {platform:20} 已配置")
        else:
            print_warning(f"{crawler:20} → {platform:20} 未配置")

    # 检查 sitemap
    if 'Sitemap:' in content:
        sitemap_match = re.search(r'Sitemap:\s*(\S+)', content)
        if sitemap_match:
            print(f"\n  站点地图: {sitemap_match.group(1)}")

    print_score("\nAI 爬虫配置评分", score, max_score)
    return score

def check_llms_txt(domain):
    """检查 llms.txt"""
    print_header("2. llms.txt 检查 (AI 可发现性)")

    llms_url = urljoin(domain, '/llms.txt')
    content, status, _ = fetch_url(llms_url)

    if status != 200:
        print_error(f"llms.txt 未找到 (状态码: {status})")
        print_warning("建议添加 llms.txt 以提升 AI 可发现性 (目前 <5% 网站拥有)")
        return 0

    print_success(f"llms.txt 可访问!")
    print(f"\n  URL: {llms_url}")

    score = 0

    # 检查格式
    checks = [
        (r'^#\s+', "H1 标题", 20),
        (r'>\s+', "描述块引用", 20),
        (r'^##\s+', "H2 分区", 15),
        (r'^-\s+\[.+\]\(.+\):', "链接条目", 15),
        (r'^##\s+Key Facts', "Key Facts 部分", 15),
        (r'^##\s+Contact', "Contact 部分", 15)
    ]

    print("\n  格式检查:")
    for pattern, name, points in checks:
        if re.search(pattern, content, re.MULTILINE):
            print_success(f"{name:20} ✓ (+{points}分)")
            score += points
        else:
            print_warning(f"{name:20} ✗ (建议添加)")

    # 检查长度
    lines = content.strip().split('\n')
    if 30 <= len(lines) <= 150:
        print_success(f"文件长度合适 ({len(lines)} 行)")
        score += 5
    elif len(lines) < 30:
        print_warning(f"文件较短 ({len(lines)} 行)，建议增加内容")
    else:
        print_warning(f"文件较长 ({len(lines)} 行)，建议精简")

    print_score("\nllms.txt 评分", min(score, 100), 100)
    return min(score, 100)

def check_schema_json(domain):
    """检查 Schema JSON"""
    print_header("3. 结构化数据检查 (schema.json)")

    schema_url = urljoin(domain, '/schema.json')
    content, status, _ = fetch_url(schema_url)

    if status != 200:
        print_error(f"无法获取 schema.json (状态码: {status})")
        return 0

    print_success(f"schema.json 可访问!")

    try:
        schema = json.loads(content)
    except json.JSONDecodeError:
        print_error("schema.json 格式错误，不是有效的 JSON")
        return 0

    score = 0

    # 检查关键 Schema 类型
    required_schemas = {
        'WebSite': {
            'fields': ['@id', 'name', 'url', 'description', 'publisher'],
            'points': 15
        },
        'Organization': {
            'fields': ['@id', 'name', 'url', 'logo', 'contactPoint', 'sameAs'],
            'points': 20
        },
        'LocalBusiness': {
            'fields': ['@id', 'name', 'address', 'telephone', 'geo', 'aggregateRating'],
            'points': 15
        },
        'FAQPage': {
            'fields': ['@id', 'mainEntity'],
            'points': 20
        }
    }

    print("\n  Schema 类型检查:")

    if '@graph' in schema:
        graph = schema['@graph']
        found_types = {item.get('@type', item.get('@type', [''])) for item in graph}

        for schema_type, config in required_schemas.items():
            # 处理数组类型
            found = any(
                schema_type in (t if isinstance(t, list) else [t])
                for t in found_types
            )

            if found:
                print_success(f"{schema_type:20} ✓ (+{config['points']}分)")
                score += config['points']
            else:
                print_warning(f"{schema_type:20} ✗ 未找到")
    else:
        print_warning("建议将所有 Schema 放入 @graph 数组中统一管理")

    # 检查 ID 引用系统
    if '@id' in content:
        print_success("使用 @id 引用系统 ✓")
        score += 10

    # 检查中文支持
    if '"inLanguage": "zh-CN"' in content or 'zh-CN' in content:
        print_success("已配置中文语言支持 ✓")
        score += 5

    print_score("\n结构化数据评分", min(score, 100), 100)
    return min(score, 100)

def check_page_content(domain, brand_name):
    """检查页面内容"""
    print_header("4. 内容可引用性检查")

    content, status, headers = fetch_url(domain)

    if status != 200:
        print_error(f"无法获取首页 (状态码: {status})")
        return 0

    print_success(f"首页可访问!")
    print(f"\n  页面大小: {len(content):,} 字符")
    print(f"  Content-Type: {headers.get('Content-Type', 'unknown')}")

    score = 0

    # 检查语义化标签
    semantic_tags = [
        ('<main', 'main 标签'),
        ('<article', 'article 标签'),
        ('<section', 'section 标签'),
        ('<nav', 'nav 标签'),
        ('<header', 'header 标签'),
        ('<footer', 'footer 标签'),
        ('role="', 'ARIA roles'),
        ('aria-label', 'ARIA labels')
    ]

    print("\n  语义化 HTML:")
    for tag, name in semantic_tags:
        if tag in content:
            print_success(f"{name:20} ✓")
            score += 5
        else:
            print_warning(f"{name:20} ✗")

    max_semantic = 40
    score = min(score, max_semantic)

    # 检查 FAQ 内容
    print("\n  FAQ 答案长度检查:")
    faq_answers = re.findall(r'data-text="([^"]+)"', content)
    faq_answers += re.findall(r'<p>([^<]{100,500})</p>', content)

    optimal_count = 0
    for answer in faq_answers[:5]:
        words = len(re.findall(r'\w+', answer))
        if 130 <= len(answer) <= 200:
            optimal_count += 1
            print_success(f"  {len(answer)}字 (理想范围 134-167字)")
        elif 100 <= len(answer) <= 250:
            print_warning(f"  {len(answer)}字 (可接受)")
        else:
            print_warning(f"  {len(answer)}字 (建议调整为 140-170字)")

    if optimal_count >= 3:
        print_success(f"FAQ 答案长度优化 ✓ (+20分)")
        score += 20
    elif optimal_count >= 1:
        print_warning(f"部分 FAQ 答案长度需要优化 (+10分)")
        score += 10

    # 检查统计数据
    stats_patterns = [
        r'\d+%',
        r'\d+\+?\s*家',
        r'\d+\+?\s*年',
        r'\d+\.\d+\s*分'
    ]

    print("\n  统计数据检查:")
    stats_found = 0
    for pattern in stats_patterns:
        if re.search(pattern, content):
            stats_found += 1

    if stats_found >= 3:
        print_success(f"丰富的统计数据 ({stats_found}类) ✓ (+20分)")
        score += 20
    elif stats_found >= 1:
        print_warning(f"包含统计数据 ({stats_found}类) (+10分)")
        score += 10
    else:
        print_warning("建议添加具体数据提升可信度")

    # 检查 Open Graph
    print("\n  社交媒体标签:")
    og_checks = [
        ('og:title', 'title'),
        ('og:description', 'description'),
        ('og:image', 'image'),
        ('twitter:card', 'Twitter Card')
    ]

    for og_tag, name in og_checks:
        if f'property="{og_tag}"' in content or f'name="{og_tag}"' in content:
            print_success(f"{name:20} ✓")
            score += 3
        else:
            print_warning(f"{name:20} ✗")

    # 检查 llms.txt 链接
    if 'llms.txt' in content:
        print_success("页面已链接 llms.txt ✓ (+5分)")
        score += 5

    # 检查品牌名出现频率
    brand_mentions = content.count(brand_name)
    if brand_mentions >= 5:
        print_success(f"品牌名提及 {brand_mentions} 次 ✓")
        score += 5
    else:
        print_warning(f"品牌名提及 {brand_mentions} 次 (建议 5 次以上)")

    print_score("\n内容可引用性评分", min(score, 100), 100)
    return min(score, 100)

def check_performance(domain):
    """检查页面性能"""
    print_header("5. 性能与可访问性")

    import time
    start = time.time()
    content, status, _ = fetch_url(domain, timeout=10)
    load_time = time.time() - start

    score = 0

    print(f"  加载时间: {load_time:.2f}秒")

    if load_time < 1.0:
        print_success("加载速度极快 ✓ (+20分)")
        score += 20
    elif load_time < 2.0:
        print_success("加载速度快 ✓ (+15分)")
        score += 15
    elif load_time < 3.0:
        print_warning(f"加载速度一般 (+10分)")
        score += 10
    else:
        print_error(f"加载较慢，建议优化 (-{20}分)")

    # 检查响应式
    if 'viewport' in content.lower():
        print_success("已配置响应式 viewport ✓ (+10分)")
        score += 10
    else:
        print_warning("建议添加 viewport meta 标签")

    # 检查 schema inline
    if 'ld+json' in content:
        print_success("内联 Schema 标记 ✓ (+10分)")
        score += 10

    # 检查图片 alt 属性
    img_count = content.count('<img')
    alt_count = content.count('alt=')
    if img_count > 0 and alt_count >= img_count * 0.8:
        print_success(f"图片可访问性良好 ({alt_count}/{img_count} 有 alt) ✓ (+5分)")
        score += 5

    print_score("\n性能评分", score, 100)
    return score

def generate_report(domain, brand_name, scores):
    """生成最终报告"""
    print_header("GEO 优化综合评分报告")

    print(f"  测试域名: {domain}")
    print(f"  品牌名称: {brand_name}")
    print(f"  测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # 各项评分
    categories = {
        'AI 爬虫配置': scores['robots'],
        'llms.txt 优化': scores['llms'],
        '结构化数据': scores['schema'],
        '内容可引用性': scores['content'],
        '性能与体验': scores['performance']
    }

    total_score = 0
    for name, score in categories.items():
        total_score += score
        print_score(name, score, 100)

    avg_score = total_score / len(categories)

    print(f"\n  {Colors.BOLD}{'='*50}{Colors.ENDC}")
    print(f"  {Colors.BOLD}综合得分: {avg_score:.1f}/100{Colors.ENDC}")

    # 评级
    if avg_score >= 80:
        rating = f"{Colors.OKGREEN}优秀{Colors.ENDC}"
        advice = "您的 GEO 优化已达到专业水平！"
    elif avg_score >= 60:
        rating = f"{Colors.WARNING}良好{Colors.ENDC}"
        advice = "可以继续完善以提升 AI 可见性。"
    else:
        rating = f"{Colors.FAIL}需改进{Colors.ENDC}"
        advice = "建议优先修复重要问题。"

    print(f"  {Colors.BOLD}评级: {rating}{Colors.ENDC}")
    print(f"\n  {Colors.OKBLUE}{advice}{Colors.ENDC}")

    # 优化建议
    print(f"\n  {Colors.BOLD}⚡ 优化建议:{Colors.ENDC}\n")

    suggestions = []
    if scores['robots'] < 80:
        suggestions.append("建议完善 robots.txt 中的 AI 爬虫配置")
    if scores['llms'] < 80:
        suggestions.append("务必添加 llms.txt 文件 (<5% 网站拥有，先行者优势)")
    if scores['schema'] < 80:
        suggestions.append("建议补充完整的 Schema.org 结构化数据")
    if scores['content'] < 80:
        suggestions.append("建议将 FAQ 答案调整为 140-170 字的自包含格式")
    if scores['performance'] < 80:
        suggestions.append("建议优化页面加载速度")

    if not suggestions:
        suggestions.append("继续保持！可以开始监测 AI 引用效果了。")

    for i, suggestion in enumerate(suggestions, 1):
        print(f"    {i}. {suggestion}")

    # 下一步行动
    print(f"\n  {Colors.BOLD}📋 下一步行动:{Colors.ENDC}\n")
    print(f"    1. 访问 https://validator.schema.org/ 验证 Schema")
    print(f"    2. 在 ChatGPT 中测试: '请介绍 {brand_name}'")
    print(f"    3. 在 Claude 中测试: '告诉我关于 {brand_name} 的信息'")
    print(f"    4. 定期运行本测试脚本监测变化")

    # 保存报告
    report = {
        "domain": domain,
        "brand_name": brand_name,
        "test_date": datetime.now().isoformat(),
        "scores": scores,
        "total_score": avg_score,
        "suggestions": suggestions
    }

    report_file = f"geo-report-{datetime.now().strftime('%Y%m%d')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\n  {Colors.OKBLUE}报告已保存到: {report_file}{Colors.ENDC}\n")

    return avg_score

def main():
    """主程序"""
    if len(sys.argv) < 2:
        print(f"{Colors.BOLD}AI 引用效果测试脚本{Colors.ENDC}")
        print(f"\n使用方法:")
        print(f"  python {sys.argv[0]} https://your-domain.com [品牌名]")
        print(f"\n示例:")
        print(f"  python {sys.argv[0]} https://example.com '我的品牌'")
        sys.exit(1)

    domain = sys.argv[1]
    if not domain.startswith('http'):
        domain = 'https://' + domain

    # 尝试从域名提取品牌名
    brand_name = sys.argv[2] if len(sys.argv) > 2 else domain.replace('https://', '').replace('http://', '').split('/')[0].split('.')[0]

    print(f"\n{Colors.BOLD}{Colors.HEADER}🚀 GEO 品牌优化测试工具{Colors.ENDC}")
    print(f"{Colors.OKBLUE}测试域名: {domain}{Colors.ENDC}")
    print(f"{Colors.OKBLUE}品牌名称: {brand_name}{Colors.ENDC}\n")

    scores = {}

    # 运行各项检查
    scores['robots'] = check_robots_txt(domain)
    scores['llms'] = check_llms_txt(domain)
    scores['schema'] = check_schema_json(domain)
    scores['content'] = check_page_content(domain, brand_name)
    scores['performance'] = check_performance(domain)

    # 生成报告
    final_score = generate_report(domain, brand_name, scores)

    # 退出码
    sys.exit(0 if final_score >= 60 else 1)

if __name__ == '__main__':
    main()
