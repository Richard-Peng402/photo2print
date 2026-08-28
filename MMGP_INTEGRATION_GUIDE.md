# mmgp 集成指南

基于 mmgp 3.7.14 源码分析

## mmgp 的正确使用方式

### 核心 API

```python
from mmgp import offload, profile_type

# 方法 1: 使用预设 Profile（推荐）
offload.profile(pipe, profile_type.HighRAM_LowVRAM)

# 方法 2: 手动配置
offload.all(pipe, 
    pinToMemory=True,              # 启用 RAM pinning（需要 48GB+ RAM）
    quantizeTransformer=True,       # 量化 transformer（默认）
    extraModelsToQuantize=["vae"]  # 额外量化的模块
)
```

### Profile 类型

根据源码 `mmgp/__init__.py`:

```python
class profile_type(int, enum.Enum):
    HighRAM_HighVRAM  = 1     # 高 RAM + 高 VRAM
    HighRAM_LowVRAM   = 2     # 高 RAM + 低 VRAM  ← 适合 8GB VRAM + 32GB RAM
    LowRAM_HighVRAM   = 3     # 低 RAM + 高 VRAM
    LowRAM_LowVRAM    = 4     # 低 RAM + 低 VRAM
    VerylowRAM_LowVRAM = 5    # 极低 RAM + 低 VRAM
```

**我们的配置**: RTX 5060 8GB VRAM + 24GB RAM
**推荐**: `profile_type.HighRAM_LowVRAM` (Profile 2)

### 关键要求

1. **模型必须先加载到 CPU**:
   ```python
   pipe = Pipeline.from_pretrained(..., device="cpu")
   ```

2. **对于 Hunyuan3D 的特殊情况**:
   ```python
   # Hunyuan3D 没有标准的 pipe 对象
   # 需要手动创建字典映射
   pipe_dict = {
       "conditioner": pipe.conditioner,
       "transformer": pipe.model,      # 必须命名为 "transformer"
       "vae": pipe.vae
   }
   offload.profile(pipe_dict, profile_type.HighRAM_LowVRAM)
   ```

3. **`transformer` 是必需的**:
   - mmgp 要求有一个名为 `transformer` 的模型
   - 这是主要的图像/视频生成模型
   - 默认会被量化到 8-bit

## 具体集成步骤

### 步骤 1: 修改 `_load_pipeline` 方法

```python
@staticmethod
def _load_pipeline(repo, subfolder):
    from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline
    import torch as _torch

    # 加载前清理显存
    if _torch.cuda.is_available():
        _torch.cuda.empty_cache()
        _torch.cuda.ipc_collect()

    # 加载到 CPU（mmgp 要求）
    pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
        repo,
        subfolder=subfolder,
        use_safetensors=False,
        device="cpu",
    )

    # 创建 components 字典（Hunyuan3D 需要）
    pipe.components = {
        "conditioner": pipe.conditioner,
        "model": pipe.model,
        "vae": pipe.vae,
    }

    # 应用 mmgp 优化
    try:
        from mmgp import offload, profile_type
        
        # 创建 mmgp 需要的映射
        # 注意: 必须用 "transformer" 而不是 "model"
        mmgp_dict = {
            "conditioner": pipe.conditioner,
            "transformer": pipe.model,      # mmgp 要求命名为 transformer
            "vae": pipe.vae
        }
        
        # 应用 Profile 2 (HighRAM_LowVRAM) - 8GB VRAM + 24GB RAM
        offload.profile(mmgp_dict, profile_type.HighRAM_LowVRAM)
        
        # 更新回 pipe
        pipe.conditioner = mmgp_dict["conditioner"]
        pipe.model = mmgp_dict["transformer"]
        pipe.vae = mmgp_dict["vae"]
        
        # 更新 components
        pipe.components["conditioner"] = pipe.conditioner
        pipe.components["model"] = pipe.model
        pipe.components["vae"] = pipe.vae
        
        print(f"[ShapeEngine] mmgp 优化已应用 (Profile: HighRAM_LowVRAM)")
        
    except ImportError:
        print(f"[ShapeEngine] mmgp 未安装，使用标准 CPU offload")
        pipe.enable_model_cpu_offload(device="cuda")
    except Exception as e:
        print(f"[ShapeEngine] mmgp 初始化失败: {e}")
        print(f"[ShapeEngine] 回退到标准 CPU offload")
        pipe.enable_model_cpu_offload(device="cuda")

    # 设置设备为 CUDA（中间张量）
    pipe.device = _torch.device("cuda")
    
    return pipe
```

### 步骤 2: 测试验证

```bash
# 1. 重启服务
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# 2. 生成一次，观察日志
# 应该看到: "[ShapeEngine] mmgp 优化已应用 (Profile: HighRAM_LowVRAM)"

# 3. 连续生成 3 次，验证稳定性
```

## 预期效果

| 指标 | 当前 (accelerate) | mmgp (Profile 2) | 提升 |
|------|-------------------|------------------|------|
| 显存占用 | ~7.5 GB | ~6.0 GB | -20% |
| 加载时间 | ~24s | ~24s | 持平 |
| 推理时间 | 5-8 min | 5-8 min | 持平 |
| 稳定性 | ✅ | ✅ | 持平 |
| 支持分辨率 | 384³ | 448³ 或 512³ | +17-33% |

## 潜在问题和解决方案

### 问题 1: 量化导致精度损失

**表现**: 生成的模型质量下降

**解决**:
```python
offload.all(mmgp_dict, quantizeTransformer=False)
```

### 问题 2: RAM 不足

**表现**: 系统变卡，或 OOM

**解决**: 切换到 Profile 4 或 5
```python
offload.profile(mmgp_dict, profile_type.LowRAM_LowVRAM)
```

### 问题 3: 与 Hunyuan3D 的 hooks 冲突

**表现**: 加载失败或推理报错

**解决**: 不使用 mmgp，保持当前的 accelerate 方案

## mmgp vs accelerate 对比

| 特性 | accelerate | mmgp |
|------|-----------|------|
| 易用性 | ✅ 简单 | ⚠️ 需要配置 |
| 显存优化 | ✅ 基础优化 | ✅✅ 激进优化 |
| 量化支持 | ❌ 无 | ✅ 8-bit |
| RAM pinning | ❌ 无 | ✅ 有 |
| 多次加载优化 | ⚠️ 较差 | ✅ 优秀 |
| 稳定性 | ✅ 成熟 | ⚠️ 可能冲突 |

## 决策建议

### 场景 1: 当前方案已够用
- 30 步生成稳定
- 细节质量可接受
- **建议**: 保持当前方案

### 场景 2: 需要更高分辨率
- 想用 448³ 或 512³
- 当前 OOM
- **建议**: 集成 mmgp

### 场景 3: 需要 50 步但 OOM
- 30 步细节不够
- 50 步 OOM
- **建议**: 集成 mmgp + 修复坐标转换

## 下一步行动

1. ✅ 已保存当前代码到 git (master 分支)
2. ✅ 已创建 mmgp-research 分支
3. ⏳ 实施 mmgp 集成
4. ⏳ 测试验证
5. ⏳ 如果成功，merge 到 master

---

*基于 mmgp 3.7.14 源码分析*
*日期: 2026-08-28*
