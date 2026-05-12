#!/usr/bin/env python3
"""
TeeSeek – DeepSeek V4 终端助手
用法: python teeseek.py
依赖: 纯Python标准库
"""
import os
import sys
import json
from pathlib import Path
from urllib import request, error

try:
    import readline
except ImportError:
    try:
        import pyreadline as readline
    except ImportError:
        class _FakeReadline:
            def set_history_length(self, x): pass
        readline = _FakeReadline()
# ----------------------------------------------

# ==================== 配置读取 ====================
def load_config():
    # 优先从环境变量读取
    api_key = os.getenv("DEEPSEEK_API_KEY")
    model = "deepseek-ai/DeepSeek-V4-Flash"
    base_url = "https://api.siliconflow.cn/v1/chat/completions"

    if api_key:
        return api_key, model, base_url

    # 若无环境变量，尝试读取同级目录下的配置文件
    config_path = Path(__file__).parent / "teeseek_config.json"
    if config_path.exists():
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
                api_key = cfg.get("api_key", "")
                model = cfg.get("model", "deepseek-ai/DeepSeek-V4-Flash")
                base_url = cfg.get("base_url", "https://api.siliconflow.cn/v1/chat/completions")
                if api_key:
                    return api_key, model, base_url
        except Exception as e:
            print(f"配置文件读取失败: {e}")

    # 都没找到则报错退出
    print("错误：未找到 API Key。请使用以下任意一种方式提供：")
    print("1. 设置环境变量: $env:DEEPSEEK_API_KEY='sk-xxx' (PowerShell)")
    print("2. 在同目录下创建 teeseek_config.json")
    sys.exit(1)

API_KEY, MODEL, BASE_URL = load_config()
HISTORY_FILE = Path.home() / ".teeseek_history.json"

# 固定的系统提示（全能助手）
SYSTEM_PROMPT = "你是全能的终端助手，用中文回答，条理清晰。如果需要给出代码示例，请使用 Markdown 代码块。回答中不要出现重复的指令提示。"

# ANSI 颜色
C_RESET = "\033[0m"
C_BOLD  = "\033[1m"
C_DIM   = "\033[90m"
C_USER  = "\033[94m"
C_BOT   = "\033[92m"
# =============================================

def load_history():
    """加载上一次完整的会话记录（不包括系统提示）"""
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return [msg for msg in data if msg.get("role") != "system"]
        except Exception:
            pass
    return []

def save_history(messages):
    """保存当前完整会话（系统提示除外）到文件"""
    clean_messages = [msg for msg in messages if msg["role"] in ("user", "assistant")]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(clean_messages, f, ensure_ascii=False, indent=2)

def chat_stream(messages):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": True
    }
    data = json.dumps(payload).encode("utf-8")
    req = request.Request(BASE_URL, data=data, headers=headers, method="POST")
    
    print(C_BOT + "●" + C_RESET, end=" ", flush=True)
    full = ""
    try:
        with request.urlopen(req) as resp:
            buffer = b""
            while True:
                chunk = resp.read(1)
                if not chunk:
                    break
                buffer += chunk
                if buffer.endswith(b"\n\n") or b"data: [DONE]" in buffer:
                    lines = buffer.decode("utf-8").split("\n")
                    buffer = b""
                    for line in lines:
                        if line.startswith("data: ") and line != "data: [DONE]":
                            try:
                                j = json.loads(line[6:])
                                content = j["choices"][0]["delta"].get("content", "")
                                if content:
                                    full += content
                                    sys.stdout.write(content)
                                    sys.stdout.flush()
                            except:
                                pass
        print("\n")
    except error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="ignore")
        print(f"\nHTTP 错误: {e.code} {e.reason}")
        print(f"服务器返回详情: {error_body}")
        if e.code == 401:
            print("提示：API Key 不正确或已过期，请检查配置文件或环境变量。")
        elif e.code == 402:
            print("提示：账户余额不足或权限不够，请检查账户状态。")
        return full
    except Exception as e:
        print(f"\n请求失败: {e}")
        return full
    return full

def handle_file(filepath: str):
    p = Path(filepath).expanduser()
    if not p.exists():
        return f"[错误] 文件不存在: {p}"
    try:
        content = p.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        return f"[错误] 读取失败: {e}"
    if len(content) > 20000:
        content = content[:20000] + "\n... (文件太长，已截断)"
    return f"文件内容 ({p.name}):\n{content}"

def main():
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    history = load_history()
    if history:
        messages.extend(history)
        print(f"{C_DIM}上一次对话已恢复（共 {len(history)} 条消息）{C_RESET}\n")
    else:
        print(f"{C_DIM}TeeSeek 已启动  直接输入问题即可，输入 /help 查看命令{C_RESET}\n")

    while True:
        try:
            user_input = input(f"{C_USER}❯{C_RESET} ")
        except (KeyboardInterrupt, EOFError):
            print("\n再见。")
            break

        cmd = user_input.strip().lower()

        if cmd in ("exit", "quit"):
            save_history(messages)
            print("会话已保存。再见。")
            break

        if cmd == "/help":
            print(f"""{C_BOLD}TeeSeek 命令{C_RESET}
  /file <路径>     将本地文件内容发送给模型分析
  /clear           清除上下文（同时清空会话历史）
  exit, quit       退出并保存会话
  /model           查看当前模型
  (直接输入任何问题即可开始对话)""")
            continue

        if cmd.startswith("/file "):
            filepath = user_input[6:].strip()
            file_content = handle_file(filepath)
            if file_content.startswith("[错误]"):
                print(file_content)
                continue
            messages.append({"role": "user", "content": file_content})
            answer = chat_stream(messages)
            messages.append({"role": "assistant", "content": answer})
            save_history(messages)
            continue

        if cmd == "/clear":
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            if HISTORY_FILE.exists():
                HISTORY_FILE.unlink()
            print("上下文已清除，历史记录已删除。")
            continue

        if cmd == "/model":
            print(f"当前模型: {MODEL}")
            continue

        # 正常对话
        messages.append({"role": "user", "content": user_input})
        answer = chat_stream(messages)
        messages.append({"role": "assistant", "content": answer})
        save_history(messages)

if __name__ == "__main__":
    readline.set_history_length(500)
    main()