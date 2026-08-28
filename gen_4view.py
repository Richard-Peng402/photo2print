"""
一体化 4 视角生成脚本 - 独立进程运行，不依赖对话轮次
直接调用 ShapeEngine，不经过 Web 服务，避免服务进程被回收的问题。
"""
import sys
import time
from pathlib import Path

BASE_DIR = Path(r"D:\photo2print")
sys.path.insert(0, str(BASE_DIR))

LOG = BASE_DIR / "gen_4view.log"

def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def main():
    log("=== 启动 4 视角生成 ===")

    from app.pipeline import ShapeEngine
    from app.postprocess import process_for_print

    engine = ShapeEngine(models_dir=BASE_DIR / "models")
    log("加载引擎中（约 30 秒）…")
    engine.load()
    log("引擎加载完成")

    img_dir = BASE_DIR / "test_red_astray"
    images_views = [
        ("front.png", "front"),
        ("view_0_back.png", "back"),
        ("view_3_left-side.png", "left"),
        ("view_6_right-side.png", "right"),
    ]
    image_paths = [img_dir / name for name, _ in images_views]
    views = [v for _, v in images_views]

    out_dir = BASE_DIR / "outputs" / "final_4view"
    out_dir.mkdir(parents=True, exist_ok=True)

    log("抠图去背景…")
    imgs = engine.remove_background(image_paths)

    log("开始 AI 三维重建（4 视角，约 3-5 分钟）…")
    glb_path = engine.generate(
        imgs, views, out_dir / "raw.glb",
        on_progress=lambda m: log(f"  {m}"),
    )
    log(f"重建完成: {glb_path}")

    log("后处理（修复/水密/缩放/切平）…")
    result = process_for_print(
        glb_path, out_dir,
        target_size_mm=100.0,
        flatten=True,
        on_progress=lambda m: log(f"  {m}"),
    )

    log(f"=== 完成! ===")
    log(f"面数: {result.faces}")
    log(f"水密: {result.watertight}")
    log(f"尺寸: {result.size_mm} mm")

    # 复制到 D 盘根目录方便查看
    import shutil
    for fmt in ["stl", "glb", "3mf"]:
        src = out_dir / f"model.{fmt}"
        if src.exists():
            dst = BASE_DIR / "outputs" / f"red_astray_4view_FINAL.{fmt}"
            shutil.copy(src, dst)
            log(f"已保存: {dst}")

    log("SUCCESS")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        log(f"ERROR: {type(e).__name__}: {e}")
        log(traceback.format_exc())
