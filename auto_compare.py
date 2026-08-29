"""
自动对比工具 - 自动找到最新的 AI 模型和参考模型并对比

使用方法:
    python auto_compare.py                    # 自动查找并对比
    python auto_compare.py --detail           # 显示详细分析
    python auto_compare.py --export enhanced  # 导出增强版本
"""

import sys
import trimesh
import numpy as np
from pathlib import Path
from datetime import datetime


def find_latest_ai_model():
    """查找最新生成的 AI 模型"""
    outputs_dir = Path("D:/photo2print/outputs")
    if not outputs_dir.exists():
        return None

    # 查找所有 model.stl
    models = list(outputs_dir.glob("*/model.stl"))
    if not models:
        return None

    # 按修改时间排序，返回最新的
    latest = max(models, key=lambda p: p.stat().st_mtime)
    return latest


def find_reference_models():
    """查找所有参考模型"""
    ref_dir = Path("D:/photo2print/gundam_models")
    if not ref_dir.exists():
        return []

    # 查找所有 .stl 文件
    models = list(ref_dir.glob("**/*.stl"))
    return models


def analyze_model(mesh_path):
    """分析模型属性"""
    mesh = trimesh.load(str(mesh_path), force='mesh')
    if isinstance(mesh, trimesh.Scene):
        mesh = mesh.to_mesh()

    return {
        'path': str(mesh_path),
        'name': mesh_path.name,
        'faces': len(mesh.faces),
        'vertices': len(mesh.vertices),
        'volume': float(mesh.volume) if mesh.is_volume else 0,
        'area': float(mesh.area),
        'extents': [float(x) for x in mesh.extents],
        'watertight': mesh.is_watertight,
        'bounds': mesh.bounds,
    }, mesh


def calculate_similarity_score(ai_mesh, ref_mesh):
    """计算相似度评分"""
    scores = {}

    # 1. 尺寸相似度 (40%)
    ai_ext = np.array(ai_mesh.extents)
    ref_ext = np.array(ref_mesh.extents)

    # 归一化后对比
    ai_norm = ai_ext / np.max(ai_ext)
    ref_norm = ref_ext / np.max(ref_ext)
    size_diff = np.mean(np.abs(ai_norm - ref_norm))
    size_score = max(0, 100 - size_diff * 200)
    scores['size'] = size_score

    # 2. 面数比例 (30%)
    face_ratio = min(ai_mesh.faces.shape[0], ref_mesh.faces.shape[0]) / max(ai_mesh.faces.shape[0], ref_mesh.faces.shape[0])
    face_score = face_ratio * 100
    scores['detail'] = face_score

    # 3. 水密性 (15%)
    watertight_score = 100 if ai_mesh.is_watertight else 50
    scores['watertight'] = watertight_score

    # 4. 体积比例 (15%)
    if ai_mesh.is_volume and ref_mesh.is_volume:
        vol_ratio = min(ai_mesh.volume, ref_mesh.volume) / max(ai_mesh.volume, ref_mesh.volume)
        volume_score = vol_ratio * 100
    else:
        volume_score = 50
    scores['volume'] = volume_score

    # 加权总分
    total = (
        scores['size'] * 0.4 +
        scores['detail'] * 0.3 +
        scores['watertight'] * 0.15 +
        scores['volume'] * 0.15
    )

    return total, scores


def print_comparison(ai_analysis, ref_analysis, ai_mesh, ref_mesh):
    """打印对比结果"""
    print()
    print("=" * 80)
    print("AI 生成模型 vs 专业参考模型对比")
    print("=" * 80)
    print()

    # 文件信息
    print(f"AI 模型:   {ai_analysis['name']}")
    print(f"参考模型:  {ref_analysis['name']}")
    print()

    # 基础属性
    print("-" * 80)
    print(f"{'属性':<20} {'AI 模型':<25} {'参考模型':<25} {'差异':<10}")
    print("-" * 80)

    # 面数
    face_diff = ((ai_analysis['faces'] - ref_analysis['faces']) / ref_analysis['faces'] * 100) if ref_analysis['faces'] > 0 else 0
    print(f"{'面数':<20} {ai_analysis['faces']:<25} {ref_analysis['faces']:<25} {face_diff:+.1f}%")

    # 顶点数
    vert_diff = ((ai_analysis['vertices'] - ref_analysis['vertices']) / ref_analysis['vertices'] * 100) if ref_analysis['vertices'] > 0 else 0
    print(f"{'顶点数':<20} {ai_analysis['vertices']:<25} {ref_analysis['vertices']:<25} {vert_diff:+.1f}%")

    # 表面积
    area_diff = ((ai_analysis['area'] - ref_analysis['area']) / ref_analysis['area'] * 100) if ref_analysis['area'] > 0 else 0
    print(f"{'表面积':<20} {ai_analysis['area']:<25.2f} {ref_analysis['area']:<25.2f} {area_diff:+.1f}%")

    # 体积
    vol_diff = ((ai_analysis['volume'] - ref_analysis['volume']) / ref_analysis['volume'] * 100) if ref_analysis['volume'] > 0 else 0
    print(f"{'体积':<20} {ai_analysis['volume']:<25.3f} {ref_analysis['volume']:<25.3f} {vol_diff:+.1f}%")

    # 水密性
    print(f"{'水密性':<20} {str(ai_analysis['watertight']):<25} {str(ref_analysis['watertight']):<25} {'✓' if ai_analysis['watertight'] == ref_analysis['watertight'] else '✗'}")

    # 尺寸对比
    print()
    print("尺寸对比 (XYZ):")
    axes = ['X', 'Y', 'Z']
    for i, axis in enumerate(axes):
        ai_size = ai_analysis['extents'][i]
        ref_size = ref_analysis['extents'][i]
        diff = ((ai_size - ref_size) / ref_size * 100) if ref_size > 0 else 0
        print(f"  {axis} 轴: AI={ai_size:.3f}, 参考={ref_size:.3f}, 差异={diff:+.1f}%")

    # 相似度评分
    total_score, detailed_scores = calculate_similarity_score(ai_mesh, ref_mesh)

    print()
    print("=" * 80)
    print("质量评估")
    print("=" * 80)
    print()

    for name, score in detailed_scores.items():
        bar_length = int(score / 5)
        bar = '█' * bar_length + '░' * (20 - bar_length)
        print(f"{name:<12} [{bar}] {score:.1f}%")

    print()
    print(f"{'综合相似度':<12} {total_score:.1f}/100")

    # 建议
    print()
    print("=" * 80)
    print("优化建议")
    print("=" * 80)
    print()

    if total_score >= 80:
        print("✓ AI 模型质量很好，接近专业模型水平")
        print("  可以直接打印，或稍作优化")
    elif total_score >= 60:
        print("✓ AI 模型质量良好")
        print("  建议：")
        print("  • 在 Blender 中应用细分修改器提升细节")
        if ai_analysis['faces'] < ref_analysis['faces'] * 0.5:
            print("  • 面数较少，细分 2 级可提升到", int(ai_analysis['faces'] * 4), "面")
    else:
        print("⚠ AI 模型与参考模型差异较大")
        print("  建议：")
        print("  • 重新生成 AI 模型，提高分辨率参数")
        print("  • 或在 Blender 中混合参考模型的细节")
        print("  • 或直接使用专业参考模型")

    if not ai_analysis['watertight']:
        print()
        print("⚠ AI 模型不水密，必须修复后才能打印")
        print("  运行: python -m app.postprocess", ai_analysis['path'])

    print()
    print("=" * 80)
    print("下一步操作")
    print("=" * 80)
    print()
    print("1. 在 Blender 中打开两个模型对比:")
    print(f"   blender")
    print(f"   导入: {ai_analysis['path']}")
    print(f"   导入: {ref_analysis['path']}")
    print()
    print("2. 应用细分优化 (如果需要):")
    print(f"   python blender_optimize_model.py {ai_analysis['path']} enhanced.stl --subdivisions 2")
    print()
    print("3. 直接打印:")
    print(f"   使用切片软件打开: {ai_analysis['path']}")
    print()


def main():
    print("自动对比工具")
    print("=" * 80)
    print()

    # 查找 AI 模型
    print("🔍 查找最新 AI 生成模型...")
    ai_model = find_latest_ai_model()

    if not ai_model:
        print("✗ 未找到 AI 生成的模型")
        print()
        print("请先生成模型:")
        print("  1. 访问 http://127.0.0.1:8000")
        print("  2. 上传图片并生成")
        print("  3. 再次运行此脚本")
        return

    print(f"✓ 找到: {ai_model}")
    print(f"  生成时间: {datetime.fromtimestamp(ai_model.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # 查找参考模型
    print("🔍 查找参考模型...")
    ref_models = find_reference_models()

    if not ref_models:
        print("✗ 未找到参考模型")
        print()
        print("请先下载参考模型:")
        print("  1. 运行: powershell -File download_red_astray_simple.ps1")
        print("  2. 或手动下载到: D:\\photo2print\\gundam_models\\")
        print()
        print("当前可以:")
        print("  • 直接打印 AI 模型")
        print("  • 在 Blender 中优化细节")
        return

    print(f"✓ 找到 {len(ref_models)} 个参考模型:")
    for i, ref in enumerate(ref_models[:5], 1):
        rel_path = ref.relative_to(Path("D:/photo2print/gundam_models"))
        print(f"  {i}. {rel_path}")

    if len(ref_models) > 5:
        print(f"  ... 还有 {len(ref_models) - 5} 个")
    print()

    # 选择最大的参考模型（通常是最完整的）
    ref_model = max(ref_models, key=lambda p: p.stat().st_size)
    print(f"📊 选择最大的作为参考: {ref_model.name}")
    print()

    # 加载和分析
    print("正在分析模型...")
    ai_analysis, ai_mesh = analyze_model(ai_model)
    ref_analysis, ref_mesh = analyze_model(ref_model)

    # 打印对比
    print_comparison(ai_analysis, ref_analysis, ai_mesh, ref_mesh)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()
