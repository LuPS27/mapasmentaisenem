/* Configuração do app. Preencha depois de criar o produto na plataforma de venda. */
window.APP_CONFIG = {
  // Link de compra (Hotmart, Kiwify, etc.). Vazio = botão de compra escondido.
  CHECKOUT_URL: "",
  // Códigos de acesso liberados, guardados como SHA-256 (hex, minúsculo) do código em MAIÚSCULAS.
  // Gere com: python3 -c "import hashlib;print(hashlib.sha256('MEUCODIGO'.encode()).hexdigest())"
  CODE_HASHES: ["31dfa7843de07d830fb0f569ffa869ae8f6516b3a7543fbd2756d45df9cd03ff"],
  // Cartões liberados por área na versão gratuita
  FREE_PER_AREA: 12
};
