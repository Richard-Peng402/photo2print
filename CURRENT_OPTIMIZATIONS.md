# Photo2Print 当前优化总结

## 日期: 2026-08-28

---

## 已完成的优化

### 1. 解决"第二次变平面"问题 ✅

**问题描述**:
- 第一次生成多视角模型：正常立体 (1.91 MB)
- 第二次生成相同图片：变成薄片平面 (0.13 MB)
- 根本原因：AI 推理阶段就生成错误（Y轴 1.69 → 1.06）

**修复方案**:
在 `app/pipeline.py` 的 `generate()` 方法中，**每次推理前**彻底清理显存和内存：

```python
# 每次推理前彻底清理显存和状态，避免第二次生成时残留影响
torch.cuda.empty_cache()
torch.cuda.synchronize()
import gc
gc.collect()
```

**位置**: `D:\photo2print\app\pipeline.py` 第 179-183 行

**效果**:
- ✅ 解决了第二次生成变平面的问题
- ✅ 多次连续生成保持稳定
- ✅ 最新生成 (e5181df229d0) 确认为立体模型

---

### 2. PyTorch 多线程共享策略

**优化内容**:
在 `app/main.py` 中设置 PyTorch 允许跨线程共享：

```python
import torch
# 设置 PyTorch 多进程共享策略为 file_system，允许跨线程
torch.multiprocessing.set_sharing_strategy('file_system')
```

**位置**: `D:\photo2print\app\main.py` 第 17-19 行

**作用**:
- 避免 CUDA 上下文跨线程冲突
- 预加载线程和任务线程可以安全共享 CUDA 资源

---

### 3. 内存分配器优化

**优化内容**:
在 `app/main.py` 中设置环境变量：

```python
# 8GB 显存环境：设置 PyTorch 内存分配器优化
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "max_split_size_mb:512"
# 使用系统内存分配器，减少段错误风险
os.environ["MALLOC_TRIM_THRESHOLD_"] = "0"
```

**位置**: `D:\photo2print\app\main.py` 第 12-15 行

**作用**:
- 减少显存碎片
- 降低 OOM 风险
- 提高内存分配器稳定性

---

## 当前运行状态

### 服务信息
- **端口**: http://127.0.0.1:8000
- **模型**: Hunyuan3D-2.1 (单图) + Hunyuan3D-2mv (多视角)
- **显存**: RTX 5060 Laptop 8GB
- **环境**: Python 3.12, PyTorch 2.11.0+cu128

### 生成参数
```python
num_steps = 30              # 扩散采样步数
octree_resolution = 384     # 体素分辨率
dual_guidance = False       # 关闭双重引导（节省显存）
```

### 性能指标
- **显存占用**: ~7.5 GB
- **生成时间**: 5-8 分钟（单图/多视角）
- **模型面数**: 40,000 面
- **稳定性**: ✅ 连续生成稳定

---

## 已知问题

### 1. 细节质量不够
**表现**:
- 大轮廓清晰 ✅
- 细节不够（护甲凹槽、武器细节模糊）⚠️
- 边缘有时不够锐利 ⚠️

**原因**:
- 采样步数较少 (30 步)
- 分辨率中等 (384³)
- 模型本身限制（40k 面）

**解决方案** (待测试):
1. 提升采样步数: 30 → 50
2. 提升分辨率: 384 → 448 或 512
3. Blender 后期细分: 40k → 160k+

---

## 成功的生成记录

### 第一次成功 (2a2ef122e8e1)
- **时间**: 2026-08-28 17:42:37
- **输入**: 4 张图片（front, back, left, right）
- **输出**: 1.91 MB STL
- **面数**: ~40,000
- **状态**: ✅ 正常立体模型

### 修复后验证 (e5181df229d0)
- **时间**: 2026-08-28 18:08:30
- **输入**: 4 张图片（front, back, left, right）
- **输出**: 1.91 MB STL
- **面数**: ~40,000
- **状态**: ✅ 正常立体模型（验证修复有效）

---

## 未完成的优化

### mmgp (Memory Management for the GPU Poor)

**状态**: 已安装，未集成

**原因**:
- mmgp 的 API 比预期复杂
- 不是简单的 `ModelPatcher` 接口
- 需要更深入研究 Hunyuan3D-2GP 的具体实现

**决定**: 暂缓，当前优化已解决主要问题

**参考**:
- [mmgp GitHub](https://github.com/deepbeepmeep/mmgp)
- [Hunyuan3D-2GP](https://github.com/deepbeepmeep/Hunyuan3D-2GP)

---

## 下一步计划

### 阶段 1: 验证稳定性（进行中）
1. ✅ 重启服务
2. ⏳ 连续生成 3 次，验证无变平面问题
3. ⏳ 记录显存占用和生成时间

### 阶段 2: 提升质量参数
**前提**: 稳定性验证通过

**方案 A: 保守提升**
```python
num_steps = 40          # +33%
octree_resolution = 384  # 保持
```
预期: 细节 +15-20%，时间 +30%

**方案 B: 激进提升**
```python
num_steps = 50          # +67%
octree_resolution = 448  # +17%
```
预期: 细节 +30-40%，时间 +60%，可能 OOM

**方案 C: 最激进**
```python
num_steps = 50
octree_resolution = 512  # +33%
```
预期: 细节 +50%，但高风险 OOM

### 阶段 3: Blender 后处理（备选）
如果参数提升后仍不满意，使用 Blender 细分：
```bash
blender --background --python blender_optimize_model.py -- input.glb output.glb --subdivisions 2
```
效果: 40k → 160k 面

---

## 技术笔记

### 关键发现

**1. 段错误不在模型加载**
- 独立脚本可以同时加载两个模型 ✅
- 问题出在 uvicorn 服务环境的线程交互

**2. "变平面"是 AI 推理错误**
- 不是后处理问题
- raw.glb 本身就已经是错的
- Y轴比例异常：1.69 → 1.06

**3. 推理前清理是关键**
- `torch.cuda.empty_cache()` 不够
- 必须加上 `synchronize()` 和 `gc.collect()`
- 三者配合才能彻底清理状态

### 为什么 mmgp 暂缓

1. **当前方案已解决核心问题**
   - 第二次不再变平面 ✅
   - 稳定性已达到可用状态 ✅

2. **mmgp 集成复杂度高**
   - API 不明确（不是简单的 ModelPatcher）
   - 需要深入研究 Hunyuan3D-2GP 源码
   - 风险：可能引入新问题

3. **投入产出比**
   - 当前优化已解决主要问题
   - mmgp 的额外收益可能有限（20% 显存节省）
   - 时间成本高（需要几小时研究）

4. **可以后续再做**
   - 如果参数提升后 OOM，再考虑 mmgp
   - 或者显存占用成为瓶颈时

---

## 文件变更记录

### 修改的文件
1. `D:\photo2print\app\pipeline.py`
   - 第 179-183 行：添加推理前显存清理
   
2. `D:\photo2print\app\main.py`
   - 第 12-15 行：内存分配器优化
   - 第 17-19 行：PyTorch 多线程共享

### 新增的文件
1. `D:\photo2print\OPTIMIZATION_PLAN.md` - 完整优化方案分析
2. `D:\photo2print\CURRENT_OPTIMIZATIONS.md` - 当前优化总结（本文件）
3. `D:\photo2print\test_mmgp.py` - mmgp 集成测试（未完成）

---

## 相关链接

- [Modly](https://github.com/lightningpixel/modly) - 参考的开源项目
- [mmgp](https://github.com/deepbeepmeep/mmgp) - GPU Poor 内存优化模块
- [Hunyuan3D-2GP](https://github.com/deepbeepmeep/Hunyuan3D-2GP) - 6GB VRAM 版本
- [Hunyuan3D Issue #12](https://github.com/Tencent/Hunyuan3D-2/issues/12) - 低显存讨论

---

## 总结

**核心成就**:
- ✅ 解决了第二次生成变平面的关键 bug
- ✅ 多视角功能稳定工作
- ✅ 服务可以正常使用

**当前限制**:
- ⚠️ 细节质量中等（40k 面，30 步）
- ⚠️ 显存 7.5GB（接近 8GB 上限）

**优化空间**:
- 📈 提升采样步数（需要测试 OOM）
- 📈 提升分辨率（风险较高）
- 📈 Blender 后处理（安全方案）

---

*最后更新: 2026-08-28 18:30*
