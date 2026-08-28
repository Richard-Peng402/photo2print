# Photo2Print 优化方案分析

基于对 Modly 和 Hunyuan3D-2GP 项目的研究，总结完整优化方案。

## 研究来源

- **[Modly](https://github.com/lightningpixel/modly)** - 开源桌面应用，支持多模型
- **[Hunyuan3D-2GP](https://github.com/deepbeepmeep/Hunyuan3D-2GP)** - GPU Poor 版本，6GB VRAM 可运行
- **[mmgp 模块](https://github.com/deepbeepmeep/mmgp)** - Memory Management for the GPU Poor
- **[Hunyuan3D Issue #12](https://github.com/Tencent/Hunyuan3D-2/issues/12)** - 社区讨论

---

## 核心优化技术

### 1. mmgp (Memory Management for the GPU Poor)

**作用**: accelerate 库的替代品，专门优化低显存环境

**核心特性**:
- **5 种配置文件** (Profile 0-4)
  - Profile 0: 高性能，需要更多 VRAM
  - Profile 4: 低显存，6GB VRAM 可用
- **智能 offloading**: 激进的 RAM offloading
- **Partial pinning**: 部分固定模式，动态管理
- **多次加载优化**: 解决 VAE 等模块重复加载的问题

**适用场景**:
- 6-12GB VRAM 的消费级显卡
- 需要频繁加载/卸载模型的场景
- 多模块 pipeline（conditioner + model + VAE）

### 2. 内存分配策略

**当前我们的问题**:
- 单图模型 (pipeline_std) 和多视角模型 (pipeline_mv) 同时存在
- 8GB VRAM 容不下两个模型
- 第二次推理时状态污染导致生成变平面

**Hunyuan3D-2GP 的方案**:
```python
# 1. 使用 mmgp 替代 accelerate
from mmgp import ModelPatcher

# 2. 设置 profile（根据显存自动或手动选择）
profile = 2  # 8GB VRAM 推荐 Profile 2

# 3. Patch 所有模型组件
conditioner = ModelPatcher(conditioner, profile=profile)
model = ModelPatcher(model, profile=profile)
vae = ModelPatcher(vae, profile=profile)

# 4. 自动管理内存
# mmgp 会在推理时动态 offload 不用的模块
```

### 3. 显存清理策略

**当前实现**:
```python
# 推理前清理
torch.cuda.empty_cache()
torch.cuda.synchronize()
gc.collect()
```

**mmgp 增强版**:
```python
# mmgp 自动处理:
# - 模块使用完立即 offload 到 RAM
# - 下次使用时自动加载回 VRAM
# - 无需手动清理
```

---

## 优化方案对比

| 方案 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| **当前方案** (CPU offload) | 已实现，稳定 | 显存利用不够优化 | 单图模式 |
| **mmgp 集成** | 专业优化，6GB 可用 | 需要代码改动 | 低显存环境 ⭐ |
| **提升参数** (50步/512³) | 细节提升明显 | 显存需求增加 | 高显存环境 |
| **Blender 细分** | 无需重新生成 | 只是几何细分 | 快速提升面数 |

---

## 推荐实施计划

### 阶段 1: 集成 mmgp（优先级：高）

**目标**: 将 mmgp 集成到 Photo2Print，优化显存管理

**步骤**:
1. 安装 mmgp: `pip install mmgp`
2. 修改 `app/pipeline.py`:
   - 导入 mmgp 的 ModelPatcher
   - 在加载模型后 patch 所有组件
   - 设置合适的 profile（建议 Profile 2）
3. 测试多视角模式稳定性
4. 测试连续生成（5 次以上）

**预期效果**:
- ✅ 多视角模式更稳定
- ✅ 显存占用降低 20-30%
- ✅ 可能支持更高分辨率

### 阶段 2: 参数优化（优先级：中）

**在 mmgp 稳定后**，尝试提升质量参数：

```python
# 当前参数
num_steps = 30
octree_resolution = 384
dual_guidance = False

# 优化后
num_steps = 50  # 细节 +30%，时间 +60%
octree_resolution = 448  # 折中方案（384→512 可能 OOM）
dual_guidance = False  # 保持，避免显存峰值
```

**预期效果**:
- ✅ 细节质量提升 30-40%
- ⚠️ 生成时间增加 60%（5-8 分钟 → 8-13 分钟）

### 阶段 3: Blender 后处理（优先级：低）

**场景**: 对生成的模型不满意时，快速提升细节

**实现**: 已有脚本 `blender_optimize_model.py`

```bash
# 命令行细分
blender --background --python blender_optimize_model.py -- input.glb output.glb --subdivisions 2
```

**预期效果**:
- ✅ 面数 40k → 160k（2 次细分）
- ✅ 不需要重新 AI 生成
- ⚠️ 只是几何平滑，不增加真实细节

---

## 具体代码改动

### 修改 1: `app/pipeline.py` 集成 mmgp

```python
# 在文件顶部添加
try:
    from mmgp import ModelPatcher
    MMGP_AVAILABLE = True
except ImportError:
    MMGP_AVAILABLE = False
    print("[WARNING] mmgp not installed, using standard offload")

# 修改 _load_pipeline 方法
@staticmethod
def _load_pipeline(repo, subfolder, use_mmgp=True):
    from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline
    import torch as _torch

    # 加载前清理显存
    if _torch.cuda.is_available():
        _torch.cuda.empty_cache()
        _torch.cuda.ipc_collect()

    pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
        repo,
        subfolder=subfolder,
        use_safetensors=False,
        device="cpu",
    )

    # 设置 components
    pipe.components = {
        "conditioner": pipe.conditioner,
        "model": pipe.model,
        "vae": pipe.vae,
    }

    # 使用 mmgp 或 accelerate
    if use_mmgp and MMGP_AVAILABLE:
        print("[ShapeEngine] 使用 mmgp 优化内存管理")
        # Profile 2: 8GB VRAM 最佳平衡
        profile = 2
        pipe.conditioner = ModelPatcher(pipe.conditioner, profile=profile)
        pipe.model = ModelPatcher(pipe.model, profile=profile)
        pipe.vae = ModelPatcher(pipe.vae, profile=profile)
    else:
        print("[ShapeEngine] 使用标准 CPU offload")
        pipe.enable_model_cpu_offload(device="cuda")

    pipe.device = _torch.device("cuda")
    return pipe
```

### 修改 2: 支持多视角时不卸载单图模型

```python
# 在 generate() 方法中
if len(images) > 1:
    if self.pipeline_mv is None:
        report("首次使用多视图，加载多视图管线…")
        # 清理显存
        torch.cuda.empty_cache()
        import gc
        gc.collect()
        
        # 加载多视角模型
        self.pipeline_mv = self._load_mv()
        
        # 使用 mmgp 时，两个模型可以共存
        # 只在非 mmgp 模式下卸载单图模型
        if not MMGP_AVAILABLE and self.pipeline_std is not None:
            report("卸载单图模型释放显存…")
            del self.pipeline_std
            self.pipeline_std = None
            torch.cuda.empty_cache()
            gc.collect()
```

---

## 预期提升

### 性能指标

| 指标 | 当前 | mmgp 优化后 | 参数提升后 |
|------|------|-------------|-----------|
| **显存占用** | ~7.5 GB | ~6.0 GB (-20%) | ~7.8 GB |
| **生成时间** | 5-8 分钟 | 5-8 分钟 | 8-13 分钟 (+60%) |
| **模型面数** | 40k | 40k | 40k |
| **细节质量** | 基准 | +5-10% | +30-40% |
| **稳定性** | ⚠️ 第二次变平面 | ✅ 稳定 | ✅ 稳定 |
| **支持分辨率** | 384³ | 448³ (+17%) | 512³ (+33%) |

### 质量提升示例

**当前**: 40k 面，30 步，384³
- 大轮廓清晰
- 细节不够（护甲凹槽、武器细节模糊）
- 边缘有时不够锐利

**mmgp 优化 + 50 步 + 448³**:
- 大轮廓清晰 ✅
- 细节提升 30-40%（护甲凹槽清晰，武器棱角分明）
- 边缘锐利 ✅
- 面数依然 40k（后续可 Blender 细分到 160k+）

---

## 风险评估

### mmgp 集成风险

**低风险**:
- ✅ mmgp 是成熟项目，Hunyuan3D-2GP 已验证
- ✅ 可选功能，不影响现有流程
- ✅ 失败时自动回退到标准 offload

**需要注意**:
- ⚠️ mmgp 可能与某些 PyTorch 版本不兼容
- ⚠️ 需要测试多次连续生成的稳定性
- ⚠️ Profile 选择需要根据实际显存调整

### 参数提升风险

**中等风险**:
- ⚠️ 448³ 可能在某些情况下 OOM
- ⚠️ 512³ 在 8GB VRAM 上高风险
- ✅ 已有降级重试机制（384 → 320 → 256）

---

## 下一步行动

1. **立即执行**: 安装 mmgp 并集成（1-2 小时）
2. **测试验证**: 多次连续生成，验证稳定性（30 分钟）
3. **参数调优**: 在稳定的基础上提升参数（1 小时）
4. **文档更新**: 更新 README，说明优化效果

---

## 参考链接

- [mmgp GitHub](https://github.com/deepbeepmeep/mmgp)
- [mmgp PyPI](https://pypi.org/project/mmgp/)
- [Hunyuan3D-2GP](https://github.com/deepbeepmeep/Hunyuan3D-2GP)
- [Modly](https://github.com/lightningpixel/modly)
- [Hunyuan3D-2-WinPortable](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable)
- [Tencent Hunyuan3D Issue #12](https://github.com/Tencent/Hunyuan3D-2/issues/12)
