-- 1) Summary do chat (memória longa compacta)
CREATE TABLE IF NOT EXISTS chat_summaries (
  chat_id TEXT PRIMARY KEY,
  summary TEXT NOT NULL DEFAULT '',
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2) Memórias “atômicas” (itens de conhecimento)
CREATE TABLE IF NOT EXISTS memories (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  chat_id TEXT NOT NULL,
  kind TEXT NOT NULL DEFAULT 'note',  -- note | bookmark | extracted
  tags TEXT DEFAULT '',
  content TEXT NOT NULL,
  source TEXT DEFAULT '',             -- ex: "chat", "pdf:linux.pdf"
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_memories_chat ON memories(chat_id, created_at);

-- 3) Busca full-text (RAG sem embeddings)
CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts
USING fts5(content, tags, source, content='memories', content_rowid='id');

-- 4) Triggers para manter FTS sincronizado
CREATE TRIGGER IF NOT EXISTS memories_ai AFTER INSERT ON memories BEGIN
  INSERT INTO memories_fts(rowid, content, tags, source)
  VALUES (new.id, new.content, new.tags, new.source);
END;

CREATE TRIGGER IF NOT EXISTS memories_ad AFTER DELETE ON memories BEGIN
  INSERT INTO memories_fts(memories_fts, rowid, content, tags, source)
  VALUES ('delete', old.id, old.content, old.tags, old.source);
END;

CREATE TRIGGER IF NOT EXISTS memories_au AFTER UPDATE ON memories BEGIN
  INSERT INTO memories_fts(memories_fts, rowid, content, tags, source)
  VALUES ('delete', old.id, old.content, old.tags, old.source);

  INSERT INTO memories_fts(rowid, content, tags, source)
  VALUES (new.id, new.content, new.tags, new.source);
END;
