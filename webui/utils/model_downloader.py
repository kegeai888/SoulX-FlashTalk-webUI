"""
模型下载工具模块
"""
import os
from pathlib import Path
from typing import Optional, Callable
from loguru import logger
from huggingface_hub import snapshot_download, hf_hub_download
from huggingface_hub.utils import HfHubHTTPError


def download_model(
    model_id: str,
    local_dir: Path,
    progress_callback: Optional[Callable[[int, int], None]] = None,
    force_download: bool = False
) -> bool:
    """
    从 Hugging Face 下载模型

    Args:
        model_id: Hugging Face 模型 ID (如 'Soul-AILab/SoulX-FlashTalk-14B')
        local_dir: 本地保存目录
        progress_callback: 进度回调函数 (current, total)
        force_download: 是否强制重新下载

    Returns:
        bool: 下载是否成功
    """
    try:
        logger.info(f"开始下载模型: {model_id} -> {local_dir}")

        # 确保目录存在
        local_dir.mkdir(parents=True, exist_ok=True)

        # 使用 snapshot_download 下载整个模型
        snapshot_download(
            repo_id=model_id,
            local_dir=str(local_dir),
            local_dir_use_symlinks=False,
            resume_download=True,
            force_download=force_download,
        )

        logger.info(f"模型下载完成: {model_id}")
        return True

    except HfHubHTTPError as e:
        logger.error(f"下载模型失败 (HTTP 错误): {e}")
        return False
    except Exception as e:
        logger.error(f"下载模型失败: {e}")
        return False


def verify_model(model_path: Path, required_files: Optional[list] = None) -> bool:
    """
    验证模型完整性

    Args:
        model_path: 模型目录路径
        required_files: 必需的文件列表（默认检查 config.json）

    Returns:
        bool: 模型是否完整
    """
    if not model_path.exists():
        logger.error(f"模型路径不存在: {model_path}")
        return False

    if required_files is None:
        # 默认检查常见的模型文件
        required_files = ["config.json"]

    missing_files = []
    for filename in required_files:
        file_path = model_path / filename
        if not file_path.exists():
            missing_files.append(filename)

    if missing_files:
        logger.error(f"模型文件缺失: {missing_files}")
        return False

    logger.info(f"模型验证通过: {model_path}")
    return True


def get_model_size(model_path: Path) -> int:
    """
    获取模型目录的总大小（字节）

    Args:
        model_path: 模型目录路径

    Returns:
        int: 总大小（字节）
    """
    if not model_path.exists():
        return 0

    total_size = 0
    for file_path in model_path.rglob('*'):
        if file_path.is_file():
            total_size += file_path.stat().st_size

    return total_size


def format_size(size_bytes: int) -> str:
    """
    格式化文件大小

    Args:
        size_bytes: 字节数

    Returns:
        str: 格式化后的大小字符串
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def check_model_downloaded(model_path: Path) -> tuple[bool, str]:
    """
    检查模型是否已下载

    Args:
        model_path: 模型目录路径

    Returns:
        tuple[bool, str]: (是否已下载, 状态信息)
    """
    if not model_path.exists():
        return False, "模型未下载"

    if verify_model(model_path):
        size = get_model_size(model_path)
        return True, f"已下载 ({format_size(size)})"
    else:
        return False, "模型文件不完整"
