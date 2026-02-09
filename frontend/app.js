// ==========================================
// Gerenciamento de Estado - Plano C
// ==========================================
let chatId = localStorage.getItem("chatId");
chatId = (chatId && chatId !== "null") ? chatId : null;

let messages = [];
let chatHistory = []; 

try {
  messages = JSON.parse(localStorage.getItem("messages")) || [];
} catch (e) {
  console.error("Falha na recuperação do cache local:", e);
}

// Seletores de Interface
const chatBox = document.getElementById("chat");
const input = document.getElementById("msg");
const imagePreview = document.getElementById("image-preview");
const previewImg = document.getElementById("preview-img");
const fileInput = document.getElementById("file-input");
const historyList = document.getElementById("history-list");

let currentImageBase64 = null;

// ==========================================
// Gestão de Temas (Black / White)
// ==========================================
function toggleTheme() {
  document.body.classList.toggle("light-mode");
  const isLight = document.body.classList.contains("light-mode");
  localStorage.setItem("theme", isLight ? "light" : "dark");
}

function applySavedTheme() {
  if (localStorage.getItem("theme") === "light") {
    document.body.classList.add("light-mode");
  }
}

// ==========================================
// Gestão de Sessões e Histórico Real
// ==========================================

async function fetchHistory() {
  try {
    const res = await fetch("http://127.0.0.1:8001/chats");
    if (!res.ok) throw new Error("Erro ao buscar histórico");
    const data = await res.json();
    chatHistory = data.chats || []; 
    renderHistory();
  } catch (err) {
    console.error("Erro ao carregar barra lateral:", err);
  }
}

async function loadSpecificChat(id) {
  chatBox.innerHTML = '<div class="assistant">⏳ Carregando histórico da sessão...</div>';
  
  try {
    const res = await fetch(`http://127.0.0.1:8001/chat/${id}`);
    if (!res.ok) throw new Error("Falha na recuperação");
    
    const data = await res.json();
    chatId = data.chat_id;
    messages = data.messages;
    saveState();

    chatBox.innerHTML = "";
    messages.forEach(msg => addMessage(msg.role, msg.text, false));
  } catch (err) {
    addMessage("assistant", `❌ Erro ao carregar: ${err.message}`);
  }
}

function startNewChat(forceNewTab = false) {
  if (forceNewTab) {
    window.open(window.location.href, '_blank');
    return;
  }
  chatId = null;
  messages = [];
  localStorage.removeItem("chatId");
  localStorage.removeItem("messages");
  location.reload(); 
}

function renderHistory() {
  if (!historyList) return;
  historyList.innerHTML = "";
  chatHistory.forEach(chat => {
    const item = document.createElement("div");
    item.className = "history-item";
    item.innerText = (chat.title || "Conversa").substring(0, 25) + (chat.title?.length > 25 ? "..." : "");
    item.onclick = () => loadSpecificChat(chat.id);
    historyList.appendChild(item);
  });
}

// ==========================================
// Interface e Mensagens (Com Marked.js)
// ==========================================

function addMessage(role, text, persist = true) {
  const intro = document.getElementById('intro-screen');
  if (intro) intro.remove();

  const div = document.createElement("div");
  div.className = role; 

  // IMPLEMENTAÇÃO MARKED.JS: Remove ### e ** transformando em HTML estruturado
  if (role === "assistant") {
    div.innerHTML = marked.parse(text); 
  } else {
    div.innerText = text;
  }

  chatBox.appendChild(div);
  chatBox.scrollTo({ top: chatBox.scrollHeight, behavior: 'smooth' });

  if (persist) {
    messages.push({ role, text });
    saveState();
  }
  return div;
}

// ==========================================
// Gestão de Mídia Otimizada - Plano C
// ==========================================

function handleFile(inputElement) {
  const file = inputElement.files[0];
  if (file) processFile(file);
}

function processFile(file) {
  if (!file.type.startsWith('image/')) {
    alert("Erro: O arquivo deve ser uma imagem.");
    return;
  }

  const reader = new FileReader();
  reader.onload = (event) => {
    const img = new Image();
    img.onload = () => {
      // Configuração de compressão
      const MAX_WIDTH = 1200; // Resolução ideal para OCR da IA
      const canvas = document.createElement('canvas');
      let width = img.width;
      let height = img.height;

      if (width > MAX_WIDTH) {
        height *= MAX_WIDTH / width;
        width = MAX_WIDTH;
      }

      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0, width, height);

      // Converte para JPEG com 80% de qualidade (Equilíbrio entre peso e nitidez)
      const optimizedBase64 = canvas.toDataURL('image/jpeg', 0.8);
      
      currentImageBase64 = optimizedBase64.split(",")[1];
      previewImg.src = optimizedBase64;
      imagePreview.style.display = "flex";
      
      console.log(`✅ Imagem otimizada: ${width}x${height}`);
    };
    img.src = event.target.result;
  };
  reader.readAsDataURL(file);
}

// Suporte para Ctrl+V (Mantido e Seguro)
window.addEventListener('paste', (e) => {
  const items = (e.clipboardData || e.originalEvent.clipboardData).items;
  for (const item of items) {
    if (item.type.indexOf("image") !== -1) {
      const file = item.getAsFile();
      processFile(file);
    }
  }
});

function clearImage() {
  currentImageBase64 = null;
  imagePreview.style.display = "none";
  previewImg.src = "";
  if (fileInput) fileInput.value = "";
}

// ==========================================
// Comunicação com Backend
// ==========================================

async function send() {
  const textContent = input.value.trim();
  if (!textContent && !currentImageBase64) return;

  const isFirstMessage = (messages.length === 0);
  addMessage("user", textContent || "(Análise de imagem anexada)");
  
  const payload = {
    chat_id: chatId,
    message: textContent || "",
    image_base64: currentImageBase64 || null
  };

  input.value = "";
  clearImage();
  const thinkingMsg = addMessage("assistant", "⏳ Processando...", false);

  try {
    const res = await fetch("http://127.0.0.1:8001/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || `Erro ${res.status}`);

    chatId = data.chat_id;
    saveState();
    
    if (isFirstMessage) fetchHistory();

    thinkingMsg.remove();
    addMessage("assistant", data.response);

  } catch (err) {
    thinkingMsg.remove();
    addMessage("assistant", `❌ Erro Técnico: ${err.message}`);
  }
}

// Inicialização Unificada
window.onload = () => {
  applySavedTheme(); // Aplica Black/White conforme preferência salva
  if (messages.length > 0) {
    chatBox.innerHTML = "";
    messages.forEach(msg => addMessage(msg.role, msg.text, false));
  }
  fetchHistory(); 
};

input.addEventListener("keypress", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    send();
  }
});

// Função essencial para persistência no LocalStorage
function saveState() {
  localStorage.setItem("chatId", chatId);
  localStorage.setItem("messages", JSON.stringify(messages));
  console.log("💾 Estado do chat salvo localmente.");
}