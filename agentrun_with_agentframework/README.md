# agentrun_with_agentframework

在 AgentRun 上托管 Agent 的示例：通过 **agentrun-sdk** 暴露 OpenAI 兼容与 AG-UI 接口，内部使用 **Agent Framework** + DashScope（`qwen3.5-plus`）完成对话与流式输出。

## 运行时环境


| 项      | 说明                                       |
| ------ | ---------------------------------------- |
| Python | **3.12**（AgentRun / 函数计算线上实例与 WebIDE 一致） |
| 启动命令   | `python3 main.py` 或 `python3.12 main.py` |
| 依赖目录   | 部署包内 `python/`（`PYTHONPATH=python`）      |
| 工作目录   | 云上一般为 `/code`（即本应用根目录）                   |


本地调试请使用 **Python 3.12** 安装与运行，避免用 3.10/3.11 装出的 `python/` 与线上 ABI 不一致。

## 目录结构


| 路径                 | 说明                                                   |
| ------------------ | ---------------------------------------------------- |
| `main.py`          | 创建 `AgentRunServer`，将 HTTP 请求转发到 `agent.run` / 流式生成器 |
| `agentf.py`        | `AgentClient`：封装 `OpenAIChatClient`、内存历史、`Agent.run` |
| `requirements.txt` | 直接依赖（`agentrun-sdk[server]`、`agent-framework-`* 等）   |
| `constraints.txt`  | 传递依赖版本约束，安装时需 `-c constraints.txt`                   |
| `python/`          | `pip install -t python` 的目标目录，与云上从部署包加载依赖的方式一致       |


## 本地启动（模拟 AgentRun 运行方式）

在阿里云 AgentRun / 函数计算上，依赖打在部署包里的 `python/` 目录，启动命令为 `python3 main.py`，工作目录为 `/code`。

本地调试请用同样方式加载依赖，**不要**只依赖本机 venv 的 `site-packages`（否则容易出现「本地能跑、上传后报错」）：

```bash
cd /path/to/agentrun/agentrun_with_agentframework
rm -rf python && mkdir python
pip install -U pip

pip install -r requirements.txt -c constraints.txt -t python --no-cache-dir

# 需已配置 DashScope Key
export DASHSCOPE_API_KEY='你的Key'

# 与云上「从 python/ 加载第三方包」一致（建议 python3.12）
PYTHONPATH=python python3.12 main.py
```

服务默认监听 `http://0.0.0.0:9000`。另开终端可验证：

```bash
# 非流式（OpenAI 兼容）
curl 127.0.0.1:9000/openai/v1/chat/completions -XPOST \
  -H "content-type: application/json" \
  -d '{"messages": [{"role": "user", "content": "讲一个故事"}]}'

# 流式
curl 127.0.0.1:9000/openai/v1/chat/completions -XPOST \
  -H "content-type: application/json" \
  -d '{"messages": [{"role": "user", "content": "讲一个故事"}], "stream": true}'

# AG-UI
curl 127.0.0.1:9000/ag-ui/agent -XPOST \
  -H "content-type: application/json" \
  -d '{"messages": [{"role": "user", "content": "写一段代码,查询现在是几点?"}]}'
```

说明：

- `PYTHONPATH=python`：让解释器优先从本目录下的 `python/` 导入 `agentrun-sdk`、`agent-framework` 等，与打包上传后的布局一致。
- 云上运行时一般为 **Python 3.12**；在 WebIDE 里调试时同样可用 `PYTHONPATH=python python3.12 main.py`（或 `python3 main.py`，视环境 `python3` 是否指向 3.12 而定）。

仅调试 Agent Framework（不启 HTTP 服务）时，可在本目录执行：

```bash
PYTHONPATH=python python3.12 agentf.py
```

---

## 将依赖安装到 `python/`

本目录包含：

- `requirements.txt`：直接依赖（SDK、agent-framework 等）
- `constraints.txt`：约束传递依赖版本（如 `cryptography` / `pyopenssl` / `urllib3` / `alibabacloud-credentials`），避免 pip 解析出互相冲突的旧版网关包

安装时**务必**带上 `-c constraints.txt`。

更新依赖前请先清理旧目录，避免残留错误平台的 `.so` 或旧版本文件：

```bash
rm -rf python && mkdir python
```

### 方式一：在 Mac 上用 pip 拉 Linux 轮子

适用于在 macOS 上打包 zip 上传。须指定 **manylinux** 与 **Python 3.12**，否则会装入 Darwin 轮子，部署后出现 `invalid ELF header`。

```bash
cd /path/to/agentrun/agentrun_with_agentframework
pip install -U pip

pip install -r requirements.txt -c constraints.txt -t python \
  --platform manylinux2014_x86_64 \
  --python-version 3.12 \
  --implementation cp \
  --abi cp312 \
  --only-binary=:all: \
  --no-cache-dir
```

若函数实例为 **ARM（aarch64）** Linux，将 `--platform` 改为 `manylinux2014_aarch64`。

安装完成后将**本目录**（含 `python/`、`main.py`、`agentf.py` 等）打成 zip 上传；本地验证使用 `PYTHONPATH=python python3.12 main.py`。

### 方式二：在 AgentRun WebIDE 终端安装

在 AgentRun 提供的 **WebIDE 终端**中，运行环境已是 **Linux**，与线上实例一致。可直接把依赖装进当前项目下的 `python/`，无需 `--platform` 交叉编译。

在终端进入代码目录（一般为 `/code`，即本应用根目录）：

```bash
cd /code
rm -rf python && mkdir python
pip install -U pip

pip install -r requirements.txt -c constraints.txt -t python --no-cache-dir
```

说明：

- `-t python`：所有包装入当前项目的 `python/`，与 AgentRun 从部署包加载依赖的方式一致。
- 安装完成后可在同一终端用 `PYTHONPATH=python python3.12 main.py` 启动服务，并用 `curl 127.0.0.1:9000/...` 验证。
- 若通过 zip 发布：在 WebIDE 中更新 `python/` 后，需**重新打包并上传**包含新依赖的代码包，外部触发才会用到更新后的依赖；仅在本机终端 `pip install` 不会自动同步到你本地上传的旧 zip。

若 pip 末尾仍提示部分包的 **dependency conflicts**，可先以能否 `PYTHONPATH=python python3.12 main.py` 正常启动为准；若启动失败，检查 `constraints.txt` 是否已参与安装（`-c constraints.txt`）。