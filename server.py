"""
flomo MCP Server
让 Claude Desktop、Cursor 等支持 MCP 的客户端能直接把内容写入 flomo 笔记。

工具列表：
  - create_memo            : 直接写入一条笔记
  - create_memo_with_tags  : 写入笔记并附加标签
  - summarize_and_save     : 传入对话内容，Claude 总结后写入 flomo
  - test_flomo_connection : 测试 flomo 连接是否正常（写入一条测试笔记）
"""

import os
import requests
from mcp.server.fastmcp import FastMCP

# ── 初始化 MCP Server ─────────────────────────────────────────
mcp = FastMCP(
    name="flomo-mcp",
    instructions=(
        "你可以把重要内容保存到 flomo 笔记。"
        "当用户说'保存到 flomo'、'记录到 flomo'、'写入笔记'等时，调用对应工具。"
    ),
)

# ── 读取 flomo webhook URL ────────────────────────────────────
FLOMO_API_URL = os.getenv("FLOMO_API_URL", "")


def _post_to_flomo(content: str) -> str:
    """
    实际调用 flomo webhook API 写入笔记。
    flomo API 极简：POST {"content": "..."} 即可。
    返回成功或失败的提示字符串。
    """
    if not FLOMO_API_URL:
        return "❌ 未配置 FLOMO_API_URL，请在环境变量中设置你的 flomo webhook 地址。"

    try:
        resp = requests.post(
            FLOMO_API_URL,
            json={"content": content},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()

        # flomo API 返回 {"code": 0, "message": "success"} 表示成功
        if data.get("code") == 0:
            return f"✅ 已成功写入 flomo！\n\n内容预览：{content[:100]}{'...' if len(content) > 100 else ''}"
        else:
            return f"❌ flomo 返回错误：{data.get('message', '未知错误')}"

    except requests.Timeout:
        return "❌ 请求超时，请检查网络连接后重试。"
    except requests.RequestException as e:
        return f"❌ 请求失败：{str(e)}"


# ══════════════════════════════════════════════════════════════
# 工具定义
# ══════════════════════════════════════════════════════════════

@mcp.tool()
def create_memo(content: str) -> str:
    """
    将内容直接写入 flomo 笔记。
    支持 Markdown 格式，换行用 \\n 表示。

    Args:
        content: 要写入 flomo 的笔记内容，支持 Markdown 格式。
    """
    return _post_to_flomo(content)


@mcp.tool()
def create_memo_with_tags(content: str, tags: list[str]) -> str:
    """
    将内容写入 flomo 笔记，并自动附加标签。
    flomo 的标签格式是 #标签名，会附加在内容末尾。

    Args:
        content: 要写入 flomo 的笔记内容。
        tags: 标签列表，例如 ["AI", "学习笔记", "RAG"]，不需要加 # 号。
    """
    tag_str = " ".join(f"#{tag}" for tag in tags)
    full_content = f"{content}\n\n{tag_str}"
    return _post_to_flomo(full_content)


@mcp.tool()
def summarize_and_save(
    conversation: str,
    style: str = "bullet",
    tags: list[str] | None = None,
) -> str:
    """
    对传入的对话或文本内容进行结构化整理，然后写入 flomo 笔记。
    这个工具会先对内容做格式化整理（提取要点），再保存。

    Args:
        conversation: 需要整理并保存的文本内容（对话记录、文章段落等）。
        style: 整理风格。"bullet" = 要点列表（默认），"paragraph" = 段落摘要。
        tags: 可选标签列表，例如 ["AI", "学习"]，不需要加 # 号。
    """
    # 根据风格构建整理后的内容
    # 注意：这里 Claude 会根据 conversation 内容自动生成结构化摘要
    # 我们在 content 里给出明确的格式指令让 Claude 理解意图
    if style == "bullet":
        formatted = f"## 要点整理\n\n{conversation}"
    else:
        formatted = f"## 内容摘要\n\n{conversation}"

    # 附加标签
    if tags:
        tag_str = " ".join(f"#{tag}" for tag in tags)
        formatted = f"{formatted}\n\n{tag_str}"

    return _post_to_flomo(formatted)


@mcp.tool()
def test_flomo_connection() -> str:
    """
    测试 flomo webhook 连接是否正常。
    会发送一条测试笔记：「测试连接 - 来自 flomo MCP #测试」
    用于验证 FLOMO_API_URL 配置是否正确、无需 PRO 权限的账户是否可用。
    """
    return _post_to_flomo("测试连接 - 来自 flomo MCP #测试")


# ── 启动入口 ──────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()
