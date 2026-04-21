# GEO Brand 部署指南

> 将优化后的品牌网站部署到 GitHub Pages

---

## 📊 当前状态

### Git 提交记录
```
共 7 次提交待推送:
1. 5ffd090 - Phase G: 完成中文AI平台支持
2. d6b0a59 - 完善中文AI爬虫配置
3. 2db768d - 添加中文AI平台验证报告
4. 9bb0d59 - H1: 添加Kimi支持
5. 7f7051e - H2: 添加智谱AI支持
6. 73cf3a4 - H3-H4: 添加6个中文AI平台
7. 14a8be0 - 内容定制: 使用示例数据填充品牌信息 (最新)
```

### 项目统计
- **总代码**: 4,000+ 行
- **AI平台**: 21+ 个
- **自动化脚本**: 4 个
- **文档**: 5 份

---

## 🚀 部署步骤

### Step 1: 推送代码到 GitHub

```bash
# 推送所有提交
git push origin main
```

**如果遇到凭据问题:**
```bash
# 配置凭据存储
git config --global credential.helper store

# 再次推送
git push origin main

# 输入 GitHub 用户名和 Token
Username: your-github-username
Password: your-github-token
```

### Step 2: 启用 GitHub Pages

1. 访问 `https://github.com/chatgpt-yunju/geo-brand`
2. 点击 **Settings** 标签
3. 左侧菜单选择 **Pages**
4. **Source** 选择: `Deploy from a branch`
5. **Branch** 选择: `main` / `/(root)`
6. 点击 **Save**

**等待 2-5 分钟**, 然后访问:
```
https://chatgpt-yunju.github.io/geo-brand/
```

### Step 3: 验证部署

**检查清单:**
- [ ] 首页正常显示
- [ ] llms.txt 可访问 (`/llms.txt`)
- [ ] robots.txt 可访问 (`/robots.txt`)
- [ ] schema.json 可访问 (`/schema.json`)
- [ ] 所有链接正常

### Step 4: 运行测试脚本

```bash
# 基础测试
python scripts/test-citation.py https://chatgpt-yunju.github.io/geo-brand "智云科技"

# 中文AI平台测试
python scripts/test-chinese-ai.py https://chatgpt-yunju.github.io/geo-brand "智云科技"
```

---

## 📝 后续优化清单

### 高优先级 (立即执行)

- [ ] **替换为真实品牌信息**
  ```bash
  # 示例命令
  sed -i 's/智云科技/您的品牌名/g' index.html schema.json
  sed -i 's/400-800-8888/真实电话/g' index.html schema.json
  sed -i 's/contact@zhiyuntech.cn/真实邮箱/g' index.html schema.json
  ```

- [ ] **添加真实图片**
  - `icons/icon-192x192.png`
  - `icons/icon-512x512.png`
  - `screenshots/desktop.png`
  - `screenshots/mobile.png`

- [ ] **更新企业认证链接**
  ```json
  // schema.json
  "sameAs": [
    "https://www.tianyancha.com/company/实际企业ID",
    "https://map.baidu.com/place/实际地点ID"
  ]
  ```

### 中优先级 (本周内)

- [ ] **配置 GitHub Secrets** (可选)
  - Settings → Secrets → Actions
  - 添加 `DISCORD_WEBHOOK_URL`
  - 添加 `EMAIL_WEBHOOK`

- [ ] **启用 GitHub Actions**
  - 自动监测品牌提及
  - 查看 Actions 运行状态

- [ ] **提交 Sitemap**
  - 百度站长平台
  - 搜狗站长平台
  - Bing Webmaster Tools

### 低优先级 (后续优化)

- [ ] **社交媒体账号**
  - 创建微信公众号
  - 创建抖音企业号
  - 创建小红书品牌号

- [ ] **百度百科页面**
  - 达到知名度要求后创建

- [ ] **企业资质认证**
  - 天眼查企业认证
  - 百度地图商家认证

---

## 🧪 测试验证

### 在线验证

**使用在线工具:**
```
1. Schema 验证:
   https://validator.schema.org/
   输入: https://chatgpt-yunju.github.io/geo-brand/schema.json

2. Rich Results:
   https://search.google.com/test/rich-results
   输入: https://chatgpt-yunju.github.io/geo-brand/

3. 页面速度:
   https://pagespeed.web.dev/
   输入: https://chatgpt-yunju.github.io/geo-brand/
```

### AI 平台测试

**豆包测试:**
1. 访问 https://www.doubao.com
2. 问: "智云科技是做什么的？"
3. 验证是否正确引用

**文心一言测试:**
1. 访问 https://yiyan.baidu.com
2. 问: "告诉我关于智云科技"
3. 验证信息准确性

**Kimi测试:**
1. 访问 https://kimi.moonshot.cn
2. 问: "智云科技的服务流程"
3. 验证步骤完整性

---

## 🔧 常见问题

### Q1: GitHub Pages 404 错误
**解决:**
- 等待 5-10 分钟
- 检查仓库是否为 Public
- 确认 Pages 设置正确

### Q2: 资源路径错误 (CSS/JS 404)
**解决:**
- 检查相对路径 `./` vs `/`
- 确保所有资源路径正确

### Q3: 中文乱码
**解决:**
- 确认文件编码为 UTF-8
- 添加 `<meta charset="UTF-8">`

### Q4: Schema 验证失败
**解决:**
- 检查 JSON 语法
- 确保所有必需字段
- 使用 Schema 验证工具

---

## 📞 支持资源

- **项目仓库**: https://github.com/chatgpt-yunju/geo-brand
- **GitHub Pages**: https://chatgpt-yunju.github.io/geo-brand/
- **README**: ./README.md
- **GEO指南**: ./README-GEO.md
- **Kimi指南**: ./KIMI-OPTIMIZATION.md
- **智谱指南**: ./ZHIPUAI-OPTIMIZATION.md

---

## ✅ 部署完成清单

- [ ] 代码推送到 GitHub
- [ ] GitHub Pages 启用成功
- [ ] 网站在线可访问
- [ ] llms.txt 可访问
- [ ] robots.txt 可访问
- [ ] Schema 验证通过
- [ ] 移动端显示正常
- [ ] AI平台测试完成
- [ ] 品牌信息已替换
- [ ] 图片资源已添加

---

**部署指南版本**: 1.0.0  
**创建日期**: 2026-04-13  
**最后更新**: 2026-04-13
