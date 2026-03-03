"""
模型管理组件
"""
import gradio as gr
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from webui.config import MODEL_PATHS
from webui.utils.model_downloader import (
    check_model_downloaded,
    download_model,
    get_model_size,
    format_size
)


def check_all_models():
    """检查所有模型状态"""
    results = []

    for name, path in MODEL_PATHS.items():
        is_downloaded, status = check_model_downloaded(path)

        if is_downloaded:
            size = get_model_size(path)
            results.append(f"✅ **{name}**: {status}")
        else:
            results.append(f"❌ **{name}**: {status}")

    return "\n".join(results)


def download_flashtalk_model(progress=gr.Progress()):
    """下载 FlashTalk 模型"""
    import os
    os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

    model_path = MODEL_PATHS["flashtalk"]
    repo_id = "Soul-AILab/SoulX-FlashTalk-14B"

    progress(0, desc="开始下载 FlashTalk 模型...")

    try:
        success = download_model(repo_id, model_path)

        if success:
            size = get_model_size(model_path)
            progress(1.0, desc="下载完成！")
            return f"✅ FlashTalk 模型下载完成！\n大小: {format_size(size)}\n路径: {model_path}"
        else:
            return "❌ 下载失败，请检查网络连接或查看日志"

    except Exception as e:
        return f"❌ 下载失败: {str(e)}"


def download_wav2vec_model(progress=gr.Progress()):
    """下载 Wav2Vec2 模型"""
    import os
    os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

    model_path = MODEL_PATHS["wav2vec"]
    repo_id = "TencentGameMate/chinese-wav2vec2-base"

    progress(0, desc="开始下载 Wav2Vec2 模型...")

    try:
        success = download_model(repo_id, model_path)

        if success:
            size = get_model_size(model_path)
            progress(1.0, desc="下载完成！")
            return f"✅ Wav2Vec2 模型下载完成！\n大小: {format_size(size)}\n路径: {model_path}"
        else:
            return "❌ 下载失败，请检查网络连接或查看日志"

    except Exception as e:
        return f"❌ 下载失败: {str(e)}"


def create_model_manager_tab():
    """创建模型管理 Tab"""
    with gr.Tab("模型管理"):
        gr.Markdown("### 模型下载和管理")
        gr.Markdown("从 Hugging Face 下载所需的模型文件（使用 hf-mirror.com 加速）")

        with gr.Row():
            # 左侧：FlashTalk 模型
            with gr.Column(scale=1):
                gr.Markdown("#### 模型状态")
                model_status = gr.Markdown(check_all_models())
                refresh_btn = gr.Button("🔄 刷新状态", size="sm")

                refresh_btn.click(
                    fn=check_all_models,
                    outputs=model_status
                )

                gr.Markdown("---")
                gr.Markdown("#### SoulX-FlashTalk-14B")
                gr.Markdown("**大小**: ~51GB")
                gr.Markdown("**说明**: 14B 参数的主模型，包含 Transformer、VAE、CLIP、T5 等组件")

                download_flashtalk_btn = gr.Button(
                    "📥 下载 FlashTalk 模型",
                    variant="primary",
                    size="lg"
                )
                flashtalk_status = gr.Markdown("")

                download_flashtalk_btn.click(
                    fn=download_flashtalk_model,
                    outputs=flashtalk_status
                )

            # 右侧：Wav2Vec2 模型和使用说明
            with gr.Column(scale=1):
                gr.Markdown("#### chinese-wav2vec2-base")
                gr.Markdown("**大小**: ~1.5GB")
                gr.Markdown("**说明**: 中文音频特征提取模型，用于音频编码")

                download_wav2vec_btn = gr.Button(
                    "📥 下载 Wav2Vec2 模型",
                    variant="primary",
                    size="lg"
                )
                wav2vec_status = gr.Markdown("")

                download_wav2vec_btn.click(
                    fn=download_wav2vec_model,
                    outputs=wav2vec_status
                )

                gr.Markdown("---")

                # 使用说明
                with gr.Accordion("📖 使用说明", open=False):
                    gr.Markdown("""
### 模型下载说明

#### 方法 1: 使用 WebUI（推荐）
直接点击上方的下载按钮，模型会自动下载到 `./models/` 目录。

#### 方法 2: 使用命令行
```bash
# 激活环境
conda activate py312

# 运行下载脚本
python download_models_v2.py
```

#### 方法 3: 手动下载
```bash
export HF_ENDPOINT=https://hf-mirror.com
huggingface-cli download Soul-AILab/SoulX-FlashTalk-14B --local-dir ./models/SoulX-FlashTalk-14B
huggingface-cli download TencentGameMate/chinese-wav2vec2-base --local-dir ./models/chinese-wav2vec2-base
```

#### 注意事项
- 下载需要较长时间（FlashTalk 约 50 分钟，Wav2Vec2 约 3 分钟）
- 确保有足够的磁盘空间（至少 60GB）
- 使用 hf-mirror.com 镜像加速下载
- 下载过程中请勿关闭浏览器或终止进程
                    """)


if __name__ == "__main__":
    # 测试
    with gr.Blocks() as demo:
        create_model_manager_tab()
    demo.launch()
