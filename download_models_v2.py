#!/usr/bin/env python3
"""
模型下载脚本 v2 - 使用 hf-mirror.com
"""
import os
import sys
from pathlib import Path

# 设置 HF 镜像（使用更稳定的镜像）
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

from huggingface_hub import snapshot_download
from tqdm import tqdm

def download_model_with_progress(repo_id, local_dir):
    """下载模型并显示进度"""
    print(f"\n{'='*60}")
    print(f"开始下载: {repo_id}")
    print(f"保存到: {local_dir}")
    print(f"镜像: {os.environ.get('HF_ENDPOINT', 'default')}")
    print(f"{'='*60}\n")

    try:
        # 创建目录
        Path(local_dir).mkdir(parents=True, exist_ok=True)

        # 下载模型
        snapshot_download(
            repo_id=repo_id,
            local_dir=local_dir,
            local_dir_use_symlinks=False,
            resume_download=True,
        )

        print(f"\n✅ 下载完成: {repo_id}\n")
        return True

    except Exception as e:
        print(f"\n❌ 下载失败: {e}\n")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  SoulX-FlashTalk 模型下载工具")
    print("="*60)

    # 模型列表
    models = [
        ("Soul-AILab/SoulX-FlashTalk-14B", "./models/SoulX-FlashTalk-14B"),
        ("TencentGameMate/chinese-wav2vec2-base", "./models/chinese-wav2vec2-base"),
    ]

    success_count = 0

    for repo_id, local_dir in models:
        if download_model_with_progress(repo_id, local_dir):
            success_count += 1

    print("\n" + "="*60)
    print(f"  下载完成: {success_count}/{len(models)} 个模型")
    print("="*60 + "\n")

    if success_count < len(models):
        sys.exit(1)
