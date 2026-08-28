"""Photo2Print API 端到端测试：上传图片 → 轮询任务 → 下载 STL/3MF"""
import time
import requests
from pathlib import Path

API_BASE = "http://127.0.0.1:8000/api"
TEST_IMAGE = r"D:\photo2print\Hunyuan3D-2.1\hy3dshape\demos\demo.png"

def test_end_to_end():
    # 1. 提交生成任务
    print(f"上传图片: {TEST_IMAGE}")
    with open(TEST_IMAGE, "rb") as f:
        resp = requests.post(
            f"{API_BASE}/generate",
            files={"files": ("demo.png", f, "image/png")},
            data={"views": "front", "size_mm": 80, "flatten": "true"},
        )
    resp.raise_for_status()
    job_id = resp.json()["job_id"]
    print(f"任务已提交: {job_id}")

    # 2. 轮询直到完成或失败
    for i in range(120):
        time.sleep(5)
        status = requests.get(f"{API_BASE}/status/{job_id}").json()
        print(f"[{i*5}s] {status['state']} {status['progress']*100:.0f}% - {status['message']}")
        if status["state"] in ("done", "error"):
            break

    if status["state"] == "error":
        print(f"❌ 任务失败: {status['message']}")
        return

    # 3. 下载结果
    result = status["result"]
    print(f"✅ 生成完成: {result['faces']} 面, 水密={result['watertight']}, 尺寸={result['size_mm']} mm")

    out_dir = Path("D:/photo2print/test_downloads")
    out_dir.mkdir(exist_ok=True)

    for fmt in ("stl", "3mf", "glb"):
        r = requests.get(f"{API_BASE}/download/{job_id}/{fmt}")
        if r.status_code == 200:
            out = out_dir / f"test_{job_id}.{fmt}"
            out.write_bytes(r.content)
            print(f"  下载: {out} ({len(r.content)} 字节)")

if __name__ == "__main__":
    test_end_to_end()
