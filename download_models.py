#!/usr/bin/env python3
"""
模型下载脚本
"""
import os
import sys
from pathlib import Path

# 设置 HF 镜像
os.environ["HF_ENDPOINT"] = "http://hf.x-gpu.com"

from huggingface_hub import snapshot_download

def download_model(repo_id, local_dir):
    """下载模型"""
    print(f"开始下载: {repo_id}")
    print(f"保存到: {local_dir}")

    try:
        snapshot_download(
            repo_id=repo_id,
            local_dir=local_dir,
            local_dir_use_symlinks=False,
            resume_download=True,
        )
        print(f"✅ 下载完成: {repo_id}")
        return True
    except Exception as e:
        print(f"❌ 下载失败: {e}")
        return False

if __name__ == "__main__":
    # 下载两个模型
    models = [
        ("Soul-AILab/SoulX-FlashTalk-14B", "./models/SoulX-FlashTalk-14B"),
        ("TencentGameMate/chinese-wav2vec2-base", "./models/chinese-wav2vec2-base"),
    ]

    for repo_id, local_dir in models:
        success = download_model(repo_id, local_dir)
        if not success:
            sys.exit(1)

    print("\n✅ 所有模型下载完成！")
