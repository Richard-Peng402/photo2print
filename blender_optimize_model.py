"""
Blender 自动优化脚本 - 红色异端高达模型细化
使用方法：
1. 打开 Blender
2. File → Import → glTF 2.0 → 选择 D:\red_astray_correct.glb
3. 顶部菜单 → Scripting 标签页
4. Open → 选择这个脚本文件
5. 点击 Run Script（▶ 按钮）
"""

import bpy
import os

print("=" * 60)
print("开始自动优化红色异端高达模型")
print("=" * 60)

# 选中所有网格对象
bpy.ops.object.select_all(action='DESELECT')
mesh_objects = [obj for obj in bpy.data.objects if obj.type == 'MESH']

if not mesh_objects:
    print("错误：未找到网格对象，请先导入 GLB 文件")
else:
    for obj in mesh_objects:
        print(f"\n处理对象: {obj.name}")

        # 选中当前对象
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj

        # === 优化 1: Subdivision Surface（细分表面）===
        print("  添加细分修改器...")
        subsurf = obj.modifiers.new(name="Subdivision", type='SUBSURF')
        subsurf.levels = 2              # 视图中显示 2 级细分（4倍面数）
        subsurf.render_levels = 3       # 渲染时 3 级细分（16倍面数）
        subsurf.subdivision_type = 'CATMULL_CLARK'  # 平滑细分

        # === 优化 2: Smooth Shading（平滑着色）===
        print("  应用平滑着色...")
        bpy.ops.object.shade_smooth()

        # === 优化 3: Edge Split（边缘分割，保留硬边）===
        print("  添加边缘分割修改器...")
        edge_split = obj.modifiers.new(name="EdgeSplit", type='EDGE_SPLIT')
        edge_split.split_angle = 0.523599  # 30度（保留锐利边缘）

        # 统计信息
        original_faces = len(obj.data.polygons)
        estimated_faces = original_faces * 4  # Subdivision level 2
        print(f"  原始面数: {original_faces:,}")
        print(f"  细分后预估: {estimated_faces:,}")

        obj.select_set(False)

print("\n" + "=" * 60)
print("优化完成！")
print("=" * 60)
print("\n下一步:")
print("  1. 查看效果（旋转视图，缩放查看细节）")
print("  2. 如果满意，导出:")
print("     File → Export → STL (.stl)")
print("     勾选 'Apply Modifiers' 应用修改器")
print("     保存为: D:\\red_astray_optimized.stl")
print("  3. 如果面数太多导出慢，可以降低 Subdivision levels:")
print("     选中对象 → 右侧 Modifiers → 调整 Levels 为 1")
