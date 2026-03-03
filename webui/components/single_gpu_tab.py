"""
单 GPU 推理组件
"""
import gradio as gr
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from webui.utils.path_manager import get_output_path, get_example_files
from webui.config import get_model_path

# 全局变量存储已加载的 pipeline
_pipeline = None
_loaded_ckpt_dir = None
_loaded_wav2vec_dir = None


def save_video_to_file(frames_list, video_path, audio_path, fps):
    """保存视频文件"""
    import imageio
    import subprocess
    import numpy as np
    from loguru import logger

    temp_video_path = str(video_path).replace('.mp4', '_temp.mp4')

    # 确保目录存在
    os.makedirs(os.path.dirname(video_path), exist_ok=True)

    try:
        # 写入视频帧
        with imageio.get_writer(temp_video_path, format='mp4', mode='I',
                                fps=fps, codec='h264', ffmpeg_params=['-bf', '0']) as writer:
            for frames in frames_list:
                frames = frames.numpy().astype(np.uint8)
                for i in range(frames.shape[0]):
                    frame = frames[i, :, :, :]
                    writer.append_data(frame)

        # 合并音频和视频
        cmd = ['ffmpeg', '-i', temp_video_path, '-i', audio_path,
               '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
               '-shortest', str(video_path), '-y']
        subprocess.run(cmd, check=True, capture_output=True)

        logger.info(f"视频保存成功: {video_path}")
        return str(video_path)

    except Exception as e:
        logger.error(f"保存视频失败: {e}")
        raise e
    finally:
        if os.path.exists(temp_video_path):
            os.remove(temp_video_path)


def run_single_gpu_inference(
    input_prompt,
    cond_image,
    audio_path,
    seed,
    cpu_offload,
    audio_encode_mode="stream",
    progress=gr.Progress()
):
    """
    单 GPU 推理函数

    Args:
        input_prompt: 文本提示词
        cond_image: 条件图像路径
        audio_path: 音频文件路径
        seed: 随机种子
        cpu_offload: 是否使用 CPU offload
        audio_encode_mode: 音频编码模式 ('once' 或 'stream')
        progress: Gradio 进度对象

    Returns:
        str: 生成的视频文件路径
    """
    global _pipeline, _loaded_ckpt_dir, _loaded_wav2vec_dir

    # 延迟导入以避免启动时的依赖问题
    import torch
    import numpy as np
    import time
    import librosa
    from collections import deque
    from loguru import logger
    from flash_talk.inference import get_pipeline, get_base_data, get_audio_embedding, run_pipeline, infer_params

    try:
        # 获取模型路径
        ckpt_dir = str(get_model_path("flashtalk"))
        wav2vec_dir = str(get_model_path("wav2vec"))

        # 1. 加载模型
        if _pipeline is None or _loaded_ckpt_dir != ckpt_dir or _loaded_wav2vec_dir != wav2vec_dir:
            progress(0, desc="正在加载模型...")
            logger.info(f"加载 pipeline: ckpt_dir={ckpt_dir}, wav2vec_dir={wav2vec_dir}")

            _pipeline = get_pipeline(
                world_size=1,
                ckpt_dir=ckpt_dir,
                wav2vec_dir=wav2vec_dir,
                cpu_offload=cpu_offload
            )
            _loaded_ckpt_dir = ckpt_dir
            _loaded_wav2vec_dir = wav2vec_dir
            logger.info("模型加载完成")

        # 2. 准备数据
        progress(0.1, desc="准备数据...")

        base_seed = int(seed) if seed >= 0 else 9999

        # 获取推理参数
        sample_rate = infer_params['sample_rate']
        tgt_fps = infer_params['tgt_fps']
        cached_audio_duration = infer_params['cached_audio_duration']
        frame_num = infer_params['frame_num']
        motion_frames_num = infer_params['motion_frames_num']
        slice_len = frame_num - motion_frames_num

        # 准备基础数据
        get_base_data(_pipeline, input_prompt=input_prompt, cond_image=cond_image, base_seed=base_seed)

        # 加载音频
        human_speech_array_all, _ = librosa.load(audio_path, sr=sample_rate, mono=True)
        logger.info(f"音频加载完成，长度: {len(human_speech_array_all)/sample_rate:.2f}秒")

        generated_list = []

        # 3. 生成视频
        progress(0.2, desc="开始生成视频...")

        if audio_encode_mode == 'stream':
            # 流式编码模式
            cached_audio_length_sum = sample_rate * cached_audio_duration
            audio_end_idx = cached_audio_duration * tgt_fps
            audio_start_idx = audio_end_idx - frame_num

            audio_dq = deque([0.0] * cached_audio_length_sum, maxlen=cached_audio_length_sum)

            human_speech_array_slice_len = slice_len * sample_rate // tgt_fps
            human_speech_array_slices = human_speech_array_all[:(len(human_speech_array_all)//(human_speech_array_slice_len))*human_speech_array_slice_len].reshape(-1, human_speech_array_slice_len)

            total_chunks = len(human_speech_array_slices)
            for chunk_idx, human_speech_array in enumerate(human_speech_array_slices):
                progress(0.2 + 0.7 * (chunk_idx / total_chunks), desc=f"生成中 {chunk_idx+1}/{total_chunks}")

                # 流式编码音频块
                audio_dq.extend(human_speech_array.tolist())
                audio_array = np.array(audio_dq)
                audio_embedding = get_audio_embedding(_pipeline, audio_array, audio_start_idx, audio_end_idx)

                torch.cuda.synchronize()
                start_time = time.time()

                # 推理
                video = run_pipeline(_pipeline, audio_embedding)

                torch.cuda.synchronize()
                end_time = time.time()
                logger.info(f"生成视频块 {chunk_idx} 完成，耗时: {(end_time - start_time):.2f}秒")

                generated_list.append(video.cpu())

        else:
            # 一次性编码模式
            audio_embedding_all = get_audio_embedding(_pipeline, human_speech_array_all)
            audio_embedding_chunks_list = [
                audio_embedding_all[:, i * slice_len: i * slice_len + frame_num].contiguous()
                for i in range((audio_embedding_all.shape[1]-frame_num) // slice_len)
            ]

            total_chunks = len(audio_embedding_chunks_list)
            for chunk_idx, audio_embedding_chunk in enumerate(audio_embedding_chunks_list):
                progress(0.2 + 0.7 * (chunk_idx / total_chunks), desc=f"生成中 {chunk_idx+1}/{total_chunks}")

                torch.cuda.synchronize()
                start_time = time.time()

                video = run_pipeline(_pipeline, audio_embedding_chunk)

                torch.cuda.synchronize()
                end_time = time.time()
                logger.info(f"生成视频块 {chunk_idx} 完成，耗时: {(end_time - start_time):.2f}秒")

                generated_list.append(video.cpu())

        # 4. 保存视频
        progress(0.9, desc="保存视频...")

        output_path = get_output_path()
        save_video_to_file(generated_list, output_path, audio_path, tgt_fps)

        progress(1.0, desc="完成！")
        logger.info(f"推理完成，输出: {output_path}")

        return str(output_path)

    except Exception as e:
        logger.error(f"推理失败: {e}")
        raise gr.Error(f"推理失败: {str(e)}")


def create_single_gpu_tab():
    """创建单 GPU 推理 Tab"""
    examples = get_example_files()

    with gr.Tab("单 GPU 推理"):
        gr.Markdown("### 单 GPU 推理模式\n适用于单卡推理，需要 >64G VRAM（使用 CPU Offload 可降至 40G）")

        with gr.Row():
            # 左侧：输入参数
            with gr.Column(scale=1):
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

                with gr.Row():
                    seed = gr.Number(label="随机种子 (-1为随机)", value=-1, precision=0)
                    cpu_offload = gr.Checkbox(label="CPU Offload (降低 VRAM 至 40G)", value=True)

                run_btn = gr.Button("🚀 开始生成", variant="primary", size="lg")

            # 右侧：输出结果
            with gr.Column(scale=1):
                output_video = gr.Video(label="生成的视频", height=500)
                output_file = gr.File(label="下载视频")

        # 绑定事件
        run_btn.click(
            fn=run_single_gpu_inference,
            inputs=[input_prompt, cond_image, audio_file, seed, cpu_offload],
            outputs=[output_video]
        ).then(
            fn=lambda x: x,
            inputs=[output_video],
            outputs=[output_file]
        )

        # 样例展示区域
        gr.Markdown("---")
        gr.Markdown("### 📦 样例素材")
        gr.Markdown("点击下方样例可快速加载到上方输入框")

        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("**图像样例**")
                example_image_display = gr.Image(
                    value=examples.get("image"),
                    label="man.png",
                    height=200,
                    interactive=False
                )
                load_image_btn = gr.Button("📥 加载此图像", size="sm")

            with gr.Column(scale=1):
                gr.Markdown("**音频样例**")
                example_audio_display = gr.Audio(
                    value=examples.get("audio"),
                    label="test.mp3",
                    interactive=False
                )
                load_audio_btn = gr.Button("📥 加载此音频", size="sm")

        # 绑定加载按钮事件
        load_image_btn.click(
            fn=lambda: examples.get("image"),
            inputs=[],
            outputs=[cond_image]
        )

        load_audio_btn.click(
            fn=lambda: examples.get("audio"),
            inputs=[],
            outputs=[audio_file]
        )


if __name__ == "__main__":
    # 测试
    with gr.Blocks() as demo:
        create_single_gpu_tab()
    demo.launch()
