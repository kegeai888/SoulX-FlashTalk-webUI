"""
多 GPU 推理组件
"""
import gradio as gr
import os
import sys
import subprocess
from datetime import datetime
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from webui.utils.path_manager import get_output_path, get_example_files
from webui.config import get_model_path


def run_multi_gpu_inference(
    gpu_ids,
    input_prompt,
    cond_image,
    audio_path,
    seed,
    progress=gr.Progress()
):
    """
    多 GPU 推理函数（使用 torchrun）

    Args:
        gpu_ids: GPU ID 列表（如 "0,1,2,3"）
        input_prompt: 文本提示词
        cond_image: 条件图像路径
        audio_path: 音频文件路径
        seed: 随机种子
        progress: Gradio 进度对象

    Returns:
        tuple: (视频路径, 日志文本)
    """
    # 延迟导入
    from loguru import logger

    try:
        # 解析 GPU IDs
        gpu_list = [x.strip() for x in gpu_ids.split(',') if x.strip()]
        num_gpus = len(gpu_list)

        if num_gpus == 0:
            raise gr.Error("请至少指定一个 GPU ID（例如: '0,1,2,3'）")

        cuda_visible_devices = ",".join(gpu_list)

        # 获取模型路径
        ckpt_dir = str(get_model_path("flashtalk"))
        wav2vec_dir = str(get_model_path("wav2vec"))

        # 生成输出路径
        output_path = get_output_path()

        # 构建 torchrun 命令
        cmd = [
            "torchrun",
            f"--nproc_per_node={num_gpus}",
            "generate_video.py",
            "--ckpt_dir", ckpt_dir,
            "--wav2vec_dir", wav2vec_dir,
            "--input_prompt", input_prompt,
            "--cond_image", cond_image,
            "--audio_path", audio_path,
            "--audio_encode_mode", "stream",
            "--base_seed", str(int(seed)),
            "--save_file", str(output_path)
        ]

        # 设置环境变量
        env = os.environ.copy()
        env["CUDA_VISIBLE_DEVICES"] = cuda_visible_devices

        logger.info(f"启动多 GPU 推理: {' '.join(cmd)}")
        logger.info(f"可见设备: {cuda_visible_devices}")

        progress(0, desc="启动多 GPU 进程...")

        # 执行命令并捕获输出
        process = subprocess.Popen(
            cmd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            buffers=1,
            universal_newlines=True
        )

        # 实时读取日志
        log_lines = []
        for line in process.stdout:
            log_lines.append(line)
            print(line, end='')  # 同时输出到控制台

            # 根据日志更新进度
            if "Generate video chunk" in line:
                progress(0.5, desc="生成视频块...")
            elif "Saving generated video" in line:
                progress(0.9, desc="保存视频...")

        # 等待进程完成
        process.wait()

        if process.returncode != 0:
            error_log = "\n".join(log_lines[-20:])  # 最后 20 行日志
            raise gr.Error(f"多 GPU 进程失败（返回码 {process.returncode}）\n\n{error_log}")

        # 检查输出文件
        if not os.path.exists(output_path):
            raise gr.Error("输出视频文件未找到，请检查终端日志")

        progress(1.0, desc="完成！")
        logger.info(f"多 GPU 推理完成: {output_path}")

        log_text = "\n".join(log_lines)
        return str(output_path), log_text

    except Exception as e:
        logger.error(f"多 GPU 推理失败: {e}")
        raise gr.Error(f"多 GPU 推理失败: {str(e)}")


def create_multi_gpu_tab():
    """创建多 GPU 推理 Tab"""
    examples = get_example_files()

    with gr.Tab("多 GPU 推理"):
        gr.Markdown("### 多 GPU 推理模式\n使用 torchrun 进行分布式推理，实时推理需要 8xH800 或更高配置")

        with gr.Row():
            # 左侧：输入参数
            with gr.Column(scale=1):
                gpu_ids = gr.Textbox(
                    label="GPU IDs",
                    value="0,1,2,3,4,5,6,7",
                    placeholder="例如: 0,1,2,3",
                    info="用逗号分隔的 GPU ID 列表"
                )
                input_prompt = gr.Textbox(
                    label="文本提示词",
                    value="A person is talking. Only the foreground characters are moving, the background remains static.",
                    lines=3
                )
                cond_image = gr.Image(
                    label="条件图像",
                    type="filepath",
                    value=examples.get("image")
                )
                audio_file = gr.Audio(
                    label="音频文件",
                    type="filepath",
                    value=examples.get("audio")
                )
                seed = gr.Number(label="随机种子", value=9999, precision=0)

                run_btn = gr.Button("🚀 开始生成", variant="primary", size="lg")

            # 右侧：输出结果
            with gr.Column(scale=1):
                gr.Markdown("#### 实时日志")
                log_output = gr.Textbox(
                    label="",
                    lines=15,
                    max_lines=20,
                    show_label=False,
                    interactive=False,
                    placeholder="日志将在这里显示..."
                )

                output_video = gr.Video(label="生成的视频", height=400)
                output_file = gr.File(label="下载视频")

        # 绑定事件
        run_btn.click(
            fn=run_multi_gpu_inference,
            inputs=[gpu_ids, input_prompt, cond_image, audio_file, seed],
            outputs=[output_video, log_output]
        ).then(
            fn=lambda x: x,
            inputs=[output_video],
            outputs=[output_file]
        )


if __name__ == "__main__":
    # 测试
    with gr.Blocks() as demo:
        create_multi_gpu_tab()
    demo.launch()
