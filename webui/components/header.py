"""
标题组件
"""
import gradio as gr


def create_header():
    """
    创建带渐变背景的标题组件

    Returns:
        gr.HTML: 标题 HTML 组件
    """
    header_html = """
    <div class="gradient-header">
        <h1>🎬 SoulX-FlashTalk</h1>
        <p>webUI二次开发 by 科哥 | 微信：312088415 公众号：科哥玩AI</p>
        <p>承诺永远开源使用 但是需要保留本人版权信息！</p>
    </div>
    """

    return gr.HTML(header_html)
