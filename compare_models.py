"""
对比 AI 生成模型和专业模型

功能：
1. 加载两个模型
2. 对比面数、体积、细节
3. 生成可视化对比报告
4. 导出合并模型
"""

import trimesh
import numpy as np
from pathlib import Path
import sys


def analyze_model(mesh_path: Path) -> dict:
    """分析单个模型的属性"""
    mesh = trimesh.load(str(mesh_path), force='mesh')
    if isinstance(mesh, trimesh.Scene):
        mesh = mesh.to_mesh()

    analysis = {
        'path': mesh_path.name,
        'faces': len(mesh.faces),
        'vertices': len(mesh.vertices),
        'volume': float(mesh.volume) if mesh.is_volume else 0,
        'area': float(mesh.area),
        'extents': [float(x) for x in mesh.extents],
        'watertight': mesh.is_watertight,
        'euler_number': mesh.euler_number,
        'bounds': [
            [float(x) for x in mesh.bounds[0]],
            [float(x) for x in mesh.bounds[1]]
        ]
    }

    return analysis, mesh


def compare_models(ai_model_path: str, reference_model_path: str):
    """对比两个模型"""
    print("=" * 70)
    print("模型对比分析")
    print("=" * 70)
    print()

    # 加载模型
    print(f"AI 生成模型: {ai_model_path}")
    ai_analysis, ai_mesh = analyze_model(Path(ai_model_path))

    print(f"参考模型: {reference_model_path}")
    ref_analysis, ref_mesh = analyze_model(Path(reference_model_path))

    print()
    print("=" * 70)
    print("详细对比")
    print("=" * 70)
    print()

    # 基础属性对比
    comparisons = [
        ("面数 (Faces)", ai_analysis['faces'], ref_analysis['faces']),
        ("顶点数 (Vertices)", ai_analysis['vertices'], ref_analysis['vertices']),
        ("表面积 (Area)", f"{ai_analysis['area']:.2f}", f"{ref_analysis['area']:.2f}"),
        ("体积 (Volume)", f"{ai_analysis['volume']:.3f}", f"{ref_analysis['volume']:.3f}"),
        ("水密性 (Watertight)", ai_analysis['watertight'], ref_analysis['watertight']),
    ]

    for name, ai_val, ref_val in comparisons:
        print(f"{name:25} | AI: {str(ai_val):20} | 参考: {str(ref_val):20}")

    # 尺寸对比
    print()
    print("尺寸对比 (Extents):")
    axes = ['X', 'Y', 'Z']
    for i, axis in enumerate(axes):
        ai_ext = ai_analysis['extents'][i]
        ref_ext = ref_analysis['extents'][i]
        diff = ((ai_ext - ref_ext) / ref_ext * 100) if ref_ext > 0 else 0
        print(f"  {axis} 轴: AI={ai_ext:.3f}, 参考={ref_ext:.3f}, 差异={diff:+.1f}%")

    # 详细度对比
    print()
    print("细节密度对比:")
    ai_density = ai_analysis['faces'] / ai_analysis['area'] if ai_analysis['area'] > 0 else 0
    ref_density = ref_analysis['faces'] / ref_analysis['area'] if ref_analysis['area'] > 0 else 0
    print(f"  AI 模型: {ai_density:.1f} faces/area")
    print(f"  参考模型: {ref_density:.1f} faces/area")

    if ref_density > 0:
        density_ratio = (ai_density / ref_density) * 100
        print(f"  AI 细节密度是参考的: {density_ratio:.1f}%")

    # 质量评估
    print()
    print("=" * 70)
    print("质量评估")
    print("=" * 70)
    print()

    scores = {
        '面数': min(100, (ai_analysis['faces'] / max(1, ref_analysis['faces'])) * 100),
        '水密性': 100 if ai_analysis['watertight'] else 50,
        '细节密度': min(100, density_ratio) if ref_density > 0 else 50,
    }

    for metric, score in scores.items():
        bar_length = int(score / 5)
        bar = '█' * bar_length + '░' * (20 - bar_length)
        print(f"{metric:10} [{bar}] {score:.1f}%")

    overall_score = sum(scores.values()) / len(scores)
    print()
    print(f"综合评分: {overall_score:.1f}/100")

    # 建议
    print()
    print("=" * 70)
    print("优化建议")
    print("=" * 70)
    print()

    if ai_analysis['faces'] < ref_analysis['faces'] * 0.5:
        print("⚠️  AI 模型面数较少，建议：")
        print("   - 在 Blender 中应用细分修改器 (Subdivision Surface)")
        print("   - 或提高 AI 生成分辨率")

    if not ai_analysis['watertight']:
        print("⚠️  AI 模型不水密，建议：")
        print("   - 运行 postprocess.py 修复")
        print("   - 或在 Blender 中使用 3D Print Toolbox 修复")

    if density_ratio < 50:
        print("⚠️  AI 模型细节密度不足，建议：")
        print("   - 从参考模型提取细节（面板线、武器）")
        print("   - 使用 Boolean 修改器添加细节")

    print()
    print("=" * 70)
    print("下一步操作")
    print("=" * 70)
    print()
    print("1. 在 Blender 中打开两个模型对比:")
    print("   blender")
    print(f"   File → Import → STL → {ai_model_path}")
    print(f"   File → Import → STL → {reference_model_path}")
    print()
    print("2. 运行混合脚本（提取参考模型细节）:")
    print("   python blend_with_reference.py")
    print()
    print("3. 直接打印 AI 模型:")
    print(f"   使用切片软件打开: {ai_model_path}")
    print()


def main():
    if len(sys.argv) < 3:
        print("用法: python compare_models.py <AI模型路径> <参考模型路径>")
        print()
        print("示例:")
        print("  python compare_models.py outputs/latest/model.stl gundam_models/red_astray/official/red_frame.stl")
        print()

        # 自动查找最新生成和参考模型
        print("自动查找模型...")

        outputs_dir = Path("D:/photo2print/outputs")
        if outputs_dir.exists():
            latest = max(outputs_dir.glob("*/model.stl"), key=lambda p: p.stat().st_mtime, default=None)
            if latest:
                print(f"✓ 找到最新 AI 模型: {latest}")

                reference_dir = Path("D:/photo2print/gundam_models")
                if reference_dir.exists():
                    ref_models = list(reference_dir.glob("**/*.stl"))
                    if ref_models:
                        print(f"✓ 找到 {len(ref_models)} 个参考模型")
                        print()
                        print("选择参考模型:")
                        for i, ref in enumerate(ref_models[:5], 1):
                            print(f"  {i}. {ref.relative_to(reference_dir)}")

                        print()
                        print("运行:")
                        print(f"  python compare_models.py {latest} <参考模型路径>")
                        return

        print("⚠️  未找到模型，请先：")
        print("  1. 生成 AI 模型")
        print("  2. 下载参考模型 (运行 download_red_astray.ps1)")
        return

    ai_path = sys.argv[1]
    ref_path = sys.argv[2]

    if not Path(ai_path).exists():
        print(f"✗ AI 模型不存在: {ai_path}")
        return

    if not Path(ref_path).exists():
        print(f"✗ 参考模型不存在: {ref_path}")
        return

    compare_models(ai_path, ref_path)


if __name__ == "__main__":
    main()
