from typing import List, Dict, Any, Optional, Callable
import asyncio
from openai import AsyncOpenAI
from openai.types.beta.threads import ThreadMessage

from app.core.config import settings
from app.tools.tool_registry import ToolRegistry


class OpenAIService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.tool_registry = ToolRegistry()

    async def create_assistant(self, tenant_id: int, instructions: str) -> str:
        tools = self.tool_registry.get_tool_definitions()
        
        assistant = await self.client.beta.assistants.create(
            name=f"Chatbot Assistant - Tenant {tenant_id}",
            instructions=instructions,
            model="gpt-4-turbo-preview",
            tools=tools,
        )
        
        return assistant.id

    async def create_thread(self) -> str:
        thread = await self.client.beta.threads.create()
        return thread.id

    async def add_message(self, thread_id: str, content: str, role: str = "user") -> None:
        await self.client.beta.threads.messages.create(
            thread_id=thread_id,
            role=role,
            content=content,
        )

    async def run_assistant(
        self,
        thread_id: str,
        assistant_id: str,
        tool_callbacks: Optional[Dict[str, Callable]] = None,
    ) -> Dict[str, Any]:
        run = await self.client.beta.threads.runs.create(
            thread_id=thread_id,
            assistant_id=assistant_id,
        )

        while run.status in ["queued", "in_progress", "requires_action"]:
            if run.status == "requires_action":
                tool_outputs = []
                for tool_call in run.required_action.submit_tool_outputs.tool_calls:
                    function_name = tool_call.function.name
                    function_args = tool_call.function.arguments
                    
                    if tool_callbacks and function_name in tool_callbacks:
                        result = await tool_callbacks[function_name](function_args)
                    else:
                        result = await self.tool_registry.execute_tool(function_name, function_args)
                    
                    tool_outputs.append({
                        "tool_call_id": tool_call.id,
                        "output": str(result),
                    })
                
                run = await self.client.beta.threads.runs.submit_tool_outputs(
                    thread_id=thread_id,
                    run_id=run.id,
                    tool_outputs=tool_outputs,
                )
            else:
                await asyncio.sleep(0.5)
                run = await self.client.beta.threads.runs.retrieve(
                    thread_id=thread_id,
                    run_id=run.id,
                )

        if run.status == "completed":
            messages = await self.client.beta.threads.messages.list(thread_id=thread_id)
            last_message = messages.data[0]
            return {
                "status": "completed",
                "message": last_message.content[0].text.value if last_message.content else "",
            }
        
        return {
            "status": run.status,
            "message": f"Run status: {run.status}",
        }

    async def get_messages(self, thread_id: str) -> List[ThreadMessage]:
        messages = await self.client.beta.threads.messages.list(thread_id=thread_id)
        return messages.data

