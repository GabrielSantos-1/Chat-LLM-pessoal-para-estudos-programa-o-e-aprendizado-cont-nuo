import os
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path

# Carrega as mesmas configurações do seu sistema
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
# Usaremos gpt-4o pois gpt-5o não existe e gpt-4o-mini deu erro 403
MODEL = "gpt-4o"  # Ajuste para um modelo que você tem acesso e suporta visão

def test_connection():
    print(f"--- Iniciando Teste Técnico (Modelo: {MODEL}) ---")
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "user", "content": "Teste de conexão. Responda apenas 'OK'."}
            ],
            max_tokens=10
        )
        print(f"✅ Conexão Texto: {response.choices[0].message.content}")
        
        # Teste de Visão (Multimodal)
        print("--- Testando Capacidade de Visão ---")
        vision_response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "O que você vê?"},
                        {
                            "type": "image_url",
                            "image_url": {"url": "https://upload.wikimedia.org/wikipedia/commons/d/d7/Logo_OpenAI.png"}
                        }
                    ]
                }
            ],
            max_tokens=50
        )
        print(f"✅ Conexão Visão: {vision_response.choices[0].message.content}")
        print("\nSISTEMA PRONTO: Sua chave e modelo estão operacionais.")

    except Exception as e:
        print(f"\n❌ FALHA CRÍTICA NO TESTE:")
        print(f"Detalhe do Erro: {str(e)}")
        print("\nAÇÕES SUGERIDAS:")
        print("1. Verifique se há créditos na conta OpenAI.")
        print("2. Confirme se a chave no .env não possui aspas ou espaços.")
        print(f"3. O erro 403 anterior indica que '{MODEL}' pode não estar liberado para você.")

if __name__ == "__main__":
    test_connection()