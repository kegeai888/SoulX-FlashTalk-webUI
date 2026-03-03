"""
Gradio 自定义主题
"""
import gradio as gr


def create_theme():
    """
    创建自定义 Gradio 主题

    Returns:
        gr.Theme: 自定义主题对象
    """
    # 基于 Soft 主题
    theme = gr.themes.Soft(
        primary_hue=gr.themes.colors.blue,
        secondary_hue=gr.themes.colors.purple,
        neutral_hue=gr.themes.colors.slate,
        font=[gr.themes.GoogleFont("Inter"), "sans-serif"],
    )

    # 自定义 CSS
    custom_css = """
    /* 全局容器固定宽度 */
    .gradio-container {
        width: 90% !important;
        max-width: 1800px !important;
        min-width: 1200px !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }

    /* 固定主内容区域宽度 */
    .main {
        width: 100% !important;
    }

    /* 固定 Tab 容器宽度 */
    .tabs {
        width: 100% !important;
    }

    /* 固定每个 Tab 内容宽度 */
    .tabitem {
        width: 100% !important;
    }

    /* 固定 Row 宽度 */
    .row {
        width: 100% !important;
    }

    /* 固定 Column 宽度 */
    .column {
        width: 100% !important;
    }

    /* 白色卡片风格 */
    .white-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        margin-bottom: 16px;
    }

    /* 紫蓝渐变背景 */
    .gradient-header {
        background: linear-gradient(135deg, #6B46C1 0%, #3B82F6 100%);
        padding: 32px 20px;
        border-radius: 12px;
        margin-bottom: 24px;
        text-align: center;
        color: white;
    }

    .gradient-header h1 {
        font-size: 48px;
        font-weight: 700;
        margin: 0 0 16px 0;
        color: white;
    }

    .gradient-header p {
        font-size: 14px;
        margin: 4px 0;
        opacity: 0.95;
        line-height: 1.6;
    }

    /* Tab 样式优化 */
    .tab-nav button {
        font-size: 16px;
        padding: 12px 24px;
    }

    /* 按钮样式 */
    .primary-button {
        background: linear-gradient(135deg, #6B46C1 0%, #3B82F6 100%) !important;
        color: white !important;
        border: none !important;
        font-weight: 600 !important;
    }

    /* 输入框样式 */
    .input-box {
        border-radius: 8px;
        border: 1px solid #e2e8f0;
    }

    /* 视频预览样式 */
    .video-preview {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }
    """

    # Gradio 6.x 不再支持通过 set() 设置这些属性
    # 主要通过 CSS 自定义

    return theme, custom_css


# 导出主题
FLASHTALK_THEME, CUSTOM_CSS = create_theme()
