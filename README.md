# agentrun

基于 [阿里云 AgentRun](https://help.aliyun.com/zh/functioncompute/fc/agentrun) 的 Agent 部署示例仓库。每个子目录是一套可独立打包、部署的应用；具体实现与依赖说明见该子目录下的 `README.md`。

## 部署说明

向 AgentRun / 函数计算上传代码包时：

1. **进入你要部署的子目录**（仓库根下的 `./agentrun/*` 之一，例如 `./agentrun_with_agentframework/`）。
2. 以**该子目录为 zip 根**打包（须包含 `main.py`、`python/` 等，布局与云上 `/code` 一致）。
3. **不要**仅上传仓库根目录（根目录下没有 `main.py`，也无法直接运行）。

新增其他 `./agentrun/*` 子目录时，同样在对应目录内完成依赖安装与打包，互不影响。

## 仓库结构

```
agentrun/                          # 仓库根（本 README）
├── agentrun_with_agentframework/  # ./agentrun/* — 每个此类子目录 = 一套可部署应用
│   ├── main.py
│   ├── requirements.txt
│   ├── constraints.txt
│   ├── python/
│   └── README.md
└── …                              # 后续可继续增加同级子目录
```

上式中的 `./agentrun/*` 表示**仓库根下各套应用目录**（通配 `*`，非嵌套的 `agentrun/` 文件夹）。

当前子目录：

| 子目录 | 说明 |
|--------|------|
| [`agentrun_with_agentframework/`](./agentrun_with_agentframework/) | AgentRun + [Agent Framework](https://github.com/microsoft/agent-framework)，DashScope OpenAI 兼容 API |

## 快速开始

在**目标子目录**下执行（将路径换成你要部署的 `./agentrun/*` 目录名）：

```bash
cd agentrun_with_agentframework   # 示例：换成实际子目录名

export DASHSCOPE_API_KEY='你的Key'

PYTHONPATH=python python main.py
```

服务默认监听 `http://0.0.0.0:9000`。依赖安装（Mac 交叉编译 Linux 轮子、WebIDE 安装）、OpenAI / AG-UI 接口验证等，请阅读对应子目录的 README，例如：

- [agentrun_with_agentframework/README.md](./agentrun_with_agentframework/README.md)
