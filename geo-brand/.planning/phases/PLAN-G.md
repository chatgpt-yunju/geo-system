# Phase G: 完善GEO系统，支持豆包等中文AI平台

**Phase Goal:** 全面优化GEO系统，专门适配豆包、文心一言等中文AI平台，提升在中文AI搜索生态中的可见性和引用率。

---

## 1. 当前状态评估

### 已完成基础优化
- ✅ llms.txt - AI可发现性文件
- ✅ robots.txt - 14+ AI爬虫配置(含豆包)
- ✅ schema.json - 完整结构化数据
- ✅ index.html - AI引用优化
- ✅ README-GEO.md - 详细优化指南
- ✅ PWA支持 (manifest.json, sw.js)
- ✅ sitemap.xml - 增强站点地图
- ✅ tests/ - AI引用效果测试
- ✅ CI/CD - GitHub Actions workflow

---

## 2. 待完善任务

### Task G1: 豆包(字节跳动)生态优化
**目标:** 确保品牌在豆包、抖音搜索、VolcEngine中被正确识别

- [ ] **字节系爬虫配置完善**
  - Bytespider (字节爬虫) - 已配置但需优化
  - Toutiaospider (头条爬虫)
  - 检查robots.txt中字节系爬虫优先级

- [ ] **抖音搜索优化**
  - 添加抖音企业号链接到Schema
  - 在index.html添加抖音分享元数据
  - 创建抖音SEO优化指南

- [ ] **VolcEngine云搜索适配**
  - 配置火山引擎爬虫规则
  - 验证结构化数据符合火山规范

**验收标准:**
- 豆包能正确展示品牌名称、服务、联系方式
- 抖音搜索返回品牌官方页面
- [参考文档](https://www.volcengine.com/docs/6666/7253)

---

### Task G2: 文心一言(百度)深度优化
**目标:** 最大化百度文心一言的引用和推荐

- [ ] **百度AI爬虫细化配置**
  - Baiduspider (搜索引擎)
  - Baiduspider-image (图片)
  - Baiduspider-video (视频)
  - 确保爬虫配置与文心一言兼容

- [ ] **百度生态整合**
  - 添加百度百科链接验证
  - 百度地图商家标注
  - 百度百家号内容关联
  - 百度贴吧品牌讨论监测

- [ ] **文心一言特色Schema**
  - Implement Baidu-specific schema extensions
  - Add knowledge graph references
  - 百度百科/百度知道引用

**验收标准:**
- 文心一言"百度一下"搜索返回品牌信息
- 语音助手"小度"能识别品牌
- 百度地图显示商家信息

---

### Task G3: 通义千问(阿里)优化
**目标:** 适配通义千问和阿里生态

- [ ] **阿里系爬虫配置**
  - YisouSpider (神马搜索) - 阿里系
  - 淘宝搜索爬虫适配
  - 1688企业号优化

- [ ] **通义千问引用优化**
  - 确保内容符合通义千问的引用偏好
  - 微信公众号关联(如适用)
  - 钉钉企业信息同步

**验收标准:**
- 通义千问搜索结果展示品牌卡片
- 钉钉搜索能识别企业

---

### Task G4: 中文内容本地化增强
**目标:** 针对中文AI模型的训练数据特点优化

- [ ] **中文FAQ精细调优**
  - FAQ回答长度: 中文140-170字(目标字数)
  - 使用中文问句结构:"什么是"、"如何"、"为什么"
  - 添加中文口语化表达

- [ ] **中文语义标签增强**
  ```html
  <article itemscope itemtype="https://schema.org/Organization">
    <meta itemprop="name" content="品牌名称">
    <meta itemprop="alternateName" content="英文名">
    <meta itemprop="inLanguage" content="zh-CN">
  </article>
  ```

- [ ] **中文品牌权威背书**
  - 添加天眼查/企查查链接
  - 360企业名片链接
  - 启信宝企业认证

- [ ] **中文社交媒体整合**
  - 微信公众号(weixin.qq.com)
  - 小程序关联
  - 企业微信认证
  - 支付宝生活号

**验收标准:**
- FAQ被中文AI模型准确引用
- 品牌信息在中文搜索结果中完整显示
- 企业资质信息可被AI验证

---

### Task G5: 豆包API/插件集成(可选高级功能)
**目标:** 深度集成豆包API，创建品牌专属AI Agent

- [ ] **豆包Bot开发**
  - 创建豆包专用知识库
  - 配置品牌专属回复模板
  - Intent识别配置

- [ ] **火山方舟接入**
  - Model-as-a-Service集成
  - Embedding模型配置
  - 向量数据库连接

**验收标准:**
- 豆包Bot能准确回答品牌相关问题
- API响应时间<1s
- 知识库覆盖率>90%

**优先级:** P3 (高级功能，非必填)

---

### Task G6: 测试验证与监测
**目标:** 建立完整的中文AI平台测试体系

- [ ] **豆包效果测试**
  - 模拟豆包搜索查询
  - 验证回答引用来源
  - 测试相关推荐

- [ ] **文心一言测试**
  - "百度一下"搜索测试
  - 语音搜索测试("小度小度")
  - APP内搜索结果验证

- [ ] **通义千问测试**
  - 网页版搜索测试
  - APP版本测试
  - 钉钉集成测试

- [ ] **多平台对比报告**
  - 同一问题的不同AI回答对比
  - 引用准确性分析
  - 可见性评分报告

**验收标准:**
- 三大中文AI平台均能正确引用品牌
- 监测报告每周生成
- 错误率<5%

---

## 3. 依赖关系

```
G1 ─┬─ G2 ─┬─ G6
    │       │
G3 ─┴─ G4 ─┘
    │
G5 ─┘ (可选)
```

**核心路径:** G1 → G2 → G4 → G6

---

## 4. 成功标准 (与Phase Goal对齐)

| 指标 | Baseline | Target | 验证方式 |
|------|----------|--------|----------|
| 豆包品牌提及 | 0 | 3+/月 | 豆包搜索测试 |
| 文心一言准确率 | N/A | >80% | 人工评测 |
| 百度AI收录 | 0 | 收录 | site:查询 |
| 通义千问引用 | 0 | 1+/月 | 测试记录 |
| 中文NPS | N/A | >7/10 | 用户调研 |

---

## 5. 风险与缓解

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| 爬虫策略不兼容 | Medium | High | 与各平台官方文档同步 |
| API限额/付费 | Low | Medium | 设置预算预警 |
| 内容被封禁 | Low | High | 遵循平台内容规范 |
| 竞争品牌抢位 | Medium | Medium | 持续监测+快速响应 |

---

## 6. 执行计划

### Sprint 1 (Days 1-3): 基础设施
- G1: Byte系爬虫完美配置
- G2: 百度生态链接建立
- Update schemas 添加中文权威链接

### Sprint 2 (Days 4-6): 内容优化
- G4: 中文内容全面调优
- G3: 阿里系基础配置
- Update README-GEO with 中文策略

### Sprint 3 (Days 7-10): 测试上线
- G6: 完整测试验证
- 生成首份中文AI可见性报告
- 迭代优化

### Day 11: 验收交付
- 运行test-citation.py
- 生成对比报告
- 代码提交

---

## 7. 技术细节

### 需要修改的文件
- `robots.txt` - 添加/优化中文爬虫
- `schema.json` - 添加中文权威链接(sameAs)
- `index.html` - 增强中文语义标记
- `llms.txt` - 添加中文AI平台引用
- `scripts/test-citation.py` - 添加中文平台测试

### 需要创建的文件
- `.planning/reports/baidu-analysis.md`
- `.planning/reports/doubao-analysis.md`
- `scripts/test-chinese-ai.py`
- `.github/workflows/chinese-monitoring.yml`

---

**计划创建时间:** 2026-04-13
**计划执行人:** Claude Code
**预计完成:** 10天内

---

*下一步操作: 运行 `execute-phase` 开始执行*
