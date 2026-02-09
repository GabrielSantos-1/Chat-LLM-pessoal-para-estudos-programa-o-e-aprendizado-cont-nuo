#!/bin/bash

# =================================================================
# Script de Inicialização ChatLLM - Versão Robusta (Plano C)
# =================================================================

# Definição de caminhos absolutos para evitar erros de diretório
PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
VENV="$PROJECT_ROOT/.venv"
BACKEND_PORT=8001
FRONTEND_PORT=5500

# Cores para feedback visual no terminal
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # Sem cor

echo -e "${GREEN}>>> Iniciando ChatLLM...${NC}"

# 1. Verificação e Ativação do Virtualenv
if [ -f "$VENV/bin/activate" ]; then
    source "$VENV/bin/activate"
    echo -e "[1/4] Virtualenv ativado com sucesso."
else
    echo -e "${RED}[ERRO] Virtualenv não encontrada em $VENV. Crie-a com 'python3 -m venv .venv'.${NC}"
    exit 1
fi

# 2. Limpeza de Portas Ocupadas (Evita erro de porta já em uso)
echo -e "[2/4] Verificando portas..."
fuser -k $BACKEND_PORT/tcp 2>/dev/null
fuser -k $FRONTEND_PORT/tcp 2>/dev/null

# 3. Inicialização do Backend FastAPI
echo -e "[3/4] Subindo Backend em http://127.0.0.1:$BACKEND_PORT..."
# PYTHONPATH garante que os módulos internos sejam encontrados corretamente
export PYTHONPATH=$PROJECT_ROOT
uvicorn backend.main:app --host 127.0.0.1 --port $BACKEND_PORT --log-level info &
UVICORN_PID=$!

# Aguarda o backend estar pronto
sleep 3

# Teste de integridade do Backend (usando rota de documentação para evitar 405)
CHECK_HTTP=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:$BACKEND_PORT/docs)
if [ "$CHECK_HTTP" != "200" ]; then
    echo -e "${RED}[ERRO CRÍTICO] Backend não respondeu (Status $CHECK_HTTP). Verifique as dependências (pip install).${NC}"
    kill $UVICORN_PID
    exit 1
fi

# 4. Inicialização do Frontend
echo -e "[4/4] Subindo Frontend em http://127.0.0.1:$FRONTEND_PORT..."
cd "$PROJECT_ROOT/frontend"
python3 -m http.server $FRONTEND_PORT > /dev/null 2>&1 &
FRONTEND_PID=$!

# Interface final
echo -e "${GREEN}>>> Sistema Online!${NC}"
echo -e "Navegador abrindo em: http://127.0.0.1:$FRONTEND_PORT"
xdg-open "http://127.0.0.1:$FRONTEND_PORT" 2>/dev/null

# Sistema de encerramento seguro (Trap)
cleanup() {
    echo -e "\n${RED}Encerrando servidores...${NC}"
    kill $UVICORN_PID $FRONTEND_PID 2>/dev/null
    exit 0
}

trap cleanup SIGINT

echo "Pressione CTRL+C para parar."
wait



# chmod +x start_chat.sh

#./start_chat.sh
