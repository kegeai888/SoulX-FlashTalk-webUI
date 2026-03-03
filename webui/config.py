"""
WebUI 配置管理模块
"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent.absolute()

# 模型路径配置
MODEL_PATHS = {
    "flashtalk": PROJECT_ROOT / "models" / "SoulX-FlashTalk-14B",
    "wav2vec": PROJECT_ROOT / "models" / "chinese-wav2vec2-base",
}

# 输出目录
OUTPUT_DIR = PROJECT_ROOT / "outputs"

# 默认端口
DEFAULT_PORT = 7860

# 推理参数配置文件路径
INFER_PARAMS_PATH = PROJECT_ROOT / "flash_talk" / "configs" / "infer_params.yaml"


def load_infer_params() -> Dict[str, Any]:
    """
    从 YAML 文件加载推理参数

    Returns:
        Dict[str, Any]: 推理参数字典
    """
    if not INFER_PARAMS_PATH.exists():
        raise FileNotFoundError(f"推理参数文件不存在: {INFER_PARAMS_PATH}")

    with open(INFER_PARAMS_PATH, 'r', encoding='utf-8') as f:
        params = yaml.safe_load(f)

    return params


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

    return MODEL_PATHS[model_name]


# 默认推理参数（从 YAML 加载）
try:
    INFER_PARAMS = load_infer_params()
except Exception as e:
    print(f"警告: 无法加载推理参数，使用默认值。错误: {e}")
    INFER_PARAMS = {
        'frame_num': 33,
        'motion_frames_num': 5,
        'tgt_fps': 25,
        'sample_rate': 16000,
        'sample_steps': 4,
        'sample_shift': 5,
        'color_correction_strength': 1.0,
        'cached_audio_duration': 8,
        'height': 768,
        'width': 448,
    }
