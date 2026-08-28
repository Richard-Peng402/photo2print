"""测试 mmgp 集成是否成功"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_mmgp_import():
    """测试 mmgp 是否可以导入"""
    print("=== 测试 1: 检查 mmgp 导入 ===")
    try:
        from mmgp import ModelPatcher
        print("✓ mmgp 导入成功")
        return True
    except ImportError as e:
        print(f"✗ mmgp 导入失败: {e}")
        return False

def test_pipeline_integration():
    """测试 pipeline.py 集成"""
    print("\n=== 测试 2: 检查 ShapeEngine 集成 ===")
    try:
        from app.pipeline import ShapeEngine, MMGP_AVAILABLE
        print(f"✓ ShapeEngine 导入成功")
        print(f"  MMGP_AVAILABLE = {MMGP_AVAILABLE}")
        return MMGP_AVAILABLE
    except Exception as e:
        print(f"✗ ShapeEngine 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_torch_cuda():
    """测试 CUDA 是否可用"""
    print("\n=== 测试 3: 检查 CUDA 环境 ===")
    try:
        import torch
        print(f"✓ PyTorch 版本: {torch.__version__}")
        print(f"  CUDA 可用: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"  CUDA 版本: {torch.version.cuda}")
            print(f"  GPU 型号: {torch.cuda.get_device_name(0)}")
            print(f"  总显存: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
        return torch.cuda.is_available()
    except Exception as e:
        print(f"✗ CUDA 检查失败: {e}")
        return False

def main():
    print("Photo2Print mmgp 集成测试\n")

    results = []
    results.append(("mmgp 导入", test_mmgp_import()))
    results.append(("Pipeline 集成", test_pipeline_integration()))
    results.append(("CUDA 环境", test_torch_cuda()))

    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print("=" * 50)

    all_passed = True
    for name, passed in results:
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False

    print("=" * 50)
    if all_passed:
        print("\n✅ 所有测试通过！mmgp 集成成功。")
        print("\n下一步:")
        print("1. 重启服务: python -m uvicorn app.main:app")
        print("2. 访问 http://127.0.0.1:8000")
        print("3. 测试多视角生成")
    else:
        print("\n⚠️  部分测试失败，请检查上述错误信息。")

    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
