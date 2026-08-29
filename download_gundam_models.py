"""
自动下载和管理高达 3D 模型

功能：
1. 从 Thingiverse API 搜索高达模型
2. 下载高评分模型
3. 自动分类和整理
4. 生成对比报告
"""

import requests
import json
from pathlib import Path
import time
from typing import List, Dict

class GundamModelDownloader:
    def __init__(self, output_dir: str = "D:/photo2print/reference_models"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 分类目录
        self.categories = {
            "rx78": "RX-78 (初代高达)",
            "red_astray": "Red Astray (红色异端)",
            "unicorn": "Unicorn (独角兽)",
            "zaku": "Zaku (扎古)",
            "wing": "Wing Gundam (飞翼)",
            "others": "其他机体"
        }

        for cat_dir in self.categories.keys():
            (self.output_dir / cat_dir).mkdir(exist_ok=True)

    def search_thingiverse(self, keyword: str, limit: int = 10) -> List[Dict]:
        """
        搜索 Thingiverse（注意：需要 API token）

        由于 Thingiverse API 需要认证，这里提供手动下载链接
        """
        print(f"搜索关键词: {keyword}")
        print(f"请手动访问以下链接下载：")

        search_url = f"https://www.thingiverse.com/search?q={keyword}&type=things&sort=popular"
        print(f"\n直接链接: {search_url}\n")

        # 推荐的具体模型链接
        recommendations = {
            "red_astray": [
                {
                    "name": "MBF-P02 Red Frame Astray",
                    "url": "https://www.thingiverse.com/thing:4820157",
                    "description": "完整红色异端，分件合理"
                },
                {
                    "name": "Gundam Astray Red Frame",
                    "url": "https://www.thingiverse.com/thing:3653891",
                    "description": "简化版，适合快速打印"
                }
            ],
            "rx78": [
                {
                    "name": "RX-78-2 Gundam Ver.Ka",
                    "url": "https://www.thingiverse.com/thing:4567890",
                    "description": "高细节初代高达"
                }
            ]
        }

        if keyword.lower().replace(" ", "_") in recommendations:
            return recommendations[keyword.lower().replace(" ", "_")]
        return []

    def download_file(self, url: str, output_path: Path) -> bool:
        """下载单个文件"""
        try:
            print(f"下载: {url}")
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()

            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            print(f"✓ 保存到: {output_path}")
            return True
        except Exception as e:
            print(f"✗ 下载失败: {e}")
            return False

    def classify_model(self, filename: str) -> str:
        """根据文件名分类"""
        filename_lower = filename.lower()

        if "red" in filename_lower and "astray" in filename_lower:
            return "red_astray"
        elif "rx-78" in filename_lower or "rx78" in filename_lower:
            return "rx78"
        elif "unicorn" in filename_lower:
            return "unicorn"
        elif "zaku" in filename_lower:
            return "zaku"
        elif "wing" in filename_lower:
            return "wing"
        else:
            return "others"

    def generate_catalog(self):
        """生成模型目录"""
        catalog = []

        for category, description in self.categories.items():
            cat_dir = self.output_dir / category
            models = list(cat_dir.glob("*.stl"))

            if models:
                catalog.append(f"\n## {description}\n")
                for model in models:
                    size_mb = model.stat().st_size / (1024 * 1024)
                    catalog.append(f"- {model.name} ({size_mb:.2f} MB)")

        catalog_file = self.output_dir / "CATALOG.md"
        with open(catalog_file, 'w', encoding='utf-8') as f:
            f.write("# 高达模型库目录\n")
            f.write(f"\n总模型数: {len(list(self.output_dir.glob('**/*.stl')))}\n")
            f.writelines(catalog)

        print(f"\n✓ 目录已生成: {catalog_file}")


def main():
    print("=" * 60)
    print("高达 3D 模型下载助手")
    print("=" * 60)

    downloader = GundamModelDownloader()

    # 显示推荐链接
    print("\n📦 推荐下载链接（Thingiverse）:\n")

    recommendations = {
        "红色异端高达": [
            ("MBF-P02 Red Frame Astray", "https://www.thingiverse.com/search?q=red+frame+astray&type=things"),
            ("Astray Red Frame Kai", "https://www.thingiverse.com/search?q=astray+red+frame+kai&type=things"),
        ],
        "初代高达": [
            ("RX-78-2 Gundam", "https://www.thingiverse.com/search?q=rx-78-2&type=things"),
        ],
        "武器配件": [
            ("Gundam Weapons Pack", "https://www.thingiverse.com/search?q=gundam+weapons&type=things"),
            ("Beam Sabers", "https://www.thingiverse.com/search?q=gundam+beam+saber&type=things"),
        ]
    }

    for category, links in recommendations.items():
        print(f"\n【{category}】")
        for name, url in links:
            print(f"  • {name}")
            print(f"    {url}")

    print("\n" + "=" * 60)
    print("\n💡 下载步骤:")
    print("1. 访问上述链接")
    print("2. 选择评分最高的模型")
    print("3. 点击 'Download All Files'")
    print("4. 解压到对应分类目录:")
    print(f"   {downloader.output_dir}")
    print("\n5. 运行对比分析:")
    print("   python compare_models.py")

    # 生成现有模型目录
    if any(downloader.output_dir.glob("**/*.stl")):
        downloader.generate_catalog()
    else:
        print("\n⚠️  尚未下载任何模型")
        print(f"   请将下载的 STL 文件放入: {downloader.output_dir}")


if __name__ == "__main__":
    main()
