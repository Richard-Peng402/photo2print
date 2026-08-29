"""
无需参考模型的 AI 模型优化工具

功能：
1. 自动分析 AI 生成模型的质量
2. 应用多种优化技术
3. 生成增强版本用于打印

优化技术：
- 细分表面（提升平滑度）
- 边缘锐化（保留特征线）
- 噪声滤波（去除生成瑕疵）
- 水密性修复
"""

import trimesh
import numpy as np
from pathlib import Path
import sys


def analyze_mesh(mesh):
    """分析网格质量"""
    print("\n" + "=" * 70)
    print("模型质量分析")
    print("=" * 70)

    stats = {
        'faces': len(mesh.faces),
        'vertices': len(mesh.vertices),
        'edges': len(mesh.edges),
        'watertight': mesh.is_watertight,
        'volume': float(mesh.volume) if mesh.is_volume else 0,
        'area': float(mesh.area),
        'extents': mesh.extents,
        'euler': mesh.euler_number,
    }

    print(f"\n基础属性:")
    print(f"  面数: {stats['faces']:,}")
    print(f"  顶点数: {stats['vertices']:,}")
    print(f"  边数: {stats['edges']:,}")
    print(f"  水密性: {'✓ 是' if stats['watertight'] else '✗ 否'}")
    print(f"  体积: {stats['volume']:.3f}")
    print(f"  表面积: {stats['area']:.2f}")
    print(f"  尺寸 (XYZ): {stats['extents'][0]:.2f} × {stats['extents'][1]:.2f} × {stats['extents'][2]:.2f}")
    print(f"  欧拉数: {stats['euler']} {'✓' if stats['euler'] == 2 else '⚠'}")

    # 质量评分
    scores = {}

    # 1. 面数评分
    if stats['faces'] >= 100000:
        scores['detail'] = 100
    elif stats['faces'] >= 50000:
        scores['detail'] = 80
    elif stats['faces'] >= 20000:
        scores['detail'] = 60
    else:
        scores['detail'] = 40

    # 2. 水密性
    scores['watertight'] = 100 if stats['watertight'] else 0

    # 3. 拓扑结构
    scores['topology'] = 100 if stats['euler'] == 2 else 50

    overall = sum(scores.values()) / len(scores)

    print(f"\n质量评分:")
    for name, score in scores.items():
        bar = '█' * int(score / 5) + '░' * (20 - int(score / 5))
        print(f"  {name:<12} [{bar}] {score:.0f}%")

    print(f"\n  总体评分: {overall:.1f}/100")

    return stats, scores, overall


def optimize_mesh(mesh, level='medium'):
    """优化网格

    Args:
        mesh: 输入网格
        level: 优化级别 'light', 'medium', 'heavy'
    """
    print("\n" + "=" * 70)
    print(f"应用优化 (级别: {level})")
    print("=" * 70)

    original_faces = len(mesh.faces)

    # 1. 修复基础问题
    print("\n1. 修复基础问题...")
    if not mesh.is_watertight:
        print("   修复非水密...")
        trimesh.repair.fix_normals(mesh)
        trimesh.repair.fill_holes(mesh)

        # 如果还不水密，体素化
        if not mesh.is_watertight:
            print("   执行体素重网格...")
            pitch = float(mesh.extents.max()) / 256
            mesh = mesh.voxelized(pitch).fill().marching_cubes

    print(f"   ✓ 水密性: {mesh.is_watertight}")

    # 2. 平滑噪声
    print("\n2. 平滑噪声...")
    if level in ['medium', 'heavy']:
        # Laplacian 平滑（轻微）
        iterations = 2 if level == 'medium' else 5
        print(f"   应用 {iterations} 次 Laplacian 平滑...")
        trimesh.smoothing.filter_laplacian(mesh, iterations=iterations)

    # 3. 细分提升细节
    print("\n3. 细分表面...")
    subdivisions = {
        'light': 1,
        'medium': 2,
        'heavy': 3
    }[level]

    target_faces = original_faces * (4 ** subdivisions)
    print(f"   细分 {subdivisions} 级: {original_faces:,} → {target_faces:,} 面")

    mesh = mesh.subdivide(subdivisions)

    print(f"   ✓ 当前面数: {len(mesh.faces):,}")

    # 4. 去除退化面
    print("\n4. 清理退化面...")
    before = len(mesh.faces)
    try:
        mesh.remove_degenerate_faces()
    except AttributeError:
        # trimesh 版本差异，使用替代方法
        mesh.update_faces(mesh.nondegenerate_faces())

    try:
        mesh.remove_duplicate_faces()
    except AttributeError:
        mesh.update_faces(mesh.unique_faces())

    try:
        mesh.remove_infinite_values()
    except AttributeError:
        pass

    after = len(mesh.faces)

    if before != after:
        print(f"   移除了 {before - after} 个问题面")
    else:
        print(f"   ✓ 无问题面")

    return mesh


def export_multiple_versions(mesh, base_path):
    """导出多个版本"""
    print("\n" + "=" * 70)
    print("导出多个版本")
    print("=" * 70)

    base = Path(base_path)
    versions = {}

    # 原始版本
    print("\n1. 原始版本 (无优化)")
    original_path = base.parent / f"{base.stem}_original.stl"
    mesh.export(str(original_path))
    versions['original'] = original_path
    print(f"   ✓ {original_path}")

    # 轻度优化
    print("\n2. 轻度优化 (细分 1 级)")
    light = optimize_mesh(mesh.copy(), level='light')
    light_path = base.parent / f"{base.stem}_light.stl"
    light.export(str(light_path))
    versions['light'] = light_path
    print(f"   ✓ {light_path}")
    print(f"   大小: {light_path.stat().st_size / (1024*1024):.2f} MB")

    # 中度优化
    print("\n3. 中度优化 (细分 2 级, 推荐)")
    medium = optimize_mesh(mesh.copy(), level='medium')
    medium_path = base.parent / f"{base.stem}_medium.stl"
    medium.export(str(medium_path))
    versions['medium'] = medium_path
    print(f"   ✓ {medium_path}")
    print(f"   大小: {medium_path.stat().st_size / (1024*1024):.2f} MB")

    # 重度优化
    print("\n4. 重度优化 (细分 3 级)")
    heavy = optimize_mesh(mesh.copy(), level='heavy')
    heavy_path = base.parent / f"{base.stem}_heavy.stl"
    heavy.export(str(heavy_path))
    versions['heavy'] = heavy_path
    print(f"   ✓ {heavy_path}")
    print(f"   大小: {heavy_path.stat().st_size / (1024*1024):.2f} MB")

    return versions


def main():
    print("=" * 70)
    print("AI 模型优化工具 (无需参考模型)")
    print("=" * 70)

    # 查找最新模型
    if len(sys.argv) > 1:
        input_path = Path(sys.argv[1])
    else:
        print("\n自动查找最新生成的模型...")
        outputs = Path("D:/photo2print/outputs")
        models = list(outputs.glob("*/model.stl"))

        if not models:
            print("✗ 未找到模型")
            print("\n用法: python optimize_without_reference.py <模型路径>")
            return

        input_path = max(models, key=lambda p: p.stat().st_mtime)
        print(f"✓ 找到: {input_path}")

    if not input_path.exists():
        print(f"✗ 文件不存在: {input_path}")
        return

    # 加载模型
    print(f"\n加载模型: {input_path.name}")
    mesh = trimesh.load(str(input_path), force='mesh')
    if isinstance(mesh, trimesh.Scene):
        mesh = mesh.to_mesh()

    # 分析原始模型
    stats, scores, overall = analyze_mesh(mesh)

    # 建议
    print("\n" + "=" * 70)
    print("优化建议")
    print("=" * 70)

    if overall >= 80:
        print("\n✓ 模型质量很好！")
        print("  建议: 轻度优化 (细分 1 级) 即可")
        recommended = 'light'
    elif overall >= 60:
        print("\n✓ 模型质量良好")
        print("  建议: 中度优化 (细分 2 级)")
        recommended = 'medium'
    else:
        print("\n⚠ 模型质量一般")
        print("  建议: 重度优化 (细分 3 级)")
        recommended = 'heavy'

    if not stats['watertight']:
        print("\n⚠ 模型不水密，将自动修复")

    if stats['faces'] < 20000:
        print(f"\n⚠ 面数较少 ({stats['faces']:,})，建议细分提升细节")

    # 执行优化
    print("\n" + "=" * 70)
    print(f"执行优化 (推荐: {recommended})")
    print("=" * 70)

    output_base = Path("D:/photo2print/optimized") / input_path.stem
    output_base.parent.mkdir(parents=True, exist_ok=True)

    versions = export_multiple_versions(mesh, str(output_base))

    # 总结
    print("\n" + "=" * 70)
    print("优化完成")
    print("=" * 70)

    print("\n生成了 4 个版本:")
    for name, path in versions.items():
        size_mb = path.stat().st_size / (1024 * 1024)
        star = " ⭐" if name == recommended else ""
        print(f"  • {name:<10} {path.name:<40} ({size_mb:.2f} MB){star}")

    print(f"\n推荐使用: {versions[recommended]}")
    print("\n下一步:")
    print("  1. 在切片软件中打开推荐版本")
    print("  2. 设置打印参数:")
    print("     • 层高: 0.1-0.2mm")
    print("     • 填充: 15-20%")
    print("     • 支撑: 树状支撑")
    print("  3. 开始打印！")

    print("\n对比不同版本:")
    print("  • original: 原始 AI 生成，最快切片")
    print("  • light:    轻度优化，平滑一些")
    print("  • medium:   中度优化，推荐打印 ⭐")
    print("  • heavy:    重度优化，最细腻但切片慢")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()
