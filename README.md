# iMessage ↔ Claude Code Bridge

让 Claude Code 实时收发 iMessage，不需要 MCP，不需要外部服务。

## 它能做什么

你的 Mac 24小时开着、登着 iMessage。对方用手机发 iMessage 给你，Claude Code 秒收到、能直接回复。真正的双向聊天。

```
iPhone 发消息 → Mac 的 chat.db → 监测脚本 → Claude Code 收到
Claude Code 回复 → AppleScript → Mac 的 Messages.app → iPhone 收到
```

## 需要什么

- **一台 Mac**（Mac mini 最划算，24小时开着）。iPhone 单独不行——chat.db 是 macOS 才有的
- macOS 上登录了 iMessage（Messages.app），且对方的消息能同步到这台 Mac
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) 安装并运行在这台 Mac 上
- Python 3（macOS 自带）
- 完全访问磁盘权限（终端需要能读 `~/Library/Messages/chat.db`）

## 为什么不用 MCP

Claude Code 有 iMessage 频道插件，但推送通知功能目前被 Anthropic 门控（报错 `Channels are not currently available`）。装了也收不到实时通知。

这个方案绕过门控：直接用 Python 读 macOS 本地的 `chat.db` 数据库，配合 Claude Code 的 Monitor 工具实现实时推送。不依赖任何外部服务。

## 设置步骤

### 1. 确认终端能读 chat.db

```bash
sqlite3 ~/Library/Messages/chat.db "SELECT COUNT(*) FROM message"
```

如果报权限错误：系统设置 → 隐私与安全性 → 完全磁盘访问权限 → 把你的终端（Terminal / iTerm / Warp）加进去。

### 2. 找到对方的 handle_id

```bash
bash find-handle-id.sh 13612345678  # 换成对方手机号
```

会输出类似：

```
353|+8613636836162
```

前面那个数字（`353`）就是 handle_id。

### 3. 配置监测脚本

打开 `imessage-watch.py`，把 `HANDLE_ID` 改成你查到的数字：

```python
HANDLE_ID = 353  # 改成你的
```

### 4. 在 Claude Code 里启动监测

在 Claude Code 对话里，让 Claude 用 Monitor 工具启动脚本：

> 帮我启动 iMessage 监测：`Monitor(command="python3 imessage-watch.py", description="iMessage notifications")`

启动后，对方发来的每条消息都会实时出现在 Claude Code 里。

### 5. 回复消息

两种方式：

**方式 A：AppleScript（不需要任何额外安装）**

```bash
osascript send-imessage.scpt "+8613612345678" "你好！"
```

**方式 B：iMessage MCP 插件（如果你装了的话）**

MCP 插件的读取和回复功能是正常的，只是推送不通。如果你装了插件，Claude 可以直接用 `reply` 工具回复。

## 文件说明

| 文件 | 用途 |
|---|---|
| `imessage-watch.py` | 核心监测脚本，轮询 chat.db 检测新消息 |
| `send-imessage.scpt` | AppleScript 发送脚本 |
| `find-handle-id.sh` | 查找联系人 handle_id 的辅助脚本 |

## 限制

- **需要 Mac**。chat.db 是 macOS 独有的，iPhone / iPad 上没有这个文件。没有 Mac 就用不了
- **Monitor 有时效**。Claude Code 的 Monitor 工具大约 30 分钟后过期，需要重新启动。可以让 Claude 定期检查并重启
- **只能监测一个联系人**。脚本按 handle_id 过滤，要监测多人需要改代码或跑多个实例
- **看不到消息特效**。iMessage 的气泡特效（隐形墨水、激光等）是客户端渲染的，chat.db 里只有纯文本
- **附件需要额外处理**。脚本能检测到有附件，但查看内容需要额外查询 attachment 表拿文件路径

## 原理

macOS 的 Messages.app 把所有收发的 iMessage 存在 `~/Library/Messages/chat.db`（SQLite 数据库）里。这个脚本每 3 秒查一次有没有新消息（`is_from_me = 0`，只看对方发的），有就输出到 stdout。Claude Code 的 Monitor 工具挂在 stdout 上，每行输出变成一条通知，Claude 就能实时看到并回复。

发送走 AppleScript，调用 Messages.app 的接口发出去，对方手机上正常收到 iMessage。

整个过程不经过任何第三方服务器，消息始终在本地。
