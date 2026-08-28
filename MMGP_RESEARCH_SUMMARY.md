# mmgp 深入研究总结

## 研究时间: 2026-08-28 19:30-19:40

---

## 已完成的工作

### 1. 代码保护 ✅

**创建 git 仓库**:
- `master` 分支: 稳定版本（30 步，推理前清理显存）
- `mmgp-research` 分支: mmgp 集成版本

**备份文件**:
- `app/pipeline.py.backup`
- `app/main.py.backup`

### 2. mmgp 源码分析 ✅

**核心发现**:
- mmgp 3.7.14 by DeepBeepMeep
- 替代 accelerate 库，专门优化多次加载/卸载场景
- 5 种 Profile: 1-5 对应不同硬件配置

**正确用法**:
```python
from mmgp import offload, profile_type

# 方法 1: 使用 Profile
offload.profile(pipe_dict, profile_type.HighRAM_LowVRAM)

# 方法 2: 手动配置
offload.all(pipe_dict, 
    pinToMemory=True,
    quantizeTransformer=True,
    extraModelsToQuantize=["vae"]
)
```

**关键要求**:
1. 模型必须先加载到 CPU
2. 需要创建字典映射，主模型命名为 `"transformer"`
3. Profile 2 (HighRAM_LowVRAM) 适合 8GB VRAM + 24GB RAM

### 3. mmgp 集成实施 ✅

**修改位置**: `app/pipeline.py` 第 69-129 行

**集成策略**:
```python
# 1. 创建 mmgp 字典映射
mmgp_dict = {
    "conditioner": pipe.conditioner,
    "transformer": pipe.model,      # 必须命名为 transformer
    "vae": pipe.vae
}

# 2. 应用 Profile 2
offload.profile(mmgp_dict, profile_type.HighRAM_LowVRAM)

# 3. 更新回 pipe
pipe.model = mmgp_dict["transformer"]
# ...
```

**错误处理**:
- try-except 包裹
- 失败时自动回退到 accelerate
- 打印详细错误信息

### 4. 文档创建 ✅

- **MMGP_INTEGRATION_GUIDE.md** - 完整集成指南
- **MMGP_RESEARCH_SUMMARY.md** - 本文件

---

## 发现的重要问题

### 问题: 50 步生成变平面

**表现**:
- 30 步: 正常立体模型 (1.91 MB)
- 50 步: 平面薄片 (0.16 MB)

**根本原因**: 不是 AI 生成问题！

**分析**:

**30 步 (成功)**:
```
raw.glb:   [2.0, 1.69, 2.0]   ← Y轴最小
model.glb: [80,  80,   68]    ← Y轴变最大（正确）
```

**50 步 (失败)**:
```
raw.glb:   [1.98, 2.0, 1.67]  ← Y轴最大
model.glb: [79,  14.9, 78]    ← Y轴变最小（错误！）
```

**问题出在**: `app/postprocess.py` 第 113-115 行的坐标轴旋转逻辑

```python
# 这个旋转假设 Y 轴总是竖直的
# 但 50 步生成的模型 Y 轴是最大的，旋转后被压扁了
mesh.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
```

**解决方案**: 需要智能检测哪个轴最长，然后旋转到 Z 轴

---

## 当前状态

### master 分支（稳定版本）
- ✅ 推理前清理显存
- ✅ 30 步采样
- ✅ 384³ 分辨率
- ✅ accelerate CPU offload
- ⚠️ 显存占用 ~7.5 GB

### mmgp-research 分支（集成版本）
- ✅ mmgp Profile 2 优化
- ✅ 30 步采样
- ✅ 384³ 分辨率
- ⏳ 待测试显存占用（预计 ~6.0 GB）
- ⏳ 待验证稳定性

---

## 下一步测试计划

### 测试 1: 验证 mmgp 集成成功

**操作**:
1. 观察服务启动日志
2. 查找 `"✓ mmgp 优化成功"`

**预期**:
- 日志中显示 mmgp 成功应用
- 无错误信息

**如果失败**:
- 查看错误堆栈
- 可能是 mmgp 与 Hunyuan3D 的 hooks 冲突
- 回退到 master 分支

### 测试 2: 显存占用对比

**操作**:
1. 生成一次模型
2. 记录峰值显存

**预期**:
- accelerate: ~7.5 GB
- mmgp: ~6.0 GB (-20%)

### 测试 3: 稳定性验证

**操作**:
连续生成 3 次，检查是否都正常

**预期**:
- 3 次都是立体模型
- 无变平面问题

### 测试 4: 更高分辨率

**如果 mmgp 成功且显存有余**:
```python
self.octree_resolution = 448  # 384 → 448 (+17%)
```

**预期**:
- 不 OOM
- 细节提升

---

## 技术要点总结

### mmgp 的工作原理

1. **激进的 CPU offload**:
   - 比 accelerate 更激进地将模型转移到 RAM
   - 只在使用时才加载到 VRAM

2. **8-bit 量化**:
   - transformer 默认量化到 8-bit
   - 减少 VRAM 占用但可能轻微影响质量

3. **RAM pinning** (需要 48GB+ RAM):
   - 将模型固定在 RAM 中
   - 加速 VRAM ↔ RAM 传输
   - 我们的 24GB RAM 不建议启用

4. **Profile 系统**:
   - 预设的硬件配置组合
   - Profile 2 适合我们的配置

### Profile 2 (HighRAM_LowVRAM) 的特点

**适用硬件**:
- VRAM: 8-12 GB
- RAM: 24-48 GB

**优化策略**:
- 激进 CPU offload
- Transformer 量化到 8-bit
- 不启用 RAM pinning（RAM 不够）
- 优先保证 VRAM 不 OOM

### 与 Hunyuan3D 的适配

**挑战**:
- Hunyuan3D 没有标准 pipe 接口
- 需要手动创建字典映射
- `model` 需要重命名为 `transformer`

**解决**:
```python
mmgp_dict = {
    "conditioner": pipe.conditioner,
    "transformer": pipe.model,  # 重命名
    "vae": pipe.vae
}
```

---

## Git 分支管理

### 分支结构

```
master (稳定)
  ├─ ce299f0 保存当前工作状态：推理前清理显存，30步采样
  │
mmgp-research (实验)
  ├─ ce299f0 保存当前工作状态：推理前清理显存，30步采样
  └─ 0a63cb2 集成 mmgp: Profile 2 (HighRAM_LowVRAM) 优化
```

### 切换分支

```bash
# 切换到稳定版本
git checkout master

# 切换到 mmgp 版本
git checkout mmgp-research

# 查看当前分支
git branch
```

### 合并策略

**如果 mmgp 测试成功**:
```bash
git checkout master
git merge mmgp-research
```

**如果 mmgp 测试失败**:
```bash
# 保留 mmgp-research 分支供后续研究
# 继续使用 master 分支
git checkout master
```

---

## 参考资料

### 项目链接

- [mmgp GitHub](https://github.com/deepbeepmeep/mmgp)
- [mmgp PyPI](https://pypi.org/project/mmgp/)
- [Hunyuan3D-2GP](https://github.com/deepbeepmeep/Hunyuan3D-2GP)
- [Modly](https://github.com/lightningpixel/modly)

### 本地文档

- `OPTIMIZATION_PLAN.md` - 优化方案分析
- `CURRENT_OPTIMIZATIONS.md` - 当前优化总结
- `MMGP_INTEGRATION_GUIDE.md` - mmgp 集成指南
- `MMGP_RESEARCH_SUMMARY.md` - 本文件

---

## 决策建议

### 情况 A: mmgp 集成成功 ✅

**预期**:
- 显存降低到 6.0 GB
- 稳定性保持
- 可以支持 448³ 或 512³

**行动**:
1. Merge 到 master
2. 提升分辨率参数
3. 修复 50 步的坐标转换问题

### 情况 B: mmgp 集成失败 ❌

**可能原因**:
- 与 Hunyuan3D hooks 冲突
- Profile 2 不适合我们的配置
- mmgp 版本不兼容

**行动**:
1. 回退到 master 分支
2. 保留 mmgp-research 分支供后续研究
3. 使用当前稳定方案（30 步 + accelerate）

### 情况 C: mmgp 部分成功 ⚠️

**表现**:
- 显存降低但质量下降
- 或显存未明显降低

**行动**:
1. 尝试其他 Profile
2. 禁用量化: `quantizeTransformer=False`
3. 根据效果决定是否 merge

---

## 待解决问题清单

1. ⏳ **50 步坐标转换** - 需要修复 `postprocess.py` 的旋转逻辑
2. ⏳ **mmgp 稳定性** - 需要测试验证
3. ⏳ **更高分辨率** - 在 mmgp 成功后尝试 448³ 或 512³
4. ⏳ **细节质量** - 如果 50 步修复后仍不够，考虑 Blender 细分

---

*最后更新: 2026-08-28 19:40*
*当前状态: mmgp 已集成，等待测试*
