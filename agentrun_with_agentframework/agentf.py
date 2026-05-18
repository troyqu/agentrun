import asyncio
import os
from typing import Optional

from agent_framework import Agent, InMemoryHistoryProvider
from agent_framework_openai import OpenAIChatClient


class AgentClient:

    def __init__(
        self,
        name: str = "chatbot",
        model_id: str = "qwen3.5-plus",
        instructions: str = "You are a helpful assistant. Keep replies concise.",
        api_key: Optional[str] = None,
    ):

        self.model_id = model_id
        self.name = name
        self.instructions = instructions
        self.api_key = api_key

        chat_client = OpenAIChatClient(
            model=self.model_id,
            api_key=self.api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        )

        self.agent: Agent = chat_client.as_agent(
            name=self.name,
            instructions=self.instructions,
            context_providers=[
                InMemoryHistoryProvider("memory", load_messages=True),
            ],
        )


async def agent_run() -> None:
    agent = AgentClient(api_key=os.getenv("DASHSCOPE_API_KEY")).agent
    result = await agent.run("讲一个故事")
    print(result)


def agent_stream_run():
    """返回异步生成器；消费方用 async for（与 main 里 invoke_agent 流式分支一致）。"""
    agent = AgentClient(api_key=os.getenv("DASHSCOPE_API_KEY")).agent
    input_text = "讲一个故事"

    async def stream_generator():
        stream = agent.run(input_text, stream=True)
        async for update in stream:
            yield update

    return stream_generator()


async def start() -> None:
    await agent_run()


async def _demo_stream() -> None:
    async for chunk in agent_stream_run():
        print(chunk.text, end="", flush=True)
    print()


if __name__ == "__main__":
    # asyncio.run(start())
    asyncio.run(_demo_stream())
