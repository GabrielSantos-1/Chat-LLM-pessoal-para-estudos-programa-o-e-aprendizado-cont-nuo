from typing import List, TypedDict, Union, Optional, Dict, Any
from openai import OpenAI, RateLimitError, AuthenticationError, APIStatusError
from backend.config import OPENAI_API_KEY, MODEL_DEFAULT, OPENAI_PROJECT_ID

if not OPENAI_API_KEY:
    raise RuntimeError("❌ FALHA CRÍTICA: OPENAI_API_KEY não definida.")

client = OpenAI(api_key=OPENAI_API_KEY, project=OPENAI_PROJECT_ID)

class ChatMessage(TypedDict):
    role: str 
    content: Union[str, List[Dict[str, Any]]]

def chat_completion(
    messages: List[ChatMessage],
    model: str = MODEL_DEFAULT,
    temperature: float = 0.2,
    max_tokens: int = 1200,
    image_base64: Optional[str] = None
) -> str:
    """
    Processa a conclusão do chat com suporte a visão e compatibilidade 
    entre modelos legados (GPT-4) e modelos de raciocínio (o1/GPT-5).
    """
    formatted_messages = []
    
    # Identifica se é um modelo de raciocínio (o1, o3, etc)
    is_reasoning_model = model.startswith("o1") or "o1-" in model or "gpt-5" in model

    for i, m in enumerate(messages):
        role = m["role"]
        content = m.get("content", "")

        if isinstance(content, list):
            text_payload = next((item["text"] for item in content if item["type"] == "text"), "")
        else:
            text_payload = str(content)

        if role == "user" and i == len(messages) - 1 and image_base64:
            content_list = [
                {"type": "text", "text": text_payload or "Analise esta imagem."},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}}
            ]
            formatted_messages.append({"role": role, "content": content_list})
        else:
            formatted_messages.append({"role": role, "content": text_payload.strip()})

    # Preparação dos argumentos da API
    api_args = {
        "model": model,
        "messages": formatted_messages,
    }

    # AJUSTE TÉCNICO PARA MODELOS O1 / REASONING
    if is_reasoning_model:
        # Modelos o1 não aceitam temperature != 1 nem max_tokens
        api_args["max_completion_tokens"] = max_tokens
        # temperature é ignorada ou deve ser 1 nesses modelos
    else:
        api_args["max_tokens"] = max_tokens
        api_args["temperature"] = temperature

    try:
        response = client.chat.completions.create(**api_args)
        return response.choices[0].message.content or ""

    except Exception as e:
        return f"❌ Erro: {str(e)}"