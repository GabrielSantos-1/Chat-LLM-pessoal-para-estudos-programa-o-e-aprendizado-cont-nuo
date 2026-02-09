# ChatLLM — Chat LLM Pessoal para Estudos e Desenvolvimento

O **ChatLLM** é um projeto de **chat com LLM para uso pessoal**, desenvolvido para funcionar **localmente** utilizando **chave de API própria**, com foco em:

- apoio à programação
- estudos técnicos contínuos
- instrução guiada (Plano C – tecnologia e segurança da informação)
- controle de versionamento e boas práticas de segurança

O projeto não tem objetivo comercial. Ele existe como **ferramenta pessoal de produtividade e aprendizado** e como **artefato sólido de portfólio**.

---

## Funcionalidades
- Interface web para chat
- Backend em **FastAPI**
- Integração com **OpenAI API** via variáveis de ambiente
- Persistência local (SQLite)
- Separação clara entre frontend e backend
- Gerenciamento seguro de segredos (`.env` ignorado pelo Git)

---

## Arquitetura
frontend (web)
↓
backend (FastAPI)
↓
LLM Provider (OpenAI)
↓
SQLite (local)


---

## Executando localmente

### Pré-requisitos
- Python 3.11+
- Ambiente virtual (venv)
- Chave de API válida (OpenAI)

### Passos
```bash
git clone https://github.com/GabrielSantos-1/chatllm.git
cd chatllm

cp .env.example .env
# edite o .env e informe sua própria API key

./start_chat.sh
Segurança
Nenhuma chave de API é versionada

Arquivo .env é ignorado pelo Git

Configuração feita exclusivamente via variáveis de ambiente

Projeto seguro para repositório público

Estrutura do Projeto
chatllm/
├── backend/
│   ├── services/
│   ├── db/
│   ├── memory/
│   └── config.py
├── frontend/
├── .env.example
├── .gitignore
├── start_chat.sh
└── README.md
Roadmap (planejado)
Docker / Docker Compose

Suporte a LLM local (Ollama)

Autenticação (JWT)

Rate limit por usuário

Logs estruturados

Exportação de conversas

Testes automatizados

Observações
Este projeto faz parte de um plano de longo prazo de estudos em tecnologia e segurança da informação, sendo evoluído continuamente conforme novos conhecimentos são adquiridos.

Autor
Gabriel Santos
GitHub: https://github.com/GabrielSantos-1
