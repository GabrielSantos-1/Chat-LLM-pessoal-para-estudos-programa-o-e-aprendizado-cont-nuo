# backend/memory/long_term.py
from __future__ import annotations

from typing import Any
from backend.db.memory import get_summary, upsert_summary
from backend.services.openai_client import chat_completion


def _format_messages_for_summary(messages: list[dict[str, Any]], max_messages: int = 16) -> str:
    """
    Converte mensagens para um formato limpo e previsível para sumarização.
    Limita a quantidade para evitar estouro de tokens.
    """
    sliced = messages[-max_messages:] if messages else []
    lines: list[str] = []

    for m in sliced:
        role = (m.get("role") or "").strip()
        content = m.get("content") or m.get("text") or ""
        content = str(content).strip()

        if not content:
            continue

        # corta conteúdo muito grande por mensagem (evita token blow-up)
        if len(content) > 1200:
            content = content[:1200] + " ...[cortado]"

        lines.append(f"{role.upper()}: {content}")

    return "\n".join(lines)


def update_chat_summary(chat_id: str, recent_messages: list[dict]) -> str:
    """
    Atualiza (upsert) o resumo do chat.
    - Não deve derrubar o /chat se falhar (summary é best-effort)
    - Mantém resumo curto e fiel
    """
    current = (get_summary(chat_id) or "").strip()
    recent_text = _format_messages_for_summary(recent_messages, max_messages=16)

    # Se não tem nada novo legível, não atualiza
    if not recent_text:
        return current

    prompt = [
        {
            "role": "system",
            "content": (
                "Você é um compressor de contexto. "
                "Gere um resumo técnico curto, fiel e útil para continuidade do projeto.\n"
                "Regras:\n"
                "- Máx 12 linhas\n"
                "- Foco: decisões, preferências, fatos estáveis, objetivos, pendências\n"
                "- Não invente nada\n"
                "- Se algo não estiver claro, não assuma\n"
            ),
        },
        {
            "role": "user",
            "content": (
                f"RESUMO_ATUAL:\n{current if current else '(vazio)'}\n\n"
                f"NOVAS_MENSAGENS:\n{recent_text}\n\n"
                "Atualize o RESUMO_ATUAL incorporando NOVAS_MENSAGENS."
            ),
        },
    ]

    try:
        new_summary = (chat_completion(prompt) or "").strip()
        # trava crescimento infinito (defensivo)
        if len(new_summary) > 2500:
            new_summary = new_summary[:2500] + " ...[cortado]"
        upsert_summary(chat_id, new_summary)
        return new_summary
    except Exception:
        # best-effort: não derruba o chat principal
        return current
