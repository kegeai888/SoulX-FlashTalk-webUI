"""
路径管理工具模块
"""
import os
from datetime import datetime
from pathlib import Path
from typing import Optional
from loguru import logger

# 导入项目配置
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from webui.config import PROJECT_ROOT, OUTPUT_DIR, MODEL_PATHS


def get_output_path(prefix: str = "outputs", extension: str = "mp4") -> Path:
    """
    生成带时间戳的输出文件路径

    Args:
        prefix: 文件名前缀
        extension: 文件扩展名（不含点）

    Returns:
        Path: 输出文件的绝对路径
    """
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"{prefix}_{timestamp}.{extension}"
    return OUTPUT_DIR / filename


def ensure_directories() -> None:
    """
    确保必要的目录存在
    """
    directories = [
        OUTPUT_DIR,
        MODEL_PATHS["flashtalk"].parent,  # models/
    ]

    for directory in directories:
        if not directory.exists():
            directory.mkdir(parents=True, exist_ok=True)
            logger.info(f"创建目录: {directory}")
        else:
            logger.debug(f"目录已存在: {directory}")


def get_model_path(model_name: str) -> Path:
    """
    获取模型路径

    Args:
        model_name: 模型名称 ('flashtalk' 或 'wav2vec')

    Returns:
        Path: 模型绝对路径
    """
    if model_name not in MODEL_PATHS:
        raise ValueError(f"未知的模型名称: {model_name}. 可用: {list(MODEL_PATHS.keys())}")

    model_path = MODEL_PATHS[model_name]

    if not model_path.exists():
        logger.warning(f"模型路径不存在: {model_path}")

    return model_path


def get_example_files() -> dict:
    """
    获取示例文件路径

    Returns:
        dict: 示例文件路径字典
    """
    examples_dir = PROJECT_ROOT / "examples"

    return {
        "image": str(examples_dir / "man.png") if (examples_dir / "man.png").exists() else None,
        "audio": str(examples_dir / "cantonese_16k.wav") if (examples_dir / "cantonese_16k.wav").exists() else None,
    }


def clean_old_outputs(keep_recent: int = 10) -> None:
    """
    清理旧的输出文件，只保留最近的 N 个

    Args:
        keep_recent: 保留最近的文件数量
    """
    if not OUTPUT_DIR.exists():
        return

    # 获取所有输出文件并按修改时间排序
    output_files = sorted(
        OUTPUT_DIR.glob("outputs_*.mp4"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )

    # 删除旧文件
    for old_file in output_files[keep_recent:]:
        try:
            old_file.unlink()
            logger.info(f"删除旧文件: {old_file.name}")
        except Exception as e:
            logger.error(f"删除文件失败 {old_file}: {e}")


# 初始化时确保目录存在
ensure_directories()
