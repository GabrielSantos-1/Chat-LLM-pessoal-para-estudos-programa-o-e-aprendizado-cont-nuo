from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(String, index=True)   # UUID da conversa
    role = Column(String, index=True)      # "user" ou "assistant"
    
    # Text(length=None) garante suporte a respostas muito longas em alguns dialetos SQL
    content = Column(Text) 
    
    # Uso do server_default para garantir integridade do timestamp no nível do banco
    timestamp = Column(Integer, server_default=func.strftime("%s", "now"))