"""Photo2Print FastAPI 后端：上传照片 → 后台重建 → 进度查询 → 下载打印文件。"""
from __future__ import annotations

import os
import shutil
import threading
import time
import uuid
from pathlib import Path

# 8GB 显存环境：设置 PyTorch 内存分配器优化
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "max_split_size_mb:512"
# 使用系统内存分配器，减少段错误风险
os.environ["MALLOC_TRIM_THRESHOLD_"] = "0"
# 允许 CUDA 上下文在子线程中使用（解决跨线程段错误）
os.environ["CUDA_LAUNCH_BLOCKING"] = "0"

import torch
# 设置 PyTorch 多进程共享策略为 file_system，允许跨线程
torch.multiprocessing.set_sharing_strategy('file_system')

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUTS_DIR = BASE_DIR / "outputs"
STATIC_DIR = Path(__file__).resolve().parent / "static"
MAX_IMAGES = 8

app = FastAPI(title="Photo2Print")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# job_id -> {state, progress, message, result, error}
JOBS: dict[str, dict] = {}
JOBS_LOCK = threading.Lock()
# GPU 同一时刻只跑一个重建任务
GPU_LOCK = threading.Lock()

# 模型在独立线程预加载，避免阻塞服务启动
from app.pipeline import ShapeEngine  # noqa: E402

ENGINE = ShapeEngine(models_dir=BASE_DIR / "models")
ENGINE_READY = threading.Event()
ENGINE_ERROR: list[str] = []


def _preload_engine():
    try:
        ENGINE.load()
        ENGINE_READY.set()
    except Exception as e:  # 加载失败也要让服务起来，错误透传到任务状态
        ENGINE_ERROR.append(f"{type(e).__name__}: {e}")
        ENGINE_READY.set()


threading.Thread(target=_preload_engine, daemon=True).start()


def _set_job(job_id: str, **kwargs):
    with JOBS_LOCK:
        JOBS[job_id].update(kwargs)


def _run_job(job_id: str, image_paths: list[Path], views: list[str], opts: dict):
    def progress(state: str, frac: float, msg: str):
        _set_job(job_id, state=state, progress=round(frac, 3), message=msg)

    try:
        ENGINE_READY.wait()
        if ENGINE_ERROR:
            raise RuntimeError("模型加载失败：" + ENGINE_ERROR[0])

        with GPU_LOCK:
            out_dir = OUTPUTS_DIR / job_id
            progress("preprocess", 0.05, "抠图去背景…")
            images = ENGINE.remove_background(image_paths)

            progress("generate", 0.2, "AI 三维重建中（1–3 分钟）…")
            glb_path = ENGINE.generate(
                images, views, out_dir / "raw.glb",
                on_progress=lambda m: progress("generate", 0.5, m),
            )

            progress("postprocess", 0.8, "打印后处理（修复/抽稀/缩放）…")
            from app.postprocess import process_for_print

            result = process_for_print(
                glb_path, out_dir,
                target_size_mm=opts["size_mm"],
                flatten=opts["flatten"],
                on_progress=lambda m: progress("postprocess", 0.9, m),
            )

        _set_job(
            job_id, state="done", progress=1.0, message="完成",
            result={
                "faces": result.faces,
                "watertight": result.watertight,
                "size_mm": result.size_mm,
                "has_3mf": bool(result.threemf_path),
            },
        )
    except Exception as e:
        import traceback
        error_msg = f"{type(e).__name__}: {e}"
        traceback.print_exc()  # 输出到服务日志
        _set_job(job_id, state="error", message=error_msg)


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/engine")
def engine_status():
    if not ENGINE_READY.is_set():
        return {"ready": False, "error": ""}
    return {"ready": not ENGINE_ERROR, "error": ENGINE_ERROR[0] if ENGINE_ERROR else ""}


@app.post("/api/generate")
async def generate(
    files: list[UploadFile] = File(...),
    views: str = Form(""),          # 逗号分隔的视角标签 front/left/right/back，与 files 一一对应
    size_mm: float = Form(80.0),
    flatten: bool = Form(False),
):
    if not 1 <= len(files) <= MAX_IMAGES:
        raise HTTPException(400, f"请上传 1–{MAX_IMAGES} 张照片")
    view_list = [v.strip() for v in views.split(",")] if views else []
    if len(view_list) != len(files):
        view_list = ["front"] * len(files)

    job_id = uuid.uuid4().hex[:12]
    job_dir = OUTPUTS_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    image_paths = []
    for i, f in enumerate(files):
        suffix = Path(f.filename or f"img{i}.png").suffix or ".png"
        p = job_dir / f"input_{i}{suffix}"
        with p.open("wb") as fp:
            shutil.copyfileobj(f.file, fp)
        image_paths.append(p)

    with JOBS_LOCK:
        JOBS[job_id] = {"state": "queued", "progress": 0.0, "message": "排队中…", "result": None}

    threading.Thread(
        target=_run_job, args=(job_id, image_paths, view_list, {"size_mm": size_mm, "flatten": flatten}),
        daemon=True,
    ).start()
    return {"job_id": job_id}


@app.get("/api/status/{job_id}")
def status(job_id: str):
    with JOBS_LOCK:
        job = JOBS.get(job_id)
    if job is None:
        raise HTTPException(404, "任务不存在")
    return job


@app.get("/api/download/{job_id}/{fmt}")
def download(job_id: str, fmt: str):
    if fmt not in ("stl", "3mf", "glb"):
        raise HTTPException(400, "格式仅支持 stl/3mf/glb")
    path = OUTPUTS_DIR / job_id / f"model.{fmt}"
    if not path.exists():
        raise HTTPException(404, "文件不存在（3MF 可能导出失败，请用 STL）")
    return FileResponse(path, filename=f"photo2print_{job_id}.{fmt}")


@app.on_event("startup")
def _cleanup_old_outputs():
    """启动时清理 24 小时前的输出目录。"""
    now = time.time()
    for d in OUTPUTS_DIR.glob("*"):
        if d.is_dir() and now - d.stat().st_mtime > 24 * 3600:
            shutil.rmtree(d, ignore_errors=True)
