#!/usr/bin/env python3
"""
品牌内容定制工具
================

自动替换模板中的占位符为真实品牌信息

使用方式:
    python scripts/content-customizer.py

交互式提示输入品牌信息后自动替换所有文件

版本: 1.0.0
"""

import json
import os
import re
from pathlib import Path

# 文件列表
FILES_TO_CUSTOMIZE = [
    "index.html",
    "schema.json",
    "README.md",
    "README-GEO.md",
    "llms.txt"
]

def get_user_input():
    """获取用户输入的品牌信息"""
    print("=" * 60)
    print("  GEO Brand 内容定制工具")
    print("=" * 60)
    print()

    brand_info = {}

    # 必填信息
    brand_info['brand_name'] = input("1. 品牌名称 (例如: 云创科技): ").strip()
    brand_info['brand_english'] = input("2. 英文名称 (可选): ").strip() or brand_info['brand_name']
    brand_info['phone'] = input("3. 联系电话 (例如: 400-800-8888): ").strip()
    brand_info['email'] = input("4. 企业邮箱 (例如: contact@company.com): ").strip()
    brand_info['address'] = input("5. 公司地址 (例如: 北京市海淀区XXX路XXX号): ").strip()
    brand_info['city'] = input("6. 所在城市 (例如: 北京): ").strip() or "北京"
    brand_info['year'] = input("7. 成立年份 (例如: 2020): ").strip() or "2020"

    print()
    print("8. 服务项目 (用逗号分隔)")
    brand_info['service1'] = input("   服务1 (例如: 数字化转型咨询): ").strip()
    brand_info['service2'] = input("   服务2 (例如: 智能云解决方案): ").strip()
    brand_info['service3'] = input("   服务3 (例如: 数据分析服务): ").strip()

    print()
    print("9. 统计数据 (可选)")
    brand_info['customer_count'] = input("   客户数量 (例如: 300): ").strip() or "500"
    brand_info['satisfaction'] = input("   满意度 (例如: 97): ").strip() or "99"
    brand_info['rating'] = input("   平均评分 (例如: 4.8): ").strip() or "4.9"

    print()
    print("10. 社交媒体链接 (可选,直接回车跳过)")
    brand_info['wechat'] = input("    微信公众号ID: ").strip()
    brand_info['weibo'] = input("    微博账号: ").strip()
    brand_info['douyin'] = input("    抖音账号: ").strip()
    brand_info['xiaohongshu'] = input("    小红书账号: ").strip()

    return brand_info

def create_replacements(brand_info):
    """创建替换映射"""
    return {
        # 基础信息
        r'智云科技': brand_info['brand_name'],
        r'400-800-8888': brand_info['phone'],
        r'contact@zhiyuntech\.cn': brand_info['email'],
        r'contact@example\.com': brand_info['email'],

        # 地址
        r'北京市海淀区中关村大街1号智云大厦18层': brand_info['address'],
        r'详细街道地址，门牌号': brand_info['address'],
        r'省份': '省',

        # 年份
        r'2024': brand_info['year'],

        # 服务
        r'企业数字化转型咨询': brand_info['service1'],
        r'智能云解决方案': brand_info['service2'],
        r'数据分析与AI应用': brand_info['service3'],
        r'服务1': brand_info['service1'],
        r'服务2': brand_info['service2'],
        r'服务3': brand_info['service3'],

        # 统计数据
        r'500\+?': brand_info['customer_count'],
        r'99%': f"{brand_info['satisfaction']}%",
        r'4\.9': brand_info['rating'],

        # 示例数据
        r'80\+': '75+',
        r'100\+': f"{int(int(brand_info['customer_count']) * 0.3)}+",

        # 通用占位符
        r'您的品牌名': brand_info['brand_name'],
        r'XXX-XXX-XXXX': brand_info['phone'],
    }

def replace_in_file(filepath, replacements, dry_run=True):
    """在文件中执行替换"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        original = content
        changes = []

        for pattern, replacement in replacements.items():
            if re.search(pattern, content):
                count = len(re.findall(pattern, content))
                if not dry_run:
                    content = re.sub(pattern, replacement, content)
                changes.append(f"  - '{pattern}' -> '{replacement}' ({count}处)")

        if changes and not dry_run:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True, changes
        elif changes:
            return 'preview', changes
        else:
            return False, []

    except Exception as e:
        return False, [f"错误: {str(e)}"]

def main():
    """主程序"""
    print("\n" + "=" * 60)
    print("  GEO Brand 内容定制工具")
    print("=" * 60)
    print()

    # 获取用户输入
    brand_info = get_user_input()

    print()
    print("=" * 60)
    print("  预览替换内容")
    print("=" * 60)
    print()

    # 创建替换映射
    replacements = create_replacements(brand_info)

    # 预览模式
    total_changes = 0
    for filepath in FILES_TO_CUSTOMIZE:
        if not os.path.exists(filepath):
            print(f"⚠ {filepath} 不存在，跳过")
            continue

        result, changes = replace_in_file(filepath, replacements, dry_run=True)

        if result == 'preview' and changes:
            print(f"📄 {filepath}:")
            for change in changes:
                print(change)
            total_changes += len(changes)
            print()

    if total_changes == 0:
        print("没有需要替换的内容\n")
        return

    print(f"总计 {total_changes} 处替换\n")

    # 确认执行
    confirm = input("确认执行替换? (y/N): ").strip().lower()

    if confirm == 'y':
        print()
        print("=" * 60)
        print("  执行替换")
        print("=" * 60)
        print()

        for filepath in FILES_TO_CUSTOMIZE:
            if not os.path.exists(filepath):
                continue

            result, changes = replace_in_file(filepath, replacements, dry_run=False)

            if result:
                print(f"✅ {filepath}")
            elif result == 'preview':
                print(f"⚠️ {filepath} - 可能有编码问题")

        print()
        print("=" * 60)
        print("  替换完成!")
        print("=" * 60)
        print()
        print(f"品牌 '{brand_info['brand_name']}' 定制化完成")
        print()
        print("后续操作:")
        print("  1. git add -A")
        print("  2. git commit -m '更新品牌信息'")
        print("  3. git push")
        print()

    else:
        print("\n已取消操作\n")

if __name__ == '__main__':
    main()
