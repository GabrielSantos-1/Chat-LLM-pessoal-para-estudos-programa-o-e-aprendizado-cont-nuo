from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Any
import uuid

from backend.services.openai_client import chat_completion
from backend.memory.short_term import get_recent_messages
from backend.prompt.loader import load_prompt
from backend.db.messages import (
    save_message,
    get_all_messages_by_chat_id,
    get_unique_chats,
    count_messages,
)

from backend.db.memory import (
    get_summary,
    search_memories,
    add_memory,
)

from backend.memory.long_term import update_chat_summary

app = FastAPI(title="ChatLLM Multimodal API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ====== MODELS ======

class ChatRequest(BaseModel):
    chat_id: Optional[str] = None
    message: Optional[str] = Field(default="")
    image_base64: Optional[str] = None

class BookmarkRequest(BaseModel):
    chat_id: str
    content: str
    tags: Optional[str] = ""


# ====== HELPERS ======

def _fts_safe_query(text: str) -> str:
    """
    Evita quebra do FTS5 com caracteres especiais.
    Estratégia simples e segura: quebra em tokens e junta com AND.
    """
    if not text:
        return ""
    # mantém só tokens "simples"; se sobrar vazio, retorna ""
    tokens = []
    for raw in text.strip().split():
        t = raw.strip().strip('"').strip("'")
        # remove chars que costumam quebrar FTS MATCH
        for ch in [":", ";", ",", ".", "(", ")", "[", "]", "{", "}", "\\", "/", "|"]:
            t = t.replace(ch, "")
        if t:
            tokens.append(t)
    return " AND ".join(tokens) if tokens else ""


# ====== HISTÓRICO ======

@app.get("/chats")
async def list_chats():
    try:
        chats = get_unique_chats()
        return {"chats": chats}
    except Exception as e:
        print(f"❌ Erro ao listar chats: {e}")
        raise HTTPException(status_code=500, detail="Erro ao acessar histórico")

@app.get("/chat/{chat_id}")
async def get_chat(chat_id: str):
    try:
        messages_db = get_all_messages_by_chat_id(chat_id)
        history = [{"role": m.role, "text": m.content} for m in messages_db]
        return {"chat_id": chat_id, "messages": history}
    except Exception as e:
        print(f"❌ Erro ao recuperar chat {chat_id}: {e}")
        raise HTTPException(status_code=500, detail="Erro ao carregar conversa")


# ====== BOOKMARK (memória explícita) ======

@app.post("/bookmark")
async def bookmark(req: BookmarkRequest):
    try:
        if not req.content.strip():
            raise HTTPException(status_code=400, detail="Conteúdo vazio.")

        mem_id = add_memory(
            chat_id=req.chat_id,
            content=req.content.strip(),
            kind="bookmark",
            tags=(req.tags or "").strip(),
            source="chat",
        )
        return {"ok": True, "memory_id": mem_id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao salvar bookmark: {str(e)}")


# ====== ENDPOINT PRINCIPAL ======

@app.post("/chat")
async def chat(req: ChatRequest):
    chat_id = req.chat_id or str(uuid.uuid4())

    if not (req.message and req.message.strip()) and not req.image_base64:
        raise HTTPException(status_code=400, detail="Entrada vazia.")

    try:
        # 1) Salva entrada do usuário
        user_text = (req.message or "").strip()
        save_message(chat_id, "user", user_text if user_text else "(Imagem enviada)")

        # 2) Contexto base
        system_prompt = load_prompt("backend/prompt/system_prompt.txt")
        user_instructions = load_prompt("backend/prompt/user_instructions.txt")
        short_memory = get_recent_messages(chat_id)

        messages: List[Any] = [
            {"role": "system", "content": system_prompt},
            {"role": "system", "content": user_instructions},
        ]
        messages.extend(short_memory)

        # 3) Memória longa (resumo)
        summary = get_summary(chat_id)
        if summary:
            messages.append({
                "role": "system",
                "content": f"Memória longa do chat (resumo acumulado):\n{summary}"
            })

        # 4) Recuperação (RAG leve) via FTS5
        recovered = []
        if user_text:
            q = _fts_safe_query(user_text)
            if q:
                try:
                    recovered = search_memories(chat_id, q, limit=5)
                except Exception as e:
                    # não quebra o chat se FTS der ruim
                    print(f"⚠️ FTS search falhou (ignorando): {e}")

        if recovered:
            mem_text = "\n".join([f"- {m['content']}" for m in recovered])
            messages.append({
                "role": "system",
                "content": f"Conhecimentos relevantes recuperados do seu histórico:\n{mem_text}"
            })

        # 5) Chamada ao modelo
        response_text = chat_completion(messages=messages, image_base64=req.image_base64)

        # 6) Salva resposta
        save_message(chat_id, "assistant", response_text)

        # 7) Atualiza resumo (memória longa) a cada N mensagens
        # (N=8 é um bom começo: não custa caro e mantém o resumo vivo)
        try:
            total = count_messages(chat_id)
            if total % 8 == 0:
                update_chat_summary(chat_id)
        except Exception as e:
            print(f"⚠️ update_chat_summary falhou (ignorando): {e}")

        return {"chat_id": chat_id, "response": response_text}

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ [CRITICAL ERROR]: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
