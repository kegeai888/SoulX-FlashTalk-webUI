#!/usr/bin/env python3
"""
WebUI 基础测试脚本
"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """测试所有模块导入"""
    print("测试模块导入...")

    try:
        import gradio as gr
        print(f"✅ Gradio {gr.__version__}")
    except ImportError as e:
        print(f"❌ Gradio 导入失败: {e}")
        return False

    try:
        from webui.config import PROJECT_ROOT, MODEL_PATHS, INFER_PARAMS
        print(f"✅ Config 模块")
        print(f"   项目根目录: {PROJECT_ROOT}")
    except Exception as e:
        print(f"❌ Config 导入失败: {e}")
        return False

    try:
        from webui.utils.port_manager import check_port_occupied
        print(f"✅ Port Manager 模块")
    except Exception as e:
        print(f"❌ Port Manager 导入失败: {e}")
        return False

    try:
        from webui.utils.path_manager import get_output_path
        print(f"✅ Path Manager 模块")
    except Exception as e:
        print(f"❌ Path Manager 导入失败: {e}")
        return False

    try:
        from webui.styles.theme import FLASHTALK_THEME
        print(f"✅ Theme 模块")
    except Exception as e:
        print(f"❌ Theme 导入失败: {e}")
        return False

    try:
        from webui.components.header import create_header
        print(f"✅ Header 组件")
    except Exception as e:
        print(f"❌ Header 导入失败: {e}")
        return False

    try:
        from webui.components.single_gpu_tab import create_single_gpu_tab
        print(f"✅ Single GPU Tab 组件")
    except Exception as e:
        print(f"❌ Single GPU Tab 导入失败: {e}")
        return False

    try:
        from webui.components.multi_gpu_tab import create_multi_gpu_tab
        print(f"✅ Multi GPU Tab 组件")
    except Exception as e:
        print(f"❌ Multi GPU Tab 导入失败: {e}")
        return False

    return True


def test_directories():
    """测试目录结构"""
    print("\n测试目录结构...")

    from webui.config import PROJECT_ROOT, OUTPUT_DIR

    required_dirs = [
        PROJECT_ROOT / "webui",
        PROJECT_ROOT / "webui" / "components",
        PROJECT_ROOT / "webui" / "utils",
        PROJECT_ROOT / "webui" / "styles",
        OUTPUT_DIR,
    ]

    all_exist = True
    for dir_path in required_dirs:
        if dir_path.exists():
            print(f"✅ {dir_path.relative_to(PROJECT_ROOT)}")
        else:
            print(f"❌ {dir_path.relative_to(PROJECT_ROOT)} 不存在")
            all_exist = False

    return all_exist


def test_app_creation():
    """测试应用创建"""
    print("\n测试应用创建...")

    try:
        from webui.app import create_app
        app = create_app()
        print("✅ Gradio 应用创建成功")
        return True
    except Exception as e:
        print(f"❌ 应用创建失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("  SoulX-FlashTalk WebUI 测试")
    print("=" * 50)
    print()

    success = True

    # 测试导入
    if not test_imports():
        success = False

    # 测试目录
    if not test_directories():
        success = False

    # 测试应用创建
    if not test_app_creation():
        success = False

    print()
    print("=" * 50)
    if success:
        print("✅ 所有测试通过！")
        print("=" * 50)
        sys.exit(0)
    else:
        print("❌ 部分测试失败")
        print("=" * 50)
        sys.exit(1)
