# PR — Novo app hospedado no repositório do autor (URL externa)

> Template: `app_externo_url.md`. Use quando o ZIP **não** vai para
> `packages/` deste repo: ele fica no seu próprio repositório/release/Pages e o
> `index.json` aponta para uma **URL HTTPS absoluta** em `url`.
>
> **Segurança:** apps rodam com **root + superroot** na TV. O CI **não baixa
> nem valida** URLs externas; a disponibilidade e a integridade do arquivo são
> de responsabilidade do autor, e o maintainer pode recusar URLs suspeitas ou
> remover o app do catálogo. Sem DRM/assinatura/firmware/flash/MTD/burla.

## 1) Dados do app

- **id** (regex `^[A-Za-z0-9._-]{1,63}$`, único, estável):
- **name**:
- **subtitle**:
- **version**:
- **kind** (`ndk` se o manifest tiver `ndk_app_path`; senão `app`):
- **author / mantenedor**:
- **licença do app** (e dos binários/assets):
- **repositório do autor** (HTTPS):
- **release/tag/commit exato que serve o ZIP** (prefira tag/release imutável a branch mutável):
- **manifest**: `title=...` e, se `kind: ndk`, `ndk_app_path=...`
- **target**: `auto` (recomendado)
- **requires_root**: `true`/`false` — **experimental**: `true`/`false`

## 2) URL externa e contrato de hospedagem

- **URL absoluta em `url`** (deve começar com `https://`):
- **Tipo de hospedagem**: GitHub raw.githubusercontent / GitHub Releases / GitHub Pages / outra (informe):
- **Download direto do ZIP** (sem página HTML/login/JS; redirect permitido se terminar no ZIP): [ ] sim
- **CORS**: `Access-Control-Allow-Origin: *` presente no GET do ZIP (o manager web baixa via `fetch`): [ ] sim
- **Tamanho em bytes** (opcional no schema, publicado pelo autor): <!-- stat -c%s /tmp/app.zip -->
- **MD5** (opcional no schema, publicado pelo autor; **não verificável pelo CI**): <!-- md5sum /tmp/app.zip -->
- **SHA256/URL da release/assinatura** (recomendado, no seu repo):
- **Sem campo `package`** apontando para ZIP local inexistente neste repo: [ ] sim
- **`size`/`md5` no index.json são só metadados** (se incluídos, o CI avisa que não consegue verificá-los): [ ] entendido

### Como testei a URL (cole as evidências)

```sh
# 1) deve responder 200 e ser ZIP (application/zip ou application/octet-stream)
curl -IL "https://SUA-URL-DO-ZIP"

# 2) CORS precisa permitir a origem do manager (ex.: http://127.0.0.1:8090)
curl -sI -H "Origin: http://127.0.0.1:8090" "https://SUA-URL-DO-ZIP" | grep -i '^access-control-allow-origin:'

# 3) baixar e conferir hash/manifest
curl -L -o /tmp/app.zip "https://SUA-URL-DO-ZIP"
md5sum /tmp/app.zip && stat -c%s /tmp/app.zip
unzip -t /tmp/app.zip && unzip -p /tmp/app.zip manifest
```

## 3) Descrição e avisos (obrigatórios)

- **description** (diga que é experimental/PoC/ruim e o que funciona/não funciona):
- **warning** (root+superroot, risco de travar/bagunçar a sessão, uso por conta e risco, nada de flash/MTD/U-Boot):
- **target_hint** (opcional):

## 4) Checklist de segurança e responsabilidade

- [ ] Sou o autor/mantenedor do app ou tenho permissão para distribuí-lo e para apontar para esta URL.
- [ ] A URL é HTTPS, direta, sem credenciais embutidas (`user:pass@`), e o conteúdo é o mesmo que eu testei.
- [ ] Entendo que a disponibilidade é minha responsabilidade e que o app pode ser deslistado se a URL cair, mudar sem aviso ou for suspeita.
- [ ] O app não contém DRM/assinatura/firmware/flash/MTD/U-Boot/burla de terceiros, malware, backdoor ou coleta oculta.
- [ ] Não substitui nem corrompe slots/apps de sistema; `target` é `auto`.
- [ ] Root/superroot é necessário e está explicado nos avisos.
- [ ] Se o projeto/release sair do ar, eu aviso ou envio PR de atualização/remoção.

## 5) Testes executados

- [ ] `python3 tools/validate_repo.py` passou (o validador apenas confere a sintaxe/https da URL externa e emite avisos; ele **não** baixa o conteúdo).
- [ ] Testei instalar/rodar/remover na TV (modelo/firmware, o que funcionou):
- [ ] Testei o download pelo manager web ou `curl` com CORS acima.

```
# cole aqui a saída de python3 tools/validate_repo.py
```

## 6) Observações para revisão
