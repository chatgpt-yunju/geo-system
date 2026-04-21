#!/usr/bin/env python3
"""
品牌提及监测脚本 (brand-monitor.py)
==================================

自动监测品牌在多个平台的提及情况：
- Google 搜索
- Bing 搜索
- Reddit
- GitHub Discussion
- Hacker News
- 知乎 (Zhihu)
- 知乎搜索 (需要模拟)

运行方式:
    python brand-monitor.py

环境变量:
    BRAND_KEYWORDS: 监测的品牌关键词 (逗号分隔)
    DISCORD_WEBHOOK: Discord webhook URL (可选)

输出:
    - reports/brand-mentions-YYYYMMDD.json
    - reports/brand-mentions-YYYYMMDD.md

版本: 1.0.0
"""

import json
import os
import sys
import time
from datetime import datetime
from urllib.parse import quote_plus, urljoin
from typing import List, Dict, Optional
import asyncio
import aiohttp

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("需要安装依赖: pip install requests beautifulsoup4 aiohttp")
    sys.exit(1)

# 配置
BRAND_KEYWORDS = os.getenv('BRAND_KEYWORDS', '品牌名称').split(',')
BRAND_KEYWORDS = [k.strip() for k in BRAND_KEYWORDS]
REPORT_DATE = datetime.now().strftime('%Y%m%d')
REPORTS_DIR = '../reports'

class BrandMonitor:
    """品牌提及监测器"""

    def __init__(self):
        self.mentions = []
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        os.makedirs(REPORTS_DIR, exist_ok=True)

    def google_search(self, keyword: str, num_results: int = 10) -> List[Dict]:
        """搜索 Google 结果"""
        results = []
        try:
            url = f"https://www.google.com/search?q={quote_plus(keyword)}&num={num_results}"
            response = self.session.get(url, timeout=30)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')

                # 提取搜索结果
                for g in soup.find_all('div', class_='g')[:5]:
                    title_elem = g.find('h3')
                    link_elem = g.find('a')
                    snippet_elem = g.find('span', class_='VwiC3b')

                    if title_elem and link_elem:
                        results.append({
                            'platform': 'Google',
                            'keyword': keyword,
                            'title': title_elem.get_text(),
                            'url': link_elem.get('href', ''),
                            'snippet': snippet_elem.get_text() if snippet_elem else '',
                            'date': datetime.now().isoformat()
                        })
        except Exception as e:
            print(f"Google 搜索错误: {e}")

        return results

    def reddit_search(self, keyword: str) -> List[Dict]:
        """搜索 Reddit 提及"""
        results = []
        try:
            # Reddit 搜索 URL
            url = f"https://www.reddit.com/search/?q={quote_plus(keyword)}&type=posts&sort=new"

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = self.session.get(url, headers=headers, timeout=30)

            if response.status_code == 200:
                # 注意: Reddit 是动态加载，这里只能获取静态 HTML
                # 实际监控建议使用 Reddit API
                results.append({
                    'platform': 'Reddit',
                    'keyword': keyword,
                    'title': 'Reddit Search',
                    'url': url,
                    'snippet': '请手动检查 Reddit 搜索结果或使用 Reddit API 获取准确数据',
                    'note': '建议申请 Reddit API 进行自动化监控',
                    'date': datetime.now().isoformat()
                })
        except Exception as e:
            print(f"Reddit 搜索错误: {e}")

        return results

    def github_search(self, keyword: str) -> List[Dict]:
        """搜索 GitHub Discussions"""
        results = []
        try:
            url = f"https://github.com/search?q={quote_plus(keyword)}&type=discussions"
            response = self.session.get(url, timeout=30)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')

                # 提取讨论结果
                discussions = soup.find_all('div', class_='Box-row', limit=5)
                for disc in discussions:
                    title_elem = disc.find('a', class_='Link--primary')
                    if title_elem:
                        results.append({
                            'platform': 'GitHub Discussions',
                            'keyword': keyword,
                            'title': title_elem.get_text().strip(),
                            'url': urljoin('https://github.com', title_elem.get('href', '')),
                            'snippet': '',
                            'date': datetime.now().isoformat()
                        })
        except Exception as e:
            print(f"GitHub 搜索错误: {e}")

        return results

    def hackernews_search(self, keyword: str) -> List[Dict]:
        """搜索 Hacker News"""
        results = []
        try:
            # 使用 Algolia API
            url = f"https://hn.algolia.com/api/v1/search?query={quote_plus(keyword)}&tags=story&hitsPerPage=10"
            response = self.session.get(url, timeout=30)

            if response.status_code == 200:
                data = response.json()
                for hit in data.get('hits', []):
                    results.append({
                        'platform': 'Hacker News',
                        'keyword': keyword,
                        'title': hit.get('title', ''),
                        'url': f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}",
                        'snippet': hit.get('story_text', '')[:200] if hit.get('story_text') else '',
                        'points': hit.get('points', 0),
                        'date': datetime.fromtimestamp(hit.get('created_at_i', 0)).isoformat()
                    })
        except Exception as e:
            print(f"Hacker News 搜索错误: {e}")

        return results

    def zhihu_search(self, keyword: str) -> List[Dict]:
        """搜索知乎"""
        results = []
        try:
            # 知乎搜索 (需要模拟浏览器)
            url = f"https://www.zhihu.com/search?type=content&q={quote_plus(keyword)}"

            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            }

            response = self.session.get(url, headers=headers, timeout=30)

            # 知乎有反爬虫机制，记录尝试即可
            results.append({
                'platform': '知乎',
                'keyword': keyword,
                'title': '知乎搜索',
                'url': url,
                'snippet': '知乎搜索已触发，由于反爬虫机制，建议手动或登录后检查',
                'note': '可访问 https://www.zhihu.com/search?q=' + quote_plus(keyword),
                'date': datetime.now().isoformat()
            })
        except Exception as e:
            print(f"知乎搜索错误: {e}")

        return results

    def wikipedia_check(self, keyword: str) -> Dict:
        """检查 Wikipedia 页面是否存在"""
        result = {
            'platform': 'Wikipedia',
            'keyword': keyword,
            'exists': False,
            'url': '',
            'date': datetime.now().isoformat()
        }

        try:
            # 检查中文 Wikipedia
            url = f"https://zh.wikipedia.org/api/rest_v1/page/summary/{quote_plus(keyword)}"
            response = self.session.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()
                result['exists'] = True
                result['url'] = data.get('content_urls', {}).get('desktop', {}).get('page', '')
                result['title'] = data.get('title', '')
                result['extract'] = data.get('extract', '')[:200]
            else:
                # 检查英文 Wikipedia
                url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote_plus(keyword)}"
                response = self.session.get(url, timeout=10)

                if response.status_code == 200:
                    data = response.json()
                    result['exists'] = True
                    result['url'] = data.get('content_urls', {}).get('desktop', {}).get('page', '')
                    result['title'] = data.get('title', '')
                    result['extract'] = data.get('extract', '')[:200]

        except Exception as e:
            print(f"Wikipedia 检查错误: {e}")

        return result

    def generate_report(self):
        """生成监测报告"""
        md_report = f"""# 🔍 品牌提及监测报告

**监测时间:** {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}
**监测关键词:** {', '.join(BRAND_KEYWORDS)}

---

## 📊 监测汇总

| 平台 | 提及数量 | 状态 |
|------|---------|------|
"""

        # 统计各平台
        platform_counts = {}
        for mention in self.mentions:
            platform = mention.get('platform', 'Unknown')
            platform_counts[platform] = platform_counts.get(platform, 0) + 1

        for platform, count in sorted(platform_counts.items()):
            status = "✅" if count > 0 else "⏸️"
            md_report += f"| {platform} | {count} | {status} |\n"

        md_report += f"\n**总计:** {len(self.mentions)} 条提及\n\n---\n\n## 📋 详细记录\n\n"

        # 按平台分组列出
        for platform in sorted(platform_counts.keys()):
            md_report += f"### {platform}\n\n"

            platform_mentions = [m for m in self.mentions if m.get('platform') == platform]

            if not platform_mentions:
                md_report += "无相关提及。\n\n"
                continue

            for mention in platform_mentions:
                title = mention.get('title', 'N/A')
                url = mention.get('url', '')
                snippet = mention.get('snippet', '')
                note = mention.get('note', '')

                md_report += f"**{title}**\n\n"
                if url:
                    md_report += f"- 链接: {url}\n"
                if snippet:
                    md_report += f"- 摘要: {snippet[:150]}...\n"
                if note:
                    md_report += f"- 备注: {note}\n"
                md_report += "\n"

        md_report += """
---

## 💡 优化建议

1. **Wikipedia**: 如果还没有页面，建议在达到知名度要求后创建
2. **Reddit**: 在相关社区主动回答问题，自然提及品牌
3. **GitHub**: 参与开源讨论，建立技术权威性
4. **知乎**: 定期发布专业回答，提升中文 AI 可见性

---

*本报告由 brand-monitor.py 自动生成*
"""

        # 保存报告
        json_file = f"{REPORTS_DIR}/brand-mentions-{REPORT_DATE}.json"
        md_file = f"{REPORTS_DIR}/brand-mentions-{REPORT_DATE}.md"

        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump({
                'date': datetime.now().isoformat(),
                'keywords': BRAND_KEYWORDS,
                'total_mentions': len(self.mentions),
                'mentions': self.mentions
            }, f, ensure_ascii=False, indent=2)

        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_report)

        print(f"\n✅ 报告已保存:")
        print(f"  - JSON: {json_file}")
        print(f"  - Markdown: {md_file}")

        return json_file, md_file

    def run(self):
        """运行完整监测流程"""
        print("=" * 60)
        print("🔍 品牌提及监测")
        print("=" * 60)
        print(f"关键词: {', '.join(BRAND_KEYWORDS)}")
        print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()

        for keyword in BRAND_KEYWORDS:
            print(f"\n正在监测关键词: '{keyword}'")
            print("-" * 40)

            # Google
            print("📱 Google...", end=' ', flush=True)
            results = self.google_search(keyword)
            self.mentions.extend(results)
            print(f"{len(results)} 条")

            # Reddit
            print("👥 Reddit...", end=' ', flush=True)
            results = self.reddit_search(keyword)
            self.mentions.extend(results)
            print(f"{len(results)} 条")

            # GitHub
            print("💻 GitHub...", end=' ', flush=True)
            results = self.github_search(keyword)
            self.mentions.extend(results)
            print(f"{len(results)} 条")

            # Hacker News
            print("📰 Hacker News...", end=' ', flush=True)
            results = self.hackernews_search(keyword)
            self.mentions.extend(results)
            print(f"{len(results)} 条")

            # 知乎
            print("📚 知乎...", end=' ', flush=True)
            results = self.zhihu_search(keyword)
            self.mentions.extend(results)
            print(f"{len(results)} 条")

            # Wikipedia
            print("📖 Wikipedia...", end=' ', flush=True)
            wiki_result = self.wikipedia_check(keyword)
            if wiki_result['exists']:
                self.mentions.append(wiki_result)
                print("✓ 页面存在")
            else:
                print("✗ 页面不存在")

            time.sleep(1)  # 礼貌间隔

        # 生成报告
        self.generate_report()

        # 设置 GitHub Actions 环境变量
        if len(self.mentions) > 0:
            os.environ['NEW_MENTIONS'] = 'true'
            os.environ['MENTIONS_COUNT'] = str(len(self.mentions))
        else:
            os.environ['NEW_MENTIONS'] = 'false'

        os.environ['SUMMARY_REPORT'] = f"reports/brand-mentions-{REPORT_DATE}.md"

        print("\n" + "=" * 60)
        print(f"✅ 监测完成! 共发现 {len(self.mentions)} 条提及")
        print("=" * 60)

def create_template_configs():
    """创建配置模板"""
    google_alerts_template = """# Google Alerts 配置

创建以下 Google Alerts:

1. {brand_name}
   - 频率: 每周
   - 来源: 自动
   - 语言: 中文
   - 地区: 中国
   - 发送到: 您的邮箱

2. {keywords}
   - 频率: 每天
   - 来源: 讨论、新闻、博客
   - 语言: 中文

## 搜索技巧
site:reddit.com "{brand_name}"
site:zhihu.com "{brand_name}"
site:github.com "{brand_name}"

访问: https://www.google.com/alerts
"""

    discord_webhook_template = """
# Discord Webhook 配置

1. 在 Discord 服务器创建
2. 进入 Server Settings > Integrations > Webhooks
3. 点击 "New Webhook"
4. 复制 Webhook URL
5. 在 GitHub Secrets 中添加: DISCORD_WEBHOOK_URL

"""

    print("配置模板已显示")

if __name__ == '__main__':
    monitor = BrandMonitor()
    monitor.run()
