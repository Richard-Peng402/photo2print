# Blender 自动优化模型指南

## 📥 第一步：安装 Blender

1. 访问 https://www.blender.org/download/
2. 下载 Windows 版本（约 300MB）
3. 安装到默认路径

## 🚀 第二步：使用自动优化脚本

### 方式 A：自动脚本（推荐，30 秒完成）

1. **打开 Blender**
   - 双击桌面图标启动
   - 等待加载完成（首次启动约 10 秒）

2. **删除默认对象**
   - 选中中间的立方体（左键点击）
   - 按 `X` 键 → 选择 "Delete" 确认

3. **导入模型**
   - 顶部菜单：File → Import → glTF 2.0 (.glb/.gltf)
   - 找到并选择：`D:\red_astray_correct.glb`
   - 点击 "Import glTF 2.0"
   - 等待加载（2-3 秒），模型出现在视图中

4. **运行优化脚本**
   - 顶部标签切换到：**Scripting**（从 Layout 切到 Scripting）
   - 点击上方菜单：Open（文件夹图标）
   - 选择：`D:\photo2print\blender_optimize_model.py`
   - 点击右上角的 ▶ **Run Script** 按钮
   - 等待 2-3 秒，底部控制台显示 "优化完成！"

5. **查看效果**
   - 切回 **Layout** 标签
   - 鼠标中键拖拽旋转视图
   - 滚轮缩放查看细节
   - 对比：表面更光滑，边缘更清晰

6. **导出优化后的模型**
   - File → Export → **STL (.stl)**
   - 重要：勾选右侧的 ✓ **Apply Modifiers**（应用修改器）
   - 文件名：`red_astray_optimized.stl`
   - 保存位置：桌面或 D 盘
   - 点击 "Export STL"
   - 等待导出（10-30 秒，取决于面数）

---

## 🎨 方式 B：手动调整（高级用户）

### 基础操作

**视图控制**：
- 旋转：鼠标中键拖拽
- 平移：Shift + 中键拖拽
- 缩放：滚轮
- 聚焦：小键盘 `.` 或选中对象按 `F` 键

**选择**：
- 左键点击选中对象
- A 键全选/取消全选

### 手动添加修改器

1. **选中模型**（左键点击）

2. **打开修改器面板**
   - 右侧属性面板 → 🔧 扳手图标（Modifiers）

3. **添加 Subdivision Surface**
   - 点击 "Add Modifier" → "Subdivision Surface"
   - 调整参数：
     - Levels Viewport: 1-3（数字越大越细腻，但越卡）
     - Render Levels: 2-4（导出时的细分级别）

4. **添加 Smooth Shading**
   - 右键点击模型 → "Shade Smooth"

5. **添加 Edge Split**（可选，保留硬边）
   - Add Modifier → "Edge Split"
   - Split Angle: 30°

### 雕刻模式（添加细节）

1. 顶部切换到 **Sculpting** 标签
2. 左侧工具栏选择画刷：
   - **Draw**：凸起/雕刻
   - **Smooth**：平滑表面
   - **Grab**：拉伸变形
   - **Crease**：添加褶皱/缝隙
3. 调整画刷大小：`F` 键拖拽
4. 调整强度：Shift + `F` 拖拽
5. 左键拖拽雕刻

---

## 📊 参数建议

| 用途 | Subdivision Level | 预估面数 | 导出时间 |
|------|------------------|---------|---------|
| 快速预览 | 1 | 160k | 3 秒 |
| 标准打印 | 2 | 640k | 15 秒 |
| 高精度打印 | 3 | 2.5M | 60 秒 |

**推荐配置**：
- Viewport: 2（流畅预览）
- Render: 3（高质量导出）

---

## ⚠️ 常见问题

### Q: 视图很卡怎么办？
A: 降低 Levels Viewport 到 1，导出时仍然用 Render Levels 3

### Q: 导出的 STL 文件很大（>100MB）
A: 正常，高精度模型就是这么大。切片软件可以处理

### Q: 切片软件提示模型太复杂
A: 降低 Subdivision Levels 到 2 或 1

### Q: 怎么修复破洞？
A: 
1. Tab 键进入 Edit Mode
2. 顶部菜单：Mesh → Clean Up → Fill Holes
3. Tab 键返回 Object Mode

---

## 🎯 快捷键速查

| 功能 | 快捷键 |
|------|-------|
| 删除 | X |
| 全选 | A |
| 取消选择 | Alt + A |
| 切换编辑模式 | Tab |
| 聚焦选中对象 | 小键盘 . 或 F |
| 撤销 | Ctrl + Z |
| 保存 | Ctrl + S |
| 旋转视图 | 中键拖拽 |
| 平移视图 | Shift + 中键 |

---

## 📁 文件位置

- 原始 AI 生成模型：`D:\red_astray_correct.glb`
- 优化脚本：`D:\photo2print\blender_optimize_model.py`
- 导出后的打印文件：`D:\red_astray_optimized.stl`（你自己选择）
