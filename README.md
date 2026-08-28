# Photo2Print

**多角度照片 → 本地 3D 建模 → 3D 打印**

基于 Hunyuan3D-2.1 的 AI 生成式重建管线，将用户提供的照片快速转换为可 3D 打印的水密 STL/3MF 模型。

---

## ✨ 特性

- ✅ **单张图片快速建模**：200 秒生成（RTX 5060 8GB）
- ✅ **多视角精确重建**：支持 4-6 张不同角度照片（可选）
- ✅ **打印就绪输出**：自动补洞、水密检查、切平底座
- ✅ **多格式导出**：STL（通用）/ 3MF（保留颜色）/ GLB（网页预览）
- ✅ **Web 界面**：拖拽上传、实时进度、3D 预览
- ✅ **本地部署**：无需联网，模型权重本地运行

---

## 📋 系统要求

- **操作系统**：Windows 10/11（已测试）或 Linux
- **显卡**：NVIDIA RTX 4060 及以上（8GB+ 显存推荐）
- **CUDA**：12.8+（RTX 50 系 Blackwell 必须 cu128）
- **Python**：3.10-3.12
- **磁盘空间**：模型权重约 12GB + 虚拟环境约 8GB

---

## 🚀 快速开始

### 1. 安装依赖

**重要**：RTX 50 系（Blackwell）必须先单独安装 PyTorch cu128：

```powershell
# 激活虚拟环境
D:\photo2print\.venv\Scripts\Activate.ps1

# 安装 PyTorch cu128
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128

# 安装其余依赖
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
```

### 2. 模型权重

权重已下载到 `models/hy3dgen/tencent/`：
- `Hunyuan3D-2.1/`：主模型（7GB）
- `Hunyuan3D-2mv/`：多视角模型（4.7GB）

### 3. 启动服务

```powershell
# 双击 start.bat（推荐）
# 自动激活环境 + 启动服务 + 打开浏览器
```

初次启动加载模型约需 **30 秒**，看到 `Application startup complete` 后打开：

👉 **http://127.0.0.1:8000**

---

## 📖 使用指南

### Web 界面

1. **上传照片**：
   - 拖拽或点击上传区域
   - 单张图片：任意角度即可
   - 多张图片：建议 4-6 张，覆盖正面/侧面/顶部

2. **配置参数**：
   - **目标尺寸**：最长边长度（mm），默认 80mm
   - **切平底座**：勾选后在底部 3% 处切平并封口，便于站立打印

3. **提交生成**：
   - 单张图片：约 **3-4 分钟**
   - 多张图片：约 **5-8 分钟**
   - 进度条实时更新

4. **下载模型**：
   - 完成后自动显示 3D 预览
   - 点击下载按钮获取 STL / 3MF / GLB

### API 接口

#### 提交生成任务

```bash
curl -X POST http://127.0.0.1:8000/api/generate \
  -F "files=@photo1.jpg" \
  -F "files=@photo2.jpg" \
  -F "views=front,right" \
  -F "size_mm=100" \
  -F "flatten=true"

# 响应: {"job_id": "abc123def456"}
```

参数说明：
- `files`：图片文件（可多个）
- `views`：可选，标注视角（`front/back/left/right/top/bottom`），用逗号分隔
- `size_mm`：目标尺寸（最长边），默认 80
- `flatten`：是否切平底座，默认 `false`

#### 查询任务状态

```bash
curl http://127.0.0.1:8000/api/status/abc123def456

# 响应示例:
{
  "state": "done",              # pending/running/done/error
  "progress": 1.0,              # 0.0-1.0
  "message": "完成",
  "result": {
    "faces": 39058,
    "watertight": true,
    "size_mm": [50.9, 44.7, 77.6],
    "has_3mf": true
  }
}
```

#### 下载模型

```bash
# STL（通用，切片软件首选）
curl -o model.stl http://127.0.0.1:8000/api/download/abc123def456/stl

# 3MF（保留颜色和单位信息）
curl -o model.3mf http://127.0.0.1:8000/api/download/abc123def456/3mf

# GLB（用于网页 3D 预览）
curl -o model.glb http://127.0.0.1:8000/api/download/abc123def456/glb
```

---

## 🖨️ 切片打印

生成的 STL/3MF 文件可直接导入切片软件：

- **Cura** / **PrusaSlicer** / **Bambu Studio**：拖入 STL 或 3MF
- **推荐设置**：
  - 层高：0.2mm（平衡速度和细节）
  - 填充：15-20%（足够强度）
  - 支撑：自动生成（如有悬空部分）
  - 底板附着：Brim（增加附着力）

---

## 📁 项目结构

```
D:\photo2print\
├── app/
│   ├── main.py              # FastAPI 服务入口
│   ├── pipeline.py          # ShapeEngine 封装
│   ├── postprocess.py       # 网格后处理（水密/抽稀/切平）
│   └── static/
│       └── index.html       # Web 前端单页应用
├── models/
│   └── hy3dgen/             # 模型权重缓存
├── outputs/                 # 生成结果输出目录
├── Hunyuan3D-2.1/           # 上游仓库（hy3dshape 包）
├── .venv/                   # Python 虚拟环境
├── requirements.txt         # 依赖清单
├── start.bat                # 一键启动脚本
└── README.md                # 本文档
```

---

## ❓ 常见问题

### Q: 提示显存不足（OOM）？

**A**: 管线已做 CPU offload 优化，8GB 显存理论可跑通。如仍然 OOM：
1. 关闭其他占显存的程序（浏览器、游戏等）
2. 降低输入图片分辨率（建议 1024×1024 以下）
3. 修改 `app/pipeline.py` 中的 `octree_resolution`（默认 512 → 384）

### Q: 生成的模型有破洞或不水密？

**A**: 后处理模块会自动补洞和水密检查。如仍有问题：
1. 检查输入照片质量（避免过度模糊、反光、透明物体）
2. 尝试多张不同角度照片（4-6 张）
3. 在切片软件中开启"修复非流形边缘"

### Q: 切平底座后模型不稳？

**A**: 调整 `flatten_percent` 参数（默认 3%）：
- `postprocess.py:120` → `flatten_base(mesh, 5.0)`  # 切更多
- 或在 Web 界面取消勾选，手动在切片软件中添加 Raft/Brim

### Q: 生成速度慢？

**A**: 正常耗时（RTX 5060 8GB）：
- 单图：200 秒采样 + 20 秒后处理 ≈ **3.5 分钟**
- 多图：300-400 秒采样 + 30 秒后处理 ≈ **5-8 分钟**

更快的选择：
- 升级到 RTX 4090 / 5090（16-24GB 显存）
- 使用更小的模型（Hunyuan3D-1.0，精度略低）

---

## 🔧 技术细节

### AI 模型

- **Hunyuan3D-2.1**：腾讯混元 3D 生成模型
- **架构**：Diffusion Transformer (DiT) + Flow Matching
- **输入**：单张或多张 RGB 图片
- **输出**：带纹理的三角网格（GLB 格式）

### 后处理流程

1. **清理**：保留最大连通体，去除噪点
2. **修复**：法线修正、补洞
3. **水密化**：非水密网格 → 体素重网格
4. **抽稀**：控制在 50 万面以内（保持细节同时减小文件）
5. **坐标转换**：Y-up（GLB 惯例）→ Z-up（打印切片惯例）
6. **缩放**：归一化到用户指定尺寸
7. **切平**：可选在底部 3% 处切平并封口

---

## 📜 许可

- **本项目代码**：MIT License
- **Hunyuan3D 模型**：遵循腾讯混元开源协议
- **依赖库**：各自遵循其开源协议

---

## 🙏 致谢

- [Hunyuan3D-2](https://github.com/Tencent/Hunyuan3D-2)：腾讯混元 3D 生成模型
- [trimesh](https://github.com/mikedh/trimesh)：Python 网格处理库
- [FastAPI](https://fastapi.tiangolo.com/)：现代 Web 框架
- [model-viewer](https://modelviewer.dev/)：Web 3D 模型查看器
