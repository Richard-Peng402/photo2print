"""CLI 冒烟测试：单张图片 → GLB，验证模型加载、显存占用、生成耗时。

用法：
    .venv\\Scripts\\python smoke_test.py [图片路径]
不传图片时使用 Hunyuan3D-2.1 仓库自带的 demos/demo.png。
"""
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
os.environ["HY3DGEN_MODELS"] = str(Path(__file__).parent / "models" / "hy3dgen")

import torch  # noqa: E402

print(f"torch {torch.__version__}  cuda {torch.version.cuda}")
print(f"CUDA 可用: {torch.cuda.is_available()}  架构: {torch.cuda.get_arch_list()}")
assert torch.cuda.is_available(), "CUDA 不可用"

sys.path.insert(0, str(Path(__file__).parent / "app"))
from pipeline import ShapeEngine  # noqa: E402

image = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path(__file__).parent / "Hunyuan3D-2.1" / "hy3dshape" / "demos" / "demo.png"
)
print(f"输入图片: {image}")
assert image.exists(), f"图片不存在: {image}"

engine = ShapeEngine(models_dir=Path(__file__).parent / "models")

t0 = time.time()
engine.load()
print(f"模型加载: {time.time() - t0:.1f}s  显存: {torch.cuda.memory_allocated()/2**30:.2f} GiB")

t0 = time.time()
img = engine.remove_background([image])
out = Path(__file__).parent / "outputs" / "smoke" / "raw.glb"
engine.generate(img, ["front"], out)
print(f"生成耗时: {time.time() - t0:.1f}s  峰值显存: {torch.cuda.max_memory_allocated()/2**30:.2f} GiB")
print(f"输出: {out}")

# 顺手验证后处理
from postprocess import process_for_print  # noqa: E402

r = process_for_print(out, out.parent, target_size_mm=80)
print(f"后处理: {r.faces} 面, 水密={r.watertight}, 尺寸={r.size_mm} mm")
print(f"STL: {r.stl_path}")
