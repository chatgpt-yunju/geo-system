#!/usr/bin/env python3
"""
中文AI平台测试脚本 (test-chinese-ai.py)
========================================

测试品牌在中文AI平台的表现：
- 豆包 (ByteDance/Doubao)
- 文心一言 (Baidu/Wenxin Yiyan)
- 通义千问 (Alibaba/Tongyi Qianwen)

运行方式:
    python test-chinese-ai.py https://your-domain.com "你的品牌名"

输出:
    - 中文AI爬虫测试报告
    - 内容中文化程度评分
    - 各平台适配建议
"""

import json
import os
import re
import sys
import time
from datetime import datetime
from urllib.parse import urljoin, quote

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("需要安装依赖: pip install requests beautifulsoup4")
    sys.exit(1)

# 颜色代码
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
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

class ChineseAITester:
    """中文AI平台测试器"""

    def __init__(self, domain, brand_name):
        self.domain = domain
        self.brand_name = brand_name
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.results = {}

    def test_doubao_crawlers(self):
        """测试豆包爬虫配置"""
        print_header("1. 豆包 (ByteDance/Doubao) 配置测试")

        score = 0
        checks = []

        # 获取 robots.txt
        robots_url = urljoin(self.domain, '/robots.txt')
        try:
            robots = self.session.get(robots_url, timeout=10).text
        except:
            robots = ""

        # 检查 Bytespider
        if 'Bytespider' in robots:
            if re.search(r'User-agent:\s*Bytespider.*?Allow:\s*/', robots, re.DOTALL | re.I):
                print_success("Bytespider (字节爬虫) 已配置并允许 ✓")
                score += 20
                checks.append(("Bytespider", True))
            else:
                print_warning("Bytespider 配置存在但可能受限")
                score += 10
                checks.append(("Bytespider", False))
        else:
            print_error("Bytespider 未配置")
            checks.append(("Bytespider", False))

        # 检查 ToutiaoSpider
        if 'ToutiaoSpider' in robots:
            print_success("ToutiaoSpider (头条爬虫) 已配置 ✓ (+10分)")
            score += 10
            checks.append(("ToutiaoSpider", True))
        else:
            print_warning("ToutiaoSpider 未配置 (建议添加)")
            checks.append(("ToutiaoSpider", False))

        # 检查抖音二维码/链接
        try:
            html = self.session.get(self.domain, timeout=10).text
            if 'douyin' in html.lower() or '抖音' in html:
                print_success("包含抖音链接/提及 ✓ (+15分)")
                score += 15
                checks.append(("抖音链接", True))
            else:
                print_warning("未找到抖音链接")
                checks.append(("抖音链接", False))
        except:
            print_error("无法获取页面内容")
            checks.append(("抖音链接", False))

        self.results['doubao'] = {'score': score, 'checks': checks}
        print(f"\n豆包配置评分: {score}/50")
        return score

    def test_baidu_crawlers(self):
        """测试百度生态配置"""
        print_header("2. 文心一言 (Baidu) 配置测试")

        score = 0
        checks = []

        # 获取 robots.txt
        robots_url = urljoin(self.domain, '/robots.txt')
        try:
            robots = self.session.get(robots_url, timeout=10).text
        except:
            robots = ""

        # 检查 Baiduspider
        baidu_types = ['Baiduspider', 'Baiduspider-image', 'Baiduspider-video', 'Baiduspider-news']
        for crawler in baidu_types:
            if crawler in robots:
                print_success(f"{crawler} 已配置 ✓")
                score += 5
                checks.append((crawler, True))
            else:
                checks.append((crawler, False))

        # 检查百度地图
        try:
            html = self.session.get(self.domain, timeout=10).text
            if 'map.baidu.com' in html:
                print_success("包含百度地图链接 ✓ (+10分)")
                score += 10
                checks.append(("百度地图", True))
            else:
                print_warning("未找到百度地图链接")
                checks.append(("百度地图", False))
        except:
            checks.append(("百度地图", False))

        # 检查百度百科/百度知道
        if 'baike.baidu.com' in html:
            print_success("包含百度百科链接 ✓ (+10分)")
            score += 10
            checks.append(("百度百科", True))
        else:
            print_warning("未找到百度百科链接 (建议添加)")
            checks.append(("百度百科", False))

        # 检查 schema.json 中文支持
        schema_url = urljoin(self.domain, '/schema.json')
        try:
            schema = self.session.get(schema_url, timeout=10).json()
            # 检查 sameAs 中的百度链接
            org = [item for item in schema.get('@graph', []) if item.get('@type') == 'Organization']
            if org and 'sameAs' in org[0]:
                baidu_links = [link for link in org[0]['sameAs'] if 'baidu' in link]
                if baidu_links:
                    print_success(f"Schema 包含 {len(baidu_links)} 个百度链接 ✓ (+10分)")
                    score += 10
                    checks.append(("Schema百度链接", True))
                else:
                    checks.append(("Schema百度链接", False))
            else:
                checks.append(("Schema百度链接", False))
        except:
            checks.append(("Schema百度链接", False))

        self.results['baidu'] = {'score': score, 'checks': checks}
        print(f"\n文心一言配置评分: {score}/50")
        return score

    def test_alibaba_crawlers(self):
        """测试阿里系配置"""
        print_header("3. 通义千问 (Alibaba) 配置测试")

        score = 0
        checks = []

        # 获取 robots.txt
        robots_url = urljoin(self.domain, '/robots.txt')
        try:
            robots = self.session.get(robots_url, timeout=10).text
        except:
            robots = ""

        # 检查 YisouSpider (神马搜索)
        if 'YisouSpider' in robots:
            print_success("YisouSpider (神马搜索) 已配置 ✓ (+15分)")
            score += 15
            checks.append(("YisouSpider", True))
        else:
            print_warning("YisouSpider 未配置 (建议添加)")
            checks.append(("YisouSpider", False))

        # 检查微信链接
        try:
            html = self.session.get(self.domain, timeout=10).text
            if 'weixin.qq.com' in html or '微信公众号' in html:
                print_success("包含微信公众号链接 ✓ (+15分)")
                score += 15
                checks.append(("微信公众号", True))
            else:
                print_warning("未找到微信公众号链接")
                checks.append(("微信公众号", False))
        except:
            checks.append(("微信公众号", False))

        # 检查 schema.json 阿里链接
        schema_url = urljoin(self.domain, '/schema.json')
        try:
            schema = self.session.get(schema_url, timeout=10).json()
            org = [item for item in schema.get('@graph', []) if item.get('@type') == 'Organization']
            if org and 'sameAs' in org[0]:
                # 检查是否有中文企业认证链接
                chinese_links = [link for link in org[0]['sameAs'] if any(x in link for x in ['tianyancha', 'qcc', 'qixin'])]
                if chinese_links:
                    print_success(f"Schema 包含 {len(chinese_links)} 个企业认证链接 ✓ (+20分)")
                    score += 20
                    checks.append(("企业认证链接", True))
                else:
                    print_warning("建议添加天眼查/企查查链接")
                    checks.append(("企业认证链接", False))
            else:
                checks.append(("企业认证链接", False))
        except:
            checks.append(("企业认证链接", False))

        self.results['alibaba'] = {'score': score, 'checks': checks}
        print(f"\n通义千问配置评分: {score}/50")
        return score

    def check_chinese_content_optimization(self):
        """检查中文内容优化程度"""
        print_header("4. 中文内容优化测试")

        try:
            html = self.session.get(self.domain, timeout=10).text
            soup = BeautifulSoup(html, 'html.parser')
        except:
            print_error("无法获取页面内容")
            return 0

        score = 0

        # 检查 FAQ 回答长度 (中文140-170字)
        print("\nFAQ 回答长度检查:")
        faq_answers = soup.find_all(itemprop='Answer')
        optimal_count = 0
        for i, answer in enumerate(faq_answers[:5], 1):
            text = answer.get_text()
            char_count = len(text)
            word_estimate = char_count  # 中文字符统计

            if 140 <= char_count <= 170:
                print_success(f"FAQ {i}: {char_count}字 (理想范围 140-170) ✓")
                optimal_count += 1
            elif 120 <= char_count <= 190:
                print_warning(f"FAQ {i}: {char_count}字 (接近理想)")
            else:
                print(f"FAQ {i}: {char_count}字 (建议调整至140-170字)")

        if optimal_count >= 3:
            score += 30
            print_success(f"FAQ 长度优化良好 (+30分)")
        elif optimal_count >= 1:
            score += 15
            print_warning(f"部分 FAQ 长度需优化 (+15分)")

        # 检查中文关键词密度
        print("\n中文关键词检查:")
        brand_mentions = html.lower().count(self.brand_name.lower())
        if brand_mentions >= 10:
            print_success(f"品牌名出现 {brand_mentions} 次 ✓ (+20分)")
            score += 20
        elif brand_mentions >= 5:
            print_warning(f"品牌名出现 {brand_mentions} 次")
            score += 10
        else:
            print_warning(f"品牌名仅出现 {brand_mentions} 次 (建议增加)")

        # 检查中文语义标签
        print("\n中文语义标签检查:")
        chinese_tags = ['zh-CN', 'lang="zh"']
        for tag in chinese_tags:
            if tag in html:
                print_success(f"找到语言标记 '{tag}' ✓ (+5分)")
                score += 5
                break

        # 检查统计数字
        print("\n统计数据检查:")
        chinese_nums = re.findall(r'\d+\s*(?:家|个|%|名|元|万|亿)', html)
        if len(chinese_nums) >= 10:
            print_success(f"包含 {len(chinese_nums)} 处中文统计数据 ✓ (+15分)")
            score += 15
        else:
            print_warning(f"仅 {len(chinese_nums)} 处统计数据")

        print(f"\n中文内容优化评分: {score}/70")
        return score

    def generate_report(self):
        """生成测试报告"""
        print_header("中文AI平台测试报告")

        total_score = sum(r['score'] for r in self.results.values())
        total_score += self.check_chinese_content_optimization()

        # 评级
        max_possible = 50 + 50 + 50 + 70  # 豆包 + 百度 + 阿里 + 中文内容
        percentage = (total_score / max_possible) * 100

        if percentage >= 80:
            grade = "优秀"
            emoji = "🌟"
        elif percentage >= 60:
            grade = "良好"
            emoji = "👍"
        else:
            grade = "需改进"
            emoji = "⚠️"

        print(f"\n{emoji} 综合评分: {total_score}/{max_possible} ({percentage:.1f}%) - {grade}\n")

        # 平台评分详情
        print("平台评分详情:")
        print("-" * 50)
        for platform, result in self.results.items():
            platform_name = {
                'doubao': '豆包/抖音',
                'baidu': '文心一言/百度',
                'alibaba': '通义千问/阿里'
            }.get(platform, platform)

            passed = sum(1 for _, status in result['checks'] if status)
            total = len(result['checks'])
            print(f"  {platform_name}: {result['score']}分 (通过 {passed}/{total} 项检查)")

        print("\n" + "-" * 50)

        # 优化建议
        print("\n💡 优化建议:\n")

        suggestions = []

        if self.results.get('doubao', {}).get('score', 0) < 40:
            suggestions.append("豆包配置: 确保 Bytespider 允许访问，添加抖音企业号链接")

        if self.results.get('baidu', {}).get('score', 0) < 40:
            suggestions.append("文心一言: 添加百度地图、百度百科链接，完善百度爬虫配置")

        if self.results.get('alibaba', {}).get('score', 0) < 40:
            suggestions.append("通义千问: 配置 YisouSpider，添加天眼查/企查查链接")

        suggestions.append("内容优化: 确保 FAQ 回答在 140-170 字之间，富含关键数据")
        suggestions.append("品牌建设: 在微信公众号、抖音等平台建立官方账号")

        for i, suggestion in enumerate(suggestions, 1):
            print(f"  {i}. {suggestion}")

        print("\n" + "=" * 60)

        # 保存JSON报告
        report = {
            'test_date': datetime.now().isoformat(),
            'domain': self.domain,
            'brand_name': self.brand_name,
            'total_score': total_score,
            'max_score': max_possible,
            'percentage': percentage,
            'grade': grade,
            'platforms': self.results
        }

        report_file = f"china-ai-report-{datetime.now().strftime('%Y%m%d')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        print(f"\n报告已保存: {report_file}\n")

        return total_score

def main():
    if len(sys.argv) < 2:
        print("中文AI平台测试脚本")
        print(f"\n用法: python {sys.argv[0]} <域名> [品牌名]")
        print(f"\n示例:")
        print(f"  python {sys.argv[0]} https://example.com")
        print(f"  python {sys.argv[0]} https://example.com '我的品牌'")
        sys.exit(1)

    domain = sys.argv[1]
    if not domain.startswith('http'):
        domain = 'https://' + domain

    brand_name = sys.argv[2] if len(sys.argv) > 2 else domain.split('//')[1].split('/')[0].split('.')[0]

    print(f"\n{Colors.BOLD}{Colors.HEADER}=== 中文AI平台优化测试工具 ==={Colors.ENDC}")
    print(f"{Colors.OKBLUE}域名: {domain}{Colors.ENDC}")
    print(f"{Colors.OKBLUE}品牌: {brand_name}{Colors.ENDC}\n")

    tester = ChineseAITester(domain, brand_name)

    # 运行所有测试
    tester.test_doubao_crawlers()
    tester.test_baidu_crawlers()
    tester.test_alibaba_crawlers()
    tester.generate_report()

if __name__ == '__main__':
    main()
