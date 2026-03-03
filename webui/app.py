"""
SoulX-FlashTalk WebUI 主应用
"""
import gradio as gr
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from webui.styles.theme import FLASHTALK_THEME, CUSTOM_CSS
from webui.components.header import create_header
from webui.components.single_gpu_tab import create_single_gpu_tab
from webui.components.multi_gpu_tab import create_multi_gpu_tab
from webui.components.model_manager import create_model_manager_tab
from webui.components.settings_tab import create_settings_tab
from webui.config import DEFAULT_PORT
from webui.utils.port_manager import ensure_port_available
from loguru import logger


def create_app():
    """
    创建 Gradio 应用

    Returns:
        gr.Blocks: Gradio 应用对象
    """
    with gr.Blocks(title="SoulX-FlashTalk WebUI") as app:
        # 标题
        create_header()

        # Tab 页面
        with gr.Tabs():
            create_single_gpu_tab()
            create_multi_gpu_tab()
            create_model_manager_tab()
            create_settings_tab()

        # 页脚
        gr.Markdown(
            """
            ---
            <div style="text-align: center; color: #64748b; font-size: 14px;">
                <p>基于 <a href="https://github.com/Soul-AILab/SoulX-FlashTalk" target="_blank">SoulX-FlashTalk</a> 开发</p>
                <p>Powered by Gradio 5.49.1 | PyTorch 2.7.1 | CUDA 12.8</p>
            </div>
            """
        )

    return app


def launch_app(
    server_port: int = DEFAULT_PORT,
    server_name: str = "0.0.0.0",
    share: bool = False
):
    """
    启动 WebUI 应用

    Args:
        server_port: 服务器端口
        server_name: 服务器地址
        share: 是否创建公共链接
    """
    # 确保端口可用
    logger.info(f"检查端口 {server_port} 可用性...")
    if not ensure_port_available(server_port):
        logger.error(f"端口 {server_port} 不可用，启动失败")
        return

    # 创建并启动应用
    logger.info("创建 Gradio 应用...")
    app = create_app()

    logger.info(f"启动 WebUI 服务: http://{server_name}:{server_port}")
    app.launch(
        server_name=server_name,
        server_port=server_port,
        share=share,
        show_error=True,
        quiet=False,
        # Gradio 6.0+ 参数位置
        theme=FLASHTALK_THEME,
        css=CUSTOM_CSS
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="SoulX-FlashTalk WebUI")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="服务器端口")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="服务器地址")
    parser.add_argument("--share", action="store_true", help="创建公共链接")

    args = parser.parse_args()

    launch_app(
        server_port=args.port,
        server_name=args.host,
        share=args.share
    )
