from fastapi import APIRouter, Depends, Request, HTTPException, Header, Form
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Dict, Any
import json

from app.core.database import get_db
from app.models.schemas import TwilioWebhookResponse
from app.services.twilio_service import TwilioService
from app.services.openai_service import OpenAIService
from app.services.tenant_service import TenantService
from app.services.conversation_service import ConversationService
from app.utils.context_manager import RequestContext
from app.tools.tool_registry import ToolRegistry

router = APIRouter()
twilio_service = TwilioService()
openai_service = OpenAIService()
tool_registry = ToolRegistry()


@router.post("/twilio", response_model=TwilioWebhookResponse)
async def twilio_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
    x_twilio_signature: Optional[str] = Header(None),
    From: str = Form(...),
    Body: str = Form(...),
    MessageSid: str = Form(...),
    AccountSid: str = Form(...),
    To: str = Form(...),
):
    try:
        if x_twilio_signature:
            url = str(request.url)
            params = await request.form()
            params_dict = dict(params)
            if not twilio_service.validate_webhook(x_twilio_signature, url, params_dict):
                raise HTTPException(status_code=403, detail="Invalid Twilio signature")
        
        phone_number = From.replace("whatsapp:", "")
        message_body = Body
        
        context = await RequestContext.create_from_phone(db, phone_number)
        
        tenant_config = await TenantService.get_configuration(db, context.tenant_id)
        if not tenant_config or not tenant_config.openai_assistant_id:
            return TwilioWebhookResponse(message="Service not configured. Please contact administrator.")
        
        if not context.thread_id:
            thread_id = await openai_service.create_thread()
            await ConversationService.update_thread_id(db, context.conversation_id, thread_id)
            context.thread_id = thread_id
        
        await openai_service.add_message(context.thread_id, message_body)
        
        def create_tool_callback(tool_name: str):
            async def tool_callback(arguments: str) -> Any:
                args = json.loads(arguments) if isinstance(arguments, str) else arguments
                if isinstance(args, dict):
                    args["tenant_id"] = context.tenant_id
                    args["user_id"] = context.user_id
                return await tool_registry.execute_tool(tool_name, json.dumps(args) if isinstance(args, dict) else arguments)
            return tool_callback
        
        tool_callbacks: Dict[str, callable] = {
            "get_class_schedule": create_tool_callback("get_class_schedule"),
            "get_class_availability": create_tool_callback("get_class_availability"),
            "register_to_class": create_tool_callback("register_to_class"),
            "get_business_faq": create_tool_callback("get_business_faq"),
            "get_location": create_tool_callback("get_location"),
        }
        
        result = await openai_service.run_assistant(
            context.thread_id,
            tenant_config.openai_assistant_id,
            tool_callbacks,
        )
        
        response_message = result.get("message", "I'm sorry, I couldn't process your request.")
        await twilio_service.send_whatsapp_message(phone_number, response_message)
        
        return TwilioWebhookResponse(message="OK")
    
    except Exception as e:
        return TwilioWebhookResponse(message=f"Error: {str(e)}")

