/* Configuração do app. Preencha depois de criar o produto na plataforma de venda. */
window.APP_CONFIG = {
  // Link de compra (Hotmart, Kiwify, etc.). Vazio = botão de compra escondido.
  CHECKOUT_URL: "",
  // Códigos de acesso liberados, guardados como SHA-256 (hex, minúsculo) do código em MAIÚSCULAS.
  // Gere com: python3 -c "import hashlib;print(hashlib.sha256('MEUCODIGO'.encode()).hexdigest())"
  CODE_HASHES: ["de073b1c8edfcce1ece8915a0707756889dd35b8517ce2169fb7197c241f25af"],
  PREMIUM_COUNT: 217,
  // Cartões liberados por área na versão gratuita
  FREE_PER_AREA: 12
};
