# TeeSeek

 终端里的 DeepSeek V4 助手 | 零依赖，纯 Python，写代码去编辑器，其余全留终端。

TeeSeek 是一个**零依赖**的 Python 终端聊天工具，通过 DeepSeek 官方 API（或任何 OpenAI 兼容接口）提供流式对话、本地文件分析和会话记忆。不需要安装任何第三方库，一个脚本跑天下。

## ✨ 特性

- 🔌 **零依赖**：只用 Python 标准库（`urllib`），不装 `openai` 也能跑
- 💬 **流式输出**：打字机效果，回复逐字呈现
- 📂 **文件分析**：`/file 路径` 将任意文本文件（代码、日志、CSV 等）喂给 AI
- 🧠 **会话记忆**：退出自动保存，下次启动恢复完整对话
- 🎨 **ANSI 色彩**：简洁的终端颜色，视觉友好
- 🔄 **多服务商切换**：改配置文件即可在 DeepSeek等之间切换
- 🖥️ **跨平台**：Windows、macOS、Linux 都支持

## 🚀 快速开始

### 1. 安装 Python 3
确保系统已安装 Python 3.6+。终端输入 `python --version` 检查。

### 2. 克隆仓库
```bash
git clone https://github.com/755031772/teeseek.git
cd teeseek
```

### 创建配置文件

项目包含示例配置 `teeseek_config.example.json`，将其复制为 `teeseek_config.json` 并填入你自己的 API Key。

**macOS / Linux：**

bash

```
cp teeseek_config.example.json teeseek_config.json
```



**Windows（PowerShell）：**

powershell

```
Copy-Item teeseek_config.example.json teeseek_config.json
```



然后编辑 `teeseek_config.json`，内容如下（填入你的真实 Key 和模型）：

json

```
{
  "api_key": "sk-你的真实Key",
  "model": "deepseek-chat",
  "base_url": "https://api.deepseek.com/v1/chat/completions"
}
```



### 4. 运行

bash

```
python teeseek.py
```



看到 `❯` 提示符后，直接输入问题即可开始对话。输入 `/help` 查看所有命令。

## ⌨️ 终端命令

| 命令            | 功能                                       |
| :-------------- | :----------------------------------------- |
| 直接输入文字    | 与 AI 对话                                 |
| `/file <路径>`  | 分析本地文件（如 `/file D:/code/test.py`） |
| `/clear`        | 清除上下文并删除历史记录                   |
| `/model`        | 查看当前使用的模型                         |
| `exit` / `quit` | 退出并保存会话                             |

## 🔧 配置文件详解

TeeSeek 的所有设置集中在 `teeseek_config.json` 中，三个字段说明如下：

- **`api_key`**：你的 API 密钥，从服务商平台获取。
- **`model`**：要使用的模型名称，需与服务商支持的名称一致。
- **`base_url`**：API 端点地址，不同类型的服务商地址不同。

### 如何获取 API Key？

- **DeepSeek 官方**：访问 [platform.deepseek.com](https://platform.deepseek.com/) 注册并创建 API Key。

### 常用服务商配置

#### DeepSeek 官方

json

```
{
  "api_key": "sk-你的Key",
  "model": "deepseek-chat",
  "base_url": "https://api.deepseek.com/v1/chat/completions"
}
```



可用模型：`deepseek-chat`、`deepseek-v4-flash`、`deepseek-v4-pro`

#### 硅基流动

json

```
{
  "api_key": "sk-你的Key",
  "model": "deepseek-ai/DeepSeek-V4-Flash",
  "base_url": "https://api.siliconflow.cn/v1/chat/completions"
}
```



可用模型：`deepseek-ai/DeepSeek-V4-Flash`、`deepseek-ai/DeepSeek-V4-Pro`

修改配置文件后重新运行 `python teeseek.py` 即可切换服务商。