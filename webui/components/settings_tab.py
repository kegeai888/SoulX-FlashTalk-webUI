"""
设置组件
"""
import gradio as gr
import sys
import torch
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from webui.config import INFER_PARAMS, MODEL_PATHS, OUTPUT_DIR, DEFAULT_PORT


def get_system_info():
    """获取系统信息"""
    info = []

    # Python 版本
    info.append(f"**Python**: {sys.version.split()[0]}")

    # PyTorch 版本
    info.append(f"**PyTorch**: {torch.__version__}")

    # CUDA 信息
    if torch.cuda.is_available():
        info.append(f"**CUDA**: {torch.version.cuda}")
        info.append(f"**GPU 数量**: {torch.cuda.device_count()}")
        for i in range(torch.cuda.device_count()):
            gpu_name = torch.cuda.get_device_name(i)
            gpu_memory = torch.cuda.get_device_properties(i).total_memory / 1024**3
            info.append(f"  - GPU {i}: {gpu_name} ({gpu_memory:.1f} GB)")
    else:
        info.append("**CUDA**: 不可用")

    # 模型路径
    info.append(f"\n**模型路径**:")
    for name, path in MODEL_PATHS.items():
        exists = "✅" if path.exists() else "❌"
        info.append(f"  - {name}: {exists} {path}")

    # 输出目录
    info.append(f"\n**输出目录**: {OUTPUT_DIR}")

    return "\n".join(info)


def update_infer_params(frame_num, tgt_fps, sample_steps, height, width):
    """更新推理参数"""
    try:
        INFER_PARAMS['frame_num'] = int(frame_num)
        INFER_PARAMS['tgt_fps'] = int(tgt_fps)
        INFER_PARAMS['sample_steps'] = int(sample_steps)
        INFER_PARAMS['height'] = int(height)
        INFER_PARAMS['width'] = int(width)

        return "✅ 参数已更新（仅在当前会话有效）"
    except Exception as e:
        return f"❌ 更新失败: {e}"


def create_settings_tab():
    """创建设置 Tab"""
    with gr.Tab("设置"):
        gr.Markdown("### 系统信息和推理参数配置")

        with gr.Row():
            # 左侧：系统信息
            with gr.Column(scale=1):
                gr.Markdown("#### 系统信息")
                system_info = gr.Markdown(get_system_info())
                refresh_btn = gr.Button("🔄 刷新信息", size="sm")

                refresh_btn.click(
                    fn=get_system_info,
                    outputs=system_info
                )

            # 右侧：推理参数
            with gr.Column(scale=1):
                gr.Markdown("#### 推理参数")
                gr.Markdown("⚠️ 修改这些参数可能影响生成质量和速度")

                frame_num = gr.Number(
                    label="每次生成帧数 (frame_num)",
                    value=INFER_PARAMS['frame_num'],
                    precision=0,
                    info="每个视频块的帧数"
                )

                tgt_fps = gr.Number(
                    label="目标帧率 (tgt_fps)",
                    value=INFER_PARAMS['tgt_fps'],
                    precision=0,
                    info="输出视频的帧率"
                )

                sample_steps = gr.Number(
                    label="采样步数 (sample_steps)",
                    value=INFER_PARAMS['sample_steps'],
                    precision=0,
                    info="扩散模型的采样步数（蒸馏后仅需 4 步）"
                )

                with gr.Row():
                    height = gr.Number(
                        label="高度 (height)",
                        value=INFER_PARAMS['height'],
                        precision=0
                    )
                    width = gr.Number(
                        label="宽度 (width)",
                        value=INFER_PARAMS['width'],
                        precision=0
                    )

                update_btn = gr.Button("💾 应用参数", variant="primary")
                status_msg = gr.Markdown("")

                update_btn.click(
                    fn=update_infer_params,
                    inputs=[frame_num, tgt_fps, sample_steps, height, width],
                    outputs=status_msg
                )

                gr.Markdown("---")
                gr.Markdown("#### 其他配置")
                gr.Markdown(f"**默认端口**: {DEFAULT_PORT}")
                gr.Markdown(f"**输出目录**: `{OUTPUT_DIR}`")
                gr.Markdown("**音频采样率**: 16kHz")
                gr.Markdown("**音频编码模式**: stream（流式）")


if __name__ == "__main__":
    # 测试
    with gr.Blocks() as demo:
        create_settings_tab()
    demo.launch()
