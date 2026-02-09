/**
 * Configuração Global do Marked.js - Plano C
 * Objetivo: Converter Markdown em HTML seguro e estruturado.
 */

// Configurações de renderização
marked.setOptions({
    gfm: true,           // Habilita GitHub Flavored Markdown (tabelas, listas tarefas)
    breaks: true,        // Converte quebras de linha em <br>
    headerIds: true,     // Adiciona IDs automáticos em títulos
    mangle: false,       // Evita problemas com links de e-mail
    headerPrefix: 'chat-',
    sanitize: false      // Deixe como false se você confia na saída da sua LLM
});

// Extensão opcional para destacar blocos de código (Base para o futuro "Copiar Código")
const renderer = new marked.Renderer();
marked.use({ renderer });

console.log("✅ Marked.js configurado e pronto para processar mensagens.");