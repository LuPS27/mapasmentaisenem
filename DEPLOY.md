# Publicação automática do site (HostGator)

O workflow `.github/workflows/deploy-mmenem.yml` envia a pasta `public/` para
`https://mmenem.exponha.com` sempre que algo em `public/` chega na branch `main`.

## Como funciona
1. Baixa o que está no ar e guarda como backup (artefato do GitHub, 14 dias).
2. Envia os arquivos por FTPS, sem apagar nada no servidor, com permissões 644/755.
3. Confere que todas as páginas do sitemap, o `robots.txt` e a página 404 respondem como esperado,
   e que `http://` redireciona para `https://`.

## Configuração (uma vez)
- cPanel > Contas FTP: conta própria, com diretório `/mmenem.exponha.com`.
- GitHub > Settings > Secrets and variables > Actions: `FTP_SERVER`, `FTP_USER`, `FTP_PASSWORD`.

## Para publicar
Juntar a branch na `main` (Pull Request). O deploy roda sozinho. Também dá para rodar à mão em
Actions > Publicar mmenem > Run workflow.

## Para voltar atrás
Baixar o artefato `backup-site-antes-do-deploy` da execução e subir os arquivos pelo cPanel.
