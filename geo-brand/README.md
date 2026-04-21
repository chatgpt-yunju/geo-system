# GEO 品牌优化项目

让AI大模型（豆包、DeepSeek、Kimi、ChatGPT、Claude、Gemini等）更好收录您的品牌。

## 什么是 GEO？

**GEO (Generative Engine Optimization)** 是专为 AI 大模型设计的优化技术。与传统 SEO 不同，GEO 专注于让 ChatGPT、Claude、Gemini、Perplexity 等 AI 助手能够准确理解和引用您的品牌信息。

### 为什么 GEO 很重要？

- 📈 AI 引用流量同比增长 +527%
- 🎯 品牌提及比传统外链对 AI 可见性影响大 3 倍
- ⏰ 仅 23% 的营销人员投资 GEO（早期采用者优势明显）
- 🚀 仅 5% 的网站配置了 llms.txt 文件

---

## 功能特性

### 基础 SEO/GEO 优化

- ✅ **结构化数据** - JSON-LD Schema标记，便于AI抓取
- ✅ **语义化HTML** - 使用语义标签，便于AI理解内容
- ✅ **多维度品牌展示** - 品牌故事、核心价值、优势、服务范围
- ✅ **FAQ常见问题** - AI常用问答格式，提高收录概率
- ✅ **完整SEO优化** - Meta标签、Open Graph、Twitter Card
- ✅ **Sitemap** - XML站点地图，帮助爬虫索引
- ✅ **Robots.txt** - 优化AI爬虫访问策略

### GEO 专属优化 (2026新版)

- 🆕 **llms.txt** - AI 可发现性标准文件（<5% 网站拥有）
- 🆕 **AI Citability 优化** - 134-167 字自包含内容块
- 🆕 **14+ AI 爬虫配置** - GPTBot、ClaudeBot、PerplexityBot 等分级策略
- 🆕 **丰富 Schema** - Organization、LocalBusiness、FAQPage、HowTo 完整覆盖
- 🆕 **品牌权威性信号** - sameAs、AggregateRating、knowsAbout
- 🆕 **E-E-A-T 增强** - 经验、专业性、权威性、可信度

---

## 文件结构

```
geo-brand/
├── index.html          # 主页面（含完整GEO优化）
├── schema.json         # 结构化数据（可单独使用）
├── sitemap.xml         # XML站点地图（增强版）
├── robots.txt          # 爬虫规则（14+AI爬虫配置）
├── llms.txt            # AI可发现性标准文件 ⭐
├── README.md           # 说明文档（本文档）
└── README-GEO.md       # GEO优化详细指南 📚
```

---

## 支持的 AI 爬虫

本模板已为以下 AI 爬虫进行了优化配置：

### Tier 1 - 核心爬虫 (必须允许)
| 爬虫 | 平台 | 用户规模 |
|------|------|----------|
| GPTBot | OpenAI/ChatGPT | 3亿+ 周活 |
| OAI-SearchBot | ChatGPT Search | - |
| ChatGPT-User | ChatGPT 浏览 | - |
| ClaudeBot | Anthropic/Claude | 持续增长 |
| PerplexityBot | Perplity AI | 高质流量 |

### Tier 2 - 重要爬虫 (建议允许)
- Google-Extended (Gemini 训练)
- Applebot-Extended (Apple Intelligence, 20亿+设备)
- Amazonbot (Alexa)
- FacebookBot (Meta AI, 30亿+应用用户)

### Tier 3 - 中文 AI 平台
- Baiduspider (文心一言)
- Bytespider (豆包)
- Sogou web spider
- 360Spider
- YisouSpider (神马)

---

## 快速开始

### 1. 个性化配置

#### 修改品牌信息 (必须)

打开以下文件，将所有占位符替换为您的品牌实际信息：

**index.html:**
- 第 6 行: `<title>智云科技 | 专业服务商...</title>`
- 第 7 行: `<meta name="description" content="...">`
- 第 800 行: `<h1 class="logo">智云科技</h1>`
- 联系方式、服务描述、FAQ 内容等

**schema.json:**
- "智云科技" → 您的品牌名
- 所有 URL 和联系方式
- 服务项目和价格

**llms.txt:**
- 描述、关键信息、联系方式

**robots.txt:**
- (可选) 调整特定爬虫策略

### 2. 部署到 GitHub Pages

```bash
# 1. 推送到 GitHub 仓库
git add .
git commit -m "优化GEO配置"
git push origin main

# 2. 在仓库 Settings -> Pages 中启用
# Source: Deploy from a branch
# Branch: main / root
```

### 3. 验证优化

```bash
# 测试 llms.txt 可访问
curl https://您的域名.com/llms.txt

# 验证 Schema 结构化数据
# 访问: https://validator.schema.org/

# 测试 AI 引用效果
# 在 ChatGPT 中问: "请介绍 [您的品牌]"
```

---

## SEO/GEO 优化要点

### 必须修改的内容

1. **智云科技** - 请修改为您的品牌
2. **品牌描述** - 100-200字品牌简介，含关键词
3. **核心服务** - 列出主要服务/产品
4. **FAQ问题** - 添加用户常问问题，每个回答140-170字
5. **联系方式** - 电话、邮箱、地址
6. **统计数据** - 客户数、满意度、成立年份等

### 推荐内容结构

- 第1段: 品牌定位 + 成立时间 + 核心业务(50-80字)
- 第2段: 核心优势 + 服务数据 + 客户规模(70-100字)
- 第3段: 覆盖区域 + 成功案例 + 联系方式(50-70字)

---

## 结构化数据 (Schema.org)

已添加以下 JSON-LD 类型：

| Schema 类型 | 用途 |
|------------|------|
| WebSite | 网站基本信息 + 搜索功能 |
| Organization | 组织信息 + 社交媒体链接 |
| LocalBusiness | 本地商家 + 地理位置 |
| FAQPage | 常见问题（AI问答核心）|
| HowTo | 服务流程说明 |
| BreadcrumbList | 面包屑导航 |
| Brand | 品牌信息 |
| OfferCatalog | 服务/产品目录 |
| AggregateRating | 评分和评论 |

---

## GEO 测试清单

### 部署前检查

- [ ] 替换所有智云科技占位符
- [ ] 修改描述和联系方式
- [ ] FAQ 回答 140-170 字
- [ ] 包含具体数据（客户数、成功率等）
- [ ] URL 使用绝对路径 (https://...)

### 部署后检查

- [ ] llms.txt 可访问 (https://您的域名/llms.txt)
- [ ] robots.txt 配置正确
- [ ] Schema 验证通过
- [ ] 移动端显示正常
- [ ] ChatGPT/Claude 能引用品牌信息

---

## 进阶阅读

📖 **[GEO 优化完整指南](./README-GEO.md)**

包含以下内容：
- AI Citability 评分方法
- llms.txt 规范详解
- 品牌提及建设策略
- 平台特定优化指南
- 月度检查清单

---

## 参考资源

- [GEO-SEO-Claude](https://github.com/zubair-trabzada/geo-seo-claude) - 本项目的参考来源
- [llms.txt 规范](https://llmstxt.org/)
- [Schema.org](https://schema.org/)
- [OpenAI 爬虫文档](https://platform.openai.com/docs/bots/overview)

---

## 许可证

MIT License - 可自由使用、修改和分发

---

**构建于 AI 搜索时代 🚀**

如有问题或建议，欢迎提交 Issue 或 PR！
