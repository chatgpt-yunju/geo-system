# 品牌配置示例

此文件用于配置品牌信息，替换模板中的占位符。

## 示例品牌配置

```yaml
品牌名称: 智云科技
英文名称: ZhiYun Tech

成立年份: 2020
总部地址: 北京市海淀区中关村大街1号智云大厦18层

联系方式:
  电话: 400-800-8888
  邮箱: contact@zhiyuntech.cn
  网站: https://zhiyuntech.cn

服务项目:
  服务1: 企业数字化转型咨询
  服务2: 智能云解决方案
  服务3: 数据分析与AI应用

团队规模: 80+人
客户数量: 300+家
满意度: 97%
平均评分: 4.8/5

社交媒体:
  微信: zhiyuntech
  微博: @智云科技官方
  抖音: @智云科技
  小红书: 智云科技
  LinkedIn: zhiyun-technology

企业认证:
  天眼查: https://www.tianyancha.com/company/zhiyuntech
  百度地图: https://map.baidu.com/search/智云科技
  百度百科: https://baike.baidu.com/item/智云科技
```

## 替换说明

使用以下命令批量替换：

```bash
# Linux/Mac
sed -i 's/品牌名称/智云科技/g' index.html schema.json README.md
ts/1/企业数字化转型咨询/g; s/服务2/智能云解决方案/g; s/服务3/数据分析与AI应用/g'

# 联系方式
sed -i 's/+86-XXX-XXXX-XXXX/400-800-8888/g; s/contact@example.com/contact@zhiyuntech.cn/g' index.html schema.json
ts/2024/2020/g'

# HTML实体
sed -i 's/&#21697;&#29260;&#21517;&#31216;/智云科技/g' index.html
```

## 替换后验证

```bash
# 检查替换结果
grep -n "智云科技" index.html schema.json | head -20

grep -n "企业数字化转型咨询" index.html | head -10

grep -n "400-800-8888" index.html schema.json
```

*此模板使用虚构数据，请根据实际情况修改为真实信息
