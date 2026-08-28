"""网格后处理：AI 重建的网格 → 可 3D 打印的水密模型。

流程：保留最大连通体 → 修复法线/补洞 → 水密检查（体素重网格兜底）
     → 抽稀 → 坐标系转换(Y-up→Z-up) → 缩放到目标尺寸(mm) → 可选切平底座
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import trimesh


@dataclass
class PrintResult:
    stl_path: str
    threemf_path: str
    glb_path: str
    faces: int
    watertight: bool
    size_mm: list[float] = field(default_factory=list)


def _to_trimesh(obj) -> trimesh.Trimesh:
    """GLB 可能是 Scene，合并为单个 Trimesh。"""
    if isinstance(obj, trimesh.Scene):
        if len(obj.geometry) == 0:
            raise ValueError("模型文件中没有几何体")
        return obj.to_mesh()
    return obj


def keep_largest_component(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    """保留最大连通体。按面数排序而不是面积，避免保留平面片丢掉主体。"""
    parts = mesh.split(only_watertight=False)
    if len(parts) <= 1:
        return mesh
    # 按面数排序（面数多的通常是主体）
    return max(parts, key=lambda p: len(p.faces))


def voxel_remesh(mesh: trimesh.Trimesh, divisions: int = 256) -> trimesh.Trimesh:
    """体素化重网格——保证水密的兜底手段，会损失少量细节。"""
    pitch = float(mesh.extents.max()) / divisions
    vox = mesh.voxelized(pitch).fill()
    return vox.marching_cubes


def simplify(mesh: trimesh.Trimesh, max_faces: int) -> trimesh.Trimesh:
    """二次曲面抽稀。fast-simplification 不可用时静默跳过。"""
    if len(mesh.faces) <= max_faces:
        return mesh
    try:
        import fast_simplification

        reduction = 1.0 - max_faces / len(mesh.faces)
        verts, faces = fast_simplification.simplify(
            mesh.vertices.astype(np.float32),
            mesh.faces.astype(np.int64),
            target_reduction=reduction,
        )
        return trimesh.Trimesh(verts, faces, process=True)
    except Exception:
        return mesh


def flatten_base(mesh: trimesh.Trimesh, percent: float = 3.0) -> trimesh.Trimesh:
    """沿 Z 轴在底部 percent% 高度处切平并封口，便于模型站立打印。"""
    try:
        z_min = mesh.bounds[0][2]
        cut_z = z_min + mesh.extents[2] * percent / 100.0
        cut = mesh.slice_plane([0, 0, cut_z], [0, 0, 1], cap=True)
    except Exception as e:  # cap=True 需要 shapely；缺依赖或切面异常时回退原网格
        print(f"[postprocess] 切平跳过（{type(e).__name__}: {e}）")
        return mesh
    return cut if cut is not None and len(cut.faces) > 0 else mesh


def process_for_print(
    in_path: str | Path,
    out_dir: str | Path,
    target_size_mm: float = 80.0,
    flatten: bool = False,
    flatten_percent: float = 3.0,
    max_faces: int = 500_000,
    up_axis: str = "Y",
    on_progress=None,
) -> PrintResult:
    """把重建出的 GLB 处理成打印就绪的 STL/3MF。on_progress(msg) 汇报进度。"""

    def report(msg: str):
        if on_progress:
            on_progress(msg)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    report("加载网格…")
    mesh = _to_trimesh(trimesh.load(str(in_path), force="mesh", process=True))

    report("清理网格（保留最大连通体）…")
    mesh = keep_largest_component(mesh)
    trimesh.repair.fix_normals(mesh)
    trimesh.repair.fill_holes(mesh)

    report("水密性检查…")
    if not mesh.is_watertight:
        report("非水密，执行体素重网格…")
        mesh = voxel_remesh(mesh)

    report(f"抽稀（当前 {len(mesh.faces)} 面）…")
    mesh = simplify(mesh, max_faces)

    # Hunyuan3D 输出为 Y-up（GLB 惯例），打印切片需要 Z-up
    # 但有时模型的"竖直轴"不一定是 Y，需要智能检测
    if up_axis.upper() == "Y":
        extents = mesh.extents
        # 找到最长的轴（通常是竖直方向）
        max_axis = int(np.argmax(extents))

        # 如果 Y 轴不是最长的，说明模型已经是横向的，不需要旋转
        # 或者需要不同的旋转方式
        if max_axis == 1:  # Y 轴最长，是竖直的，旋转到 Z
            report("模型为 Y-up（Y 轴最长），旋转到 Z-up")
            mesh.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
        elif max_axis == 0:  # X 轴最长
            report("模型为 X-up（X 轴最长），旋转到 Z-up")
            # 先绕 Y 轴旋转 90 度，再绕 X 轴旋转
            mesh.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
        elif max_axis == 2:  # Z 轴最长，已经是 Z-up
            report("模型已是 Z-up（Z 轴最长），无需旋转")
        else:
            report("模型轴向无法识别，使用默认 Y-up 旋转")
            mesh.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))

    report(f"缩放到最长边 {target_size_mm:.0f} mm…")
    scale = target_size_mm / float(mesh.extents.max())
    mesh.apply_scale(scale)

    if flatten:
        report("切平底座…")
        mesh = flatten_base(mesh, flatten_percent)

    # 落地：把模型最低点移到 Z=0，方便切片软件自动摆放
    mesh.apply_translation([0, 0, -mesh.bounds[0][2]])

    report("导出 STL / 3MF / GLB…")
    stl_path = out_dir / "model.stl"
    threemf_path = out_dir / "model.3mf"
    glb_path = out_dir / "model.glb"
    mesh.export(str(stl_path))
    try:
        mesh.export(str(threemf_path))
    except Exception:
        threemf_path = None
    mesh.export(str(glb_path))

    return PrintResult(
        stl_path=str(stl_path),
        threemf_path=str(threemf_path) if threemf_path else "",
        glb_path=str(glb_path),
        faces=int(len(mesh.faces)),
        watertight=bool(mesh.is_watertight),
        size_mm=[round(float(x), 1) for x in mesh.extents],
    )
