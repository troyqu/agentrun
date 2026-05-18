from typing import Any

import pydash
import os

from agentrun.sandbox import TemplateType
from agentrun.server import AgentRequest, AgentRunServer
from agentrun.utils.log import logger
from agentf import AgentClient

agent = AgentClient(api_key=os.getenv("DASHSCOPE_API_KEY")).agent

async def agent_result(input_text: str):
    result = await agent.run(input_text)
    print(result)
    return result

async def agent_stream(input_text: str):
    stream = await agent.run(input_text, stream=True)
    async for chunk in stream:
        print(chunk.text, end="", flush=True)
        if chunk.text:
            yield chunk.text

async def invoke_agent(request: AgentRequest):
    input: Any = {
        "messages": [{"content": m.content, "role": m.role} for m in request.messages],
    }
    input_text = input["messages"][-1]["content"]
    print(input_text)
    try:
        if request.stream:
            return agent_stream(input_text)
        else:
            result = await agent_result(input_text)
            return pydash.get(result, "text")
    except Exception as e:
        import traceback

        traceback.print_exc()
        logger.error("调用出错: %s", e)
        raise e


AgentRunServer(invoke_agent=invoke_agent).start()
"""
curl 127.0.0.1:9000/openai/v1/chat/completions -XPOST \
    -H "content-type: application/json" \
    -d '{
        "messages": [{"role": "user", "content": "写一段代码,查询现在是几点?"}], 
        "stream":true
    }'

curl 127.0.0.1:9000/ag-ui/agent -XPOST \
    -H "content-type: application/json" \
    -d '{
        "messages": [{"role": "user", "content": "写一段代码,查询现在是几点?"}]
    }'
"""
