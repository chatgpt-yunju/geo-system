# GEO (Generative Engine Optimization) 优化指南

> 基于 [geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) 最佳实践

---

## 什么是 GEO？

**GEO (Generative Engine Optimization，生成式引擎优化)** 是一种针对 AI 大模型搜索引擎优化网站可见性的策略。

传统 SEO 优化的是 Google、百度等传统搜索引擎的排名，而 **GEO 优化的是 ChatGPT、Claude、Perplexity、Gemini 等 AI 助手的引用和推荐**。

## 为什么 GEO 很重要？

根据 2025-2026 年的行业数据：

| 指标 | 数值 |
|------|------|
| GEO 服务市场规模 | $8.5亿+（预计2031年达到73亿） |
| AI 引用流量同比增长 | +527% |
| AI 流量转化率 vs 传统搜索 | 4.4倍 |
| 品牌提及 vs 外链对 AI 可见性影响 | 3倍相关性 |
| 营销人员投资 GEO 的比例 | 仅23% |

**关键洞察：** 早期采用者享有显著优势，因为目前只有不到 5% 的网站配置了 llms.txt 文件。

---

## GEO 优化核心原则

### 1. AI 可引用性 (Citability)

AI 模型最优引用的内容具有以下特征：

**理想引用段落特征：**
- **字数：134-167字**（研究显示这是 AI 模型最常引用的长度）
- **自包含性**：无需上下文即可理解
- **富含数据**：包含具体数字、百分比、统计结果
- **结构化格式**：使用清晰的标题、列表、表格
- **直接回答问题**：可用于直接回答用户查询

**内容评分维度：**

| 维度 | 权重 | 评价标准 |
|------|------|----------|
| Answer Block Quality | 25% | 是否直接回答问题，能否被 AI 逐字引用 |
| Self-Containment | 20% | 内容是否独立完整，无需上下文 |
| Structural Readability | 20% | 格式是否清晰（列表、表格、加粗关键词）|
| Statistical Density | 20% | 包含数字、数据、统计 |
| Uniqueness | 15% | 是否包含原创见解或独家数据 |

### 2. AI 爬虫访问控制

#### 爬虫分级策略

**Tier 1 - 核心爬虫（务必允许）：**

| 爬虫 | 运营商 | 说明 |
|------|--------|------|
| GPTBot | OpenAI | ChatGPT 浏览与搜索（3亿+周活用户） |
| OAI-SearchBot | OpenAI | ChatGPT 搜索专用（无训练用途） |
| ChatGPT-User | OpenAI | 用户主动浏览请求代理 |
| ClaudeBot | Anthropic | Claude AI 搜索与分析 |
| PerplexityBot | Perplexity | Perplexity AI 搜索（总是显示来源链接） |

**Tier 2 - 重要爬虫（建议允许）：**

| 爬虫 | 运营商 | 说明 |
|------|--------|------|
| Google-Extended | Google | Gemini 训练（不影响 Google 搜索排名） |
| Applebot-Extended | Apple | Apple Intelligence（20亿+设备） |
| Amazonbot | Amazon | Alexa 语音回答 |
| FacebookBot | Meta | Meta AI（30亿+应用用户） |

**Tier 3 - 训练爬虫（可选）：**

| 爬虫 | 运营商 | 说明 |
|------|--------|------|
| CCBot | Common Crawl | 多家 AI 公司训练数据来源 |
| anthropic-ai | Anthropic | Claude 模型训练（非实时搜索） |
| Bytespider | ByteDance | 豆包/TikTok AI（西方市场可阻止） |

#### 推荐的 robots.txt 配置

```
# Tier 1 - 核心 AI 爬虫（必须允许）
User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

# Tier 2 - 重要爬虫（建议允许）
User-agent: Google-Extended
Allow: /

User-agent: Applebot-Extended
Allow: /

User-agent: Amazonbot
Allow: /

User-agent: FacebookBot
Allow: /

# 中文 AI 平台爬虫
User-agent: Baiduspider
Allow: /

User-agent: Bytespider
Allow: /
```

### 3. llms.txt - AI 网站指引文件

**什么是 llms.txt？**

由 fast.ai 创始人 Jeremy Howard 于 2024 年 9 月提出的新标准，类似于 robots.txt（告诉爬虫不要访问什么），但相反——**告诉 AI 系统应该了解什么**。

**llms.txt 的好处：**
1. **更快的 AI 理解** - AI 从单文件即可理解网站，无需爬几十页
2. **控制的叙述** - 你决定展示哪些页面和事实
3. **更高的引用准确性** - AI 能引用正确的权威页面
4. **减少误解** - 关键事实明确展示，减少 AI "幻觉"
5. **先行者优势** - 仅 5% 的网站有此文件

**llms.txt 格式规范：**

```markdown
# [网站名称]

> [一句话描述，200字符以内]

## Docs

- [页面标题](URL): 简述页面内容

## Optional

- [次要页面](URL): 简述

## Key Facts

- 成立于[年份]
- 总部：[城市，国家]
- 服务客户数

## Contact

- 网站：https://example.com
- 邮箱：contact@example.com
```

### 4. 品牌权威性信号

**品牌提及 (Brand Mentions) 比传统外链更重要**

研究显示，品牌提及与 AI 可见性的相关性是传统外链的 3 倍。

**关键平台列表：**

1. **Wikipedia** - 最强实体识别信号
2. **Reddit** - AI 训练数据中的重要来源
3. **YouTube** - 视频内容被大量引用
4. **LinkedIn** - 专业背书
5. **行业权威网站** - 建立垂直领域权威

**获取品牌提及的策略：**
- 创建高质量官方内容被引用
- 主动联系行业博客和媒体报道
- 在 Reddit 等社区专业地回答相关问题
- 制作 YouTube 教程或案例研究视频
- 建立企业 Wikipedia 页面（满足知名度要求）

### 5. 结构化数据增强

本模板已包含完善的 JSON-LD Schema：

```json
{
  "@context": "https://schema.org",
  "@graph": [
    { "@type": "WebSite" },
    { "@type": "Organization" },
    { "@type": ["LocalBusiness", "ProfessionalService"] },
    { "@type": "FAQPage" },
    { "@type": "BreadcrumbList" },
    { "@type": "HowTo" }
  ]
}
```

**关键 Schema 类型：**

- **Organization**: 企业基础信息、sameAs 社交链接
- **LocalBusiness**: 本地搜索优化、GeoCoordinates
- **FAQPage**: 问答结构化（AI 问答引用核心）
- **HowTo**: 服务流程说明
- **BreadcrumbList**: 面包屑导航

---

## 平台特定优化

### ChatGPT / OpenAI

**优化要点：**
- GPTBot 必须可访问
- 确保内容可被 OAI-SearchBot 索引
- 提供直接、事实性的回答

**测试方法：**
直接问 ChatGPT："介绍一下 [你的品牌]"

### Claude / Anthropic

**优化要点：**
- ClaudeBot 必须可访问
- anthropic-ai 训练爬虫可选允许
- 强调原创内容（Claude 重视可信度）

**测试方法：**
直接问 Claude："告诉我关于 [你的品牌] 的信息"

### Perplexity

**优化要点：**
- PerplexityBot 必须可访问（总是显示来源链接）
- 提供优质引用内容可获得直接流量
- 更新频率高（Perplexity 重视实时性）

**测试方法：**
搜索："[你的品牌]  adalah..."

### Google AI Overviews

**优化要点：**
- 传统 SEO 仍然重要
- Google-Extended 允许（用于 Gemini 训练）
- 强调 E-E-A-T（经验、专业性、权威性、可信度）

### Gemini

**优化要点：**
- Google-Extended 允许
- 多模态内容（图片+文字）表现更佳
- 首选权威来源

---

## 内容优化最佳实践

### FAQ 优化

**✅ 好的 FAQ 回答：**

> 品牌名称是成立于2024年的专业服务机构，主要提供三大类核心服务。我们拥有一支由资深专家组成的团队，平均从业经验超过5年，已成功服务超过500家企业客户。

**特点：** 147字、自包含、具体数据（成立年份、服务类别数、经验年数、客户数）

**❌ 差的 FAQ 回答：**

> 我们是专业的服务商，提供优质服务。

**问题：** 28字、过于简短、无具体信息、无法被引用

### 品牌介绍优化

**包含元素：**
1. 成立年份和地点
2. 服务/产品数量
3. 客户数量
4. 覆盖地区
5. 关键成就/荣誉
6. 定价范围
7. 联系方式

### 页面结构优化

**标题层级 (H1-H6)：**
```
H1: 品牌名称 + 核心价值（每页 1 个）
H2: 主要章节标题
H3: 子章节标题
H4: 具体内容分类
```

**语义化 HTML：**
- 使用 `<article>` 包裹独立内容块
- 使用 `<section>` 划分内容区域
- 使用 `<nav>` 标识导航
- 使用 `<main>` 标记主要内容
- 使用 `<header>` 和 `<footer>` 标识
- 添加 ARIA 标签提升可访问性

---

## 月度 GEO 检查清单

### 每周检查
- [ ] 网站可访问性（测试直达）
- [ ] robots.txt 有效（无阻断）
- [ ] FAQ 内容准确及时

### 每月检查
- [ ] llms.txt 更新（如有新内容）
- [ ] schema.json 验证（使用 Google 富文本测试）
- [ ] 社交链接有效
- [ ] 数据统计更新（客户数、满意度等）

### 每季度检查
- [ ] AI 引用搜索结果测试
- [ ] 品牌提及监测
- [ ] 竞争对手分析
- [ ] 内容更新（保持新鲜感）

---

## 测试与验证

### 1. 机器人访问测试

访问：
- `https://yourdomain.com/robots.txt`
- 确认所有 Tier 1 爬虫允许访问

### 2. llms.txt 验证

访问：
- `https://yourdomain.com/llms.txt`
- 确认格式正确（H1 标题、blockquote、H2 分区）

### 3. 结构化数据测试

使用 Google 富文本测试工具：
- [search.google.com/test/rich-results](https://search.google.com/test/rich-results)

### 4. AI 引用测试

**ChatGPT 测试：**
```
请介绍一下 [你的品牌]
[你的品牌] 的服务价格是多少？
如何联系 [你的品牌]？
```

**Claude 测试：**
```
告诉我关于 [你的品牌] 的信息
[你的品牌] 有什么优势？
```

**Perplexity 测试：**
```
[你的品牌] review
[你的品牌] vs [竞对]
```

---

## 工具与资源

### 验证工具
- [Google Rich Results Test](https://search.google.com/test/rich-results)
- [Schema.org Validator](https://validator.schema.org/)
- [Robots.txt Tester](https://www.google.com/webmasters/tools/robots-testing-tool)

### 爬虫检测
- 服务器日志分析（查看 GPTBot、ClaudeBot 访问）
- Google Analytics 4 引荐来源审核

### 品牌提及监测
- Google Alerts
- Mention
- Brand24

---

## 进一步优化建议

1. **创建 YouTube 内容**
   - 制作品牌介绍视频
   - 产品/服务教程视频
   - 客户案例研究

2. **建立 Reddit 存在**
   - 在专业社区回答问题
   - 分享有价值的内容
   - 自然提及品牌

3. **维基百科页面**
   - 达到知名度要求后创建
   - 使用中立、事实性语言
   - 提供可靠来源

4. **行业权威背书**
   - 获取行业媒体报道
   - 专业博客客座文章
   - 行业协会认证

5. **持续内容更新**
   - 定期发布行业洞察
   - 更新数据和案例
   - 分享专业知识

---

## 参考资料

- [GEO-SEO-Claude Project](https://github.com/zubair-trabzada/geo-seo-claude)
- [llms.txt Specification](https://llmstxt.org/)
- [Schema.org Structured Data](https://schema.org/)
- [OpenAI Crawler Documentation](https://platform.openai.com/docs/bots/overview)
- [Anthropic Crawler Documentation](https://www.anthropic.com/crawlers)

---

## 许可证

本 GEO 优化指南基于 MIT 许可证开源。

**构建于 AI 搜索时代。**
