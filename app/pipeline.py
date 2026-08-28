r"""形状生成引擎：封装 Hunyuan3D-2.1 形状生成管线（shape-only，不做纹理）。

- 单图：tencent/Hunyuan3D-2.1（subfolder hunyuan3d-dit-v2-1）
- 多视图（2–4 张）：tencent/Hunyuan3D-2mv（subfolder hunyuan3d-dit-v2-mv），
  输入为 {'front'/'back'/'left'/'right': PIL.Image} 视图字典
  （注：官方未发布 2.1mv，2.1 代码兼容加载 2mv 权重）
- 8GB 显存：fp16 + 优化的 CPU offload
- 权重缓存到项目 models\ 目录（HY3DGEN_MODELS），走 hf-mirror.com 镜像
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

# 必须在 import torch/hy3dshape 之前设置
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")


REPO_DIR = Path(__file__).resolve().parent.parent / "Hunyuan3D-2.1"
sys.path.insert(0, str(REPO_DIR / "hy3dshape"))

VALID_VIEWS = ("front", "left", "right", "back")


class ShapeEngine:
    def __init__(self, models_dir: Path):
        os.environ["HY3DGEN_MODELS"] = str(models_dir / "hy3dgen")
        self.models_dir = models_dir
        self.pipeline_std = None   # 单图管线
        self.pipeline_mv = None    # 多视图管线
        self.rembg = None
        self.std_repo = os.environ.get("HY3D_STD_REPO", "tencent/Hunyuan3D-2.1")
        self.std_subfolder = os.environ.get("HY3D_STD_SUBFOLDER", "hunyuan3d-dit-v2-1")
        self.mv_repo = os.environ.get("HY3D_MV_REPO", "tencent/Hunyuan3D-2mv")
        self.mv_subfolder = os.environ.get("HY3D_MV_SUBFOLDER", "hunyuan3d-dit-v2-mv")
        self.num_steps = int(os.environ.get("HY3D_STEPS", "30"))  # 回退到 30 步（50 步会生成平面）
        self.octree_resolution = int(os.environ.get("HY3D_OCTREE", "384"))  # 保持 384

    def load(self):
        """加载单图管线 + rembg；多视图管线按需懒加载。

        8GB 显存装不下全量模型（DiT+VAE+DINO 约 7GB），必须先 CPU 加载，
        再启用逐模块 offload（前向时按需上显卡），不能先 to('cuda')。
        """
        import torch  # noqa: F401 —— 确认 CUDA 可用再加载模型
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA 不可用：请确认已安装 cu128 版 PyTorch")

        from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline
        from hy3dshape.rembg import BackgroundRemover

        t0 = time.time()
        self.pipeline_std = self._load_pipeline(self.std_repo, self.std_subfolder)
        self.rembg = BackgroundRemover()
        print(f"[ShapeEngine] 单图管线加载完成，耗时 {time.time() - t0:.1f}s")

    @staticmethod
    def _load_pipeline(repo, subfolder):
        from hy3dshape.pipelines import Hunyuan3DDiTFlowMatchingPipeline
        import torch as _torch

        # 加载前清理显存,减少碎片
        if _torch.cuda.is_available():
            _torch.cuda.empty_cache()
            _torch.cuda.ipc_collect()

        pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
            repo,
            subfolder=subfolder,
            use_safetensors=False,
            device="cpu",   # 先 CPU，mmgp 要求模型先在 CPU
        )

        # 官方 enable_model_cpu_offload 依赖 diffusers 的 self.components，
        # 但该自定义 Pipeline 没实现这个属性，这里按 model_cpu_offload_seq 补上
        pipe.components = {
            "conditioner": pipe.conditioner,
            "model": pipe.model,
            "vae": pipe.vae,
        }

        # 尝试使用 mmgp 优化
        mmgp_success = False
        try:
            from mmgp import offload, profile_type

            # 创建 mmgp 需要的字典映射
            # 注意: mmgp 要求主模型命名为 "transformer"
            mmgp_dict = {
                "conditioner": pipe.conditioner,
                "transformer": pipe.model,      # mmgp 要求命名为 transformer
                "vae": pipe.vae
            }

            # Profile 2: HighRAM_LowVRAM - 8GB VRAM + 24GB+ RAM
            print(f"[ShapeEngine] 正在应用 mmgp 优化 (Profile 2: HighRAM_LowVRAM)...")
            offload.profile(mmgp_dict, profile_type.HighRAM_LowVRAM)

            # 更新回 pipe
            pipe.conditioner = mmgp_dict["conditioner"]
            pipe.model = mmgp_dict["transformer"]
            pipe.vae = mmgp_dict["vae"]

            # 更新 components
            pipe.components["conditioner"] = pipe.conditioner
            pipe.components["model"] = pipe.model
            pipe.components["vae"] = pipe.vae

            mmgp_success = True
            print(f"[ShapeEngine] ✓ mmgp 优化成功 (预计显存节省 ~20%)")

        except ImportError:
            print(f"[ShapeEngine] mmgp 未安装，使用标准 CPU offload")
        except Exception as e:
            print(f"[ShapeEngine] mmgp 初始化失败: {e}")
            print(f"[ShapeEngine] 回退到标准 CPU offload")
            import traceback
            traceback.print_exc()

        # 如果 mmgp 失败，回退到标准 offload
        if not mmgp_success:
            pipe.enable_model_cpu_offload(device="cuda")

        # 权重留在 CPU（逐模块按需上卡），但中间张量统一在 CUDA 上创建，
        # 否则 self.device='cpu' 会让 latents 在 CPU、scheduler.step 报设备不一致
        pipe.device = _torch.device("cuda")
        return pipe

    def _load_mv(self):
        t0 = time.time()
        pipe = self._load_pipeline(self.mv_repo, self.mv_subfolder)
        print(f"[ShapeEngine] 多视图管线加载完成，耗时 {time.time() - t0:.1f}s")
        return pipe

    def remove_background(self, image_paths: list[Path]):
        """逐张抠图，返回 RGBA PIL 图像列表。已在 RGBA 模式的图原样保留。"""
        from PIL import Image

        images = []
        for p in image_paths:
            img = Image.open(p)
            if img.mode == "RGBA":
                images.append(img)
            else:
                images.append(self.rembg(img.convert("RGB")))
        return images

    def generate(self, images, views: list[str], out_glb: Path, on_progress=None) -> Path:
        """images: PIL 列表；views: 与 images 等长的 front/left/right/back 标签。"""
        import torch
        from hy3dshape import FaceReducer, FloaterRemover, DegenerateFaceRemover

        def report(msg):
            if on_progress:
                on_progress(msg)
            print(f"[ShapeEngine] {msg}", flush=True)

        if len(images) > 1:
            if self.pipeline_mv is None:
                report("首次使用多视图，加载多视图管线（需下载权重）…")
                # 先清理显存碎片
                torch.cuda.empty_cache()
                import gc
                gc.collect()

                # 加载多视角模型
                self.pipeline_mv = self._load_mv()

                # 8GB 显卡容不下两个模型，卸载单图模型释放显存
                if self.pipeline_std is not None:
                    report("多视图加载完成，卸载单图模型释放显存…")
                    del self.pipeline_std
                    self.pipeline_std = None
                    torch.cuda.empty_cache()
                    gc.collect()

            # 相同视角后传覆盖先传；未出现的视角由模型脑补
            image_dict = {}
            for img, v in zip(images, views):
                v = v if v in VALID_VIEWS else "front"
                image_dict[v] = img
            pipe_input = image_dict
            pipe = self.pipeline_mv
        else:
            pipe_input = images[0]
            pipe = self.pipeline_std

        total = self.num_steps

        def cb(step, t, outputs):
            report(f"扩散采样 {step + 1}/{total}")

        report("开始扩散采样…")
        t0 = time.time()
        mesh = None
        last_err = None

        # 每次推理前彻底清理显存和状态，避免第二次生成时残留影响
        torch.cuda.empty_cache()
        torch.cuda.synchronize()
        import gc
        gc.collect()

        # 8GB 显存紧张：VAE 解码分辨率高易 OOM，逐档降级重试
        for octree in [self.octree_resolution, 320, 256]:
            try:
                mesh = pipe(
                    image=pipe_input,
                    num_inference_steps=self.num_steps,
                    octree_resolution=octree,
                    dual_guidance=False,   # 批次 3→2，激活内存减 1/3，8GB 显存必需
                    callback=cb,
                    callback_steps=max(total // 10, 1),
                )[0]
                # 采样完成后立即释放显存
                torch.cuda.empty_cache()
                if octree != self.octree_resolution:
                    report(f"显存不足已自动降档：octree_resolution={octree}")
                break
            except torch.cuda.OutOfMemoryError as e:
                last_err = e
                torch.cuda.empty_cache()
                report(f"octree_resolution={octree} 显存不足，降档重试…")
        if mesh is None:
            raise RuntimeError(f"显存不足（已尝试多档降级）：{last_err}")
        report(f"采样完成，耗时 {time.time() - t0:.1f}s")

        report("网格清理（Floater/Degenerate/FaceReduce）…")
        mesh = FloaterRemover()(mesh)
        mesh = DegenerateFaceRemover()(mesh)
        mesh = FaceReducer()(mesh)

        out_glb.parent.mkdir(parents=True, exist_ok=True)
        mesh.export(str(out_glb))
        torch.cuda.empty_cache()
        report(f"已导出 {out_glb.name}（{len(mesh.faces)} 面）")
        return out_glb
