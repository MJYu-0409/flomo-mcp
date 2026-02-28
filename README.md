# flomo MCP Server

让 Claude Desktop、Cursor 等支持 MCP 协议的 AI 客户端，直接把对话内容写入 flomo 笔记。

目前支持 MCP 的主流客户端有：

  Claude Desktop
  Cursor
  Cline（VSCode 插件）
  Continue
  Zed

## 功能

| 工具 | 说明 |
|------|------|
| `create_memo` | 直接写入一条笔记 |
| `create_memo_with_tags` | 写入笔记并附加标签 |
| `summarize_and_save` | 整理对话内容后写入 flomo |
| `test_flomo_connection` | 测试 flomo 连接是否正常 |

## 快速开始

### 1. 获取 flomo webhook URL

登录 flomo → 右上角头像 → [API](https://flomoapp.com/mine?source=incoming_webhook) → 复制 webhook URL。

格式类似：`https://flomoapp.com/iwh/Mxxxxxx/xxxxxxxxxx/`

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

可在虚拟环境里进行的。

### 3. 配置 Claude Desktop

打开 Claude Desktop 配置文件：
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`

添加以下内容（把路径和 URL 替换成你自己的）：

```json
{
  "mcpServers": {
    "flomo": {
      "command": "D:\\flomo-mcp\\venv\\Scripts\\python.exe",
      "args": [
        "D:\\flomo-mcp\\server.py"
      ],
      "env": {
        "FLOMO_API_URL": "https://flomoapp.com/iwh/Mxxxxxx/xxxxxxxxxx/"
      }
    }
  }
}
```

*注意：如用虚拟环境，“python”需要替换为虚拟环境路径下的python；路径需要"\\",否则识别出错。

### 4. 配置 Cursor

在 `~/.cursor/mcp.json` 添加同样的配置即可。

### 5. 重启客户端，开始使用

在对话中直接说：
- "把这段内容保存到 flomo"
- "帮我总结以上对话并写入 flomo，标签加上 AI 和学习笔记"
- "把刚才讨论的要点记录到 flomo"

## 使用示例

```
用户：我们刚才讨论了 RAG 的检索优化策略，帮我整理要点保存到 flomo，标签加 RAG 和技术笔记

Claude：好的，我来整理并保存...
[调用 summarize_and_save 工具]
✅ 已成功写入 flomo！
```

## 注意事项

- flomo webhook URL 是你的私人地址，不要泄露给他人
- 使用 webhook API 需要 flomo PRO 会员权限
