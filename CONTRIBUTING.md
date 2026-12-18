# Contribuindo com o Miragem Apps

Este repositório (`teogabrielofc/miragem-apps`) é o catálogo consumido pela aba
**Loja** do gerenciador Miragem. O manager web busca
`https://raw.githubusercontent.com/teogabrielofc/miragem-apps/main/index.json`
e baixa o ZIP de cada app a partir do campo `url` (relativo ao `index.json` ou
URL absoluta suportada por `new URL(rel, base)`). Na TV, o gerenciador envia o
pacote para `/api/store/package/<id>` e instala com
`apps.sh install <id> [slot]`.

> ## Aviso de segurança (leia antes de enviar)
> - Os apps deste catálogo são **experimentais / PoC / ruins** e rodam com
>   **root + superroot** na TV. Um app malicioso pode fazer praticamente tudo
>   na TV de quem instalar.
> - **Proibido** no catálogo: DRM/assinatura, firmware, flash/MTD/U-Boot,
>   burla de assinatura ou de serviços de terceiros, malware, backdoor, coleta
>   oculta de dados, credenciais e apps que substituem/corrompem slots ou apps
>   de sistema.
> - Só envie apps/binários que você escreveu ou tem permissão/licença para
>   redistribuir (incluindo assets de terceiros; ex.: `DOOM1.WAD` é shareware).
> - Você é responsável pelo app que envia. O maintainer pode recusar, pedir
>   mudanças ou remover qualquer app do catálogo, inclusive sem aviso prévio em
>   caso de risco de segurança.
> - Nada de site/página estática (`index.html` etc.) nem alterações em
>   `channel/` em PRs de app, a menos que o PR seja explicitamente sobre a
>   documentação do canal.

## Tipos de contribuição (fluxos diferenciados)

Abra **um PR por tipo/assunto** usando o template correspondente em
`.github/PULL_REQUEST_TEMPLATE/` (veja como escolher abaixo):

| Tipo | Quando usar | Template | O que vai no PR |
|---|---|---|---|
| **App interno** | O ZIP vai ficar hospedado neste repo | [`novo_app_interno.md`](https://github.com/teogabrielofc/miragem-apps/blob/main/.github/PULL_REQUEST_TEMPLATE/novo_app_interno.md) | `packages/<algo>.zip` + entrada no `index.json` com `url` relativa |
| **App externo** | O ZIP fica no repo/release/Pages do próprio autor | [`app_externo_url.md`](https://github.com/teogabrielofc/miragem-apps/blob/main/.github/PULL_REQUEST_TEMPLATE/app_externo_url.md) | Só a entrada no `index.json` com `url` HTTPS absoluta (sem ZIP aqui) |
| **Atualizar app** | Nova versão, novo pacote, troca de URL, descrição/avisos/hashes | [`atualizar_app.md`](https://github.com/teogabrielofc/miragem-apps/blob/main/.github/PULL_REQUEST_TEMPLATE/atualizar_app.md) | `index.json` (+ `packages/<algo>.zip` se for interno) |
| **Corrigir / remover / deslistar** | Metadado/hash/URL errado, app quebrado, denúncia ou risco de segurança | [`correcao_remocao.md`](https://github.com/teogabrielofc/miragem-apps/blob/main/.github/PULL_REQUEST_TEMPLATE/correcao_remocao.md) | `index.json` e/ou remoção de `packages/<algo>.zip` |

O template geral fica em
[`.github/pull_request_template.md`](https://github.com/teogabrielofc/miragem-apps/blob/main/.github/pull_request_template.md).
Ao abrir o PR, adicione `?template=<arquivo>` à URL de criação, por exemplo:

```
https://github.com/teogabrielofc/miragem-apps/compare/main...SEU_BRANCH?expand=1&template=novo_app_interno.md
```

(troque `SEU_BRANCH` e o nome do template: `novo_app_interno.md`,
`app_externo_url.md`, `atualizar_app.md` ou `correcao_remocao.md`). Também dá
para copiar o conteúdo do template à mão. O schema completo dos campos está em
[`docs/APP-SCHEMA.md`](docs/APP-SCHEMA.md).

Fluxo básico:

```sh
# 1) fork pelo GitHub ou clone se você tiver permissão, e crie uma branch
git checkout -b app/meu-app

# 2) adicione/atualize arquivos e rode o validador local
python3 tools/validate_repo.py

# 3) commit + push para o seu fork/branch e abra o PR com o template
git add ...
git commit -m "app: adiciona meu-app (interno)"
git push origin app/meu-app
```

O CI (`.github/workflows/validate.yml`) roda `python3 tools/validate_repo.py`
em todo `pull_request` e em `push` na `main`; em PRs ele também roda
`--check-pr` para conferir a coerência do diff (veja [Validação](#validação-local-e-no-ci)).

---

## 1) App hospedado aqui (interno)

Use quando o ZIP do app vai ficar neste repositório, em `packages/`.

### O que enviar

1. O pacote em `packages/<algo>.zip` — somente letras, números, `.`, `_` e `-`
   no nome (sem diretórios/subpastas), extensão `.zip`, **até 32 MiB** (limite
   de upload do gerenciador).
2. A entrada nova no vetor `apps` do `index.json` (schema 1), com `url`
   relativa do tipo `packages/<algo>.zip` e `package: "<algo>.zip"`.
3. Atualize `index.json -> updated` para a data do PR em `YYYY-MM-DD`.

### Requisitos do pacote (`packages/<algo>.zip`)

- ZIP válido, sem entradas criptografadas, sem **path traversal** (`..`, caminho
  absoluto, `\`), sem **symlinks**, sem entradas duplicadas; conteúdo
  descompactado dentro do limite de segurança do validador (128 MiB).
- `manifest` **na raiz** do ZIP, com o nome exato `manifest` (minúsculo), em
  `UTF-8`, linhas `chave=valor`.
- `manifest` precisa ter `title=` **não vazio** (o título deve ser coerente com
  o `name` do `index.json`; divergência gera aviso).
- **`kind: "ndk"`**: o manifest **precisa** ter `ndk_app_path=/bin/<binario>`
  e esse arquivo precisa existir dentro do ZIP (ex.: Doom tem
  `ndk_app_path=/bin/doom_ndk` e **não** tem `id=` no manifest; Miragem tem
  `id=miragem` e `ndk_app_path=/bin/miragem_ndk`). Não é exigido `id=` no
  manifest de todo app; se existir e for diferente do `id` do catálogo, o
  validador avisa.
- **`kind: "app"`** (app Roku normal): o manifest **não** pode ter
  `ndk_app_path`.
- Se você declarar `entry` no `index.json`, o caminho precisa existir como
  arquivo dentro do ZIP (e, em app NDK, convém bater com `ndk_app_path`).
- Não altere os pacotes existentes (`packages/doom.zip` e
  `packages/miragem-ndk.zip`) em um PR de app novo.

### Requisitos da entrada no `index.json`

Exemplo mínimo de app interno (escolha `kind` conforme o manifest):

```json
{
  "id": "meuapp",
  "name": "Meu App",
  "subtitle": "Meu App em NDK — experimental/PoC",
  "description": "App RUIM/experimental (PoC): descreva o que faz, o que não funciona e riscos. Roda só com root+superroot.",
  "warning": "Experimental/PoC. Root+superroot obrigatórios. Pode travar ou bagunçar a sessão; nada de flash/MTD. Use por sua conta e risco.",
  "version": "0.1.0",
  "kind": "ndk",
  "package": "meuapp.zip",
  "url": "packages/meuapp.zip",
  "size": 123456,
  "md5": "0123456789abcdef0123456789abcdef",
  "target": "auto",
  "entry": "bin/meuapp_ndk",
  "author": "Seu Nome",
  "license": "MIT",
  "source": "https://github.com/voce/meuapp",
  "experimental": true,
  "requires_root": true
}
```

Regras validadas:

- `id`: regex `^[A-Za-z0-9._-]{1,63}$`, **único** no catálogo e estável; não
  use `.` nem `..`. O `id` vira caminho em `/api/store/package/<id>` e argumento
  de `apps.sh install <id> [slot]`.
- `name`, `description`, `warning`, `version`, `kind`, `target`:
  obrigatórios, strings não vazias.
- `description`: deve deixar claro que é **experimental/PoC/ruim** e o que
  funciona/não funciona (descrição vazia é erro; falta de aviso
  experimental/PoC/ruim gera aviso).
- `warning`: obrigatório; com `requires_root: true` deve mencionar
  **root/superroot** e o risco (travar/bagunçar a sessão, uso por conta e
  risco, nada de flash/MTD/U-Boot).
- `version`: string (ex.: `1.0.4`). Atualize ao trocar o pacote.
- `kind`: `"ndk"` (com `ndk_app_path` no manifest) ou `"app"` (Roku normal).
- `package`: nome do arquivo em `packages/` (sem diretórios), terminando
  `.zip`. Se presente, a `url` relativa deve ser exatamente
  `packages/<package>`.
- `url`: relativa, sem `/` inicial, sem `..`, sem query/fragmento, confinada ao
  repositório; o arquivo precisa existir (preferencialmente em `packages/`).
  `package` e/ou `url` são obrigatórios; declare os dois no app interno. Se
  omitir `url`, o manager/validador derivam `packages/<package>` (o validador
  avisa).
- `size`: inteiro positivo em bytes, **igual** ao tamanho real do ZIP.
- `md5`: 32 hex minúsculos, **igual** ao MD5 real do ZIP.
- `target`: use `"auto"` (padrão e recomendado; escolhe slot oculto seguro ou
  o slot que o usuário selecionar). Um slot numérico explícito (3–9 dígitos)
  gera aviso e precisa de justificativa; **nunca** aponte para app/slot de
  sistema, e o app não pode substituir/corromper slots de sistema.
- `experimental` e `requires_root`: booleanos obrigatórios
  (`true`/`false`). Apps via Loja são instalados com root/superroot; marque
  `requires_root` com honestidade e explique.
- `entry`, `target_hint`, `author`, `license`, `source`/`repo`: opcionais no
  validador, mas preencha no PR (especialmente origem e licença).

Calcule os valores a partir do arquivo real:

```sh
stat -c%s packages/meuapp.zip
md5sum packages/meuapp.zip
unzip -t packages/meuapp.zip
unzip -p packages/meuapp.zip manifest
```

### Proibições (apps internos e externos)

Não serão aceitos PRs com:

- DRM, quebra de assinatura/DRM, conteúdo comercial/pago de terceiros ou burla
  de serviços/limites de terceiros;
- firmware, flash/MTD/U-Boot, atualização de firmware ou acesso cru a
  partições de sistema;
- malware, backdoor, ransomware, mineração, exfiltração/coleta oculta de dados,
  roubo de credenciais ou persistência fora do mecanismo documentado
  (`apps.sh`/patch de sessão do Miragem);
- root/superroot desnecessário ou comportamento destrutivo sem aviso;
- apps que substituem/corrompem slots ou apps de sistema (use `target: "auto"`);
- binários fechados sem fonte **e** sem justificativa/contrato claro de
  origem, ou sem permissão de redistribuição;
- alterações em `channel/` ou site/página estática em PR de app.

---

## 2) App hospedado no repositório do autor (externo)

Use quando você quer manter o ZIP no **seu** repositório/release/Pages e só
listar o app no catálogo do Miragem Apps. Você **não** precisa subir o ZIP em
`packages/`.

### O que enviar

Apenas a entrada nova em `index.json` (e atualizar `updated`), sem `package`:

```json
{
  "id": "meuapp",
  "name": "Meu App",
  "subtitle": "Meu App — experimental/PoC",
  "description": "App RUIM/experimental (PoC): ...",
  "warning": "Experimental/PoC. Root+superroot obrigatórios. Pode travar ou bagunçar a sessão; nada de flash/MTD. Use por sua conta e risco.",
  "version": "0.1.0",
  "kind": "app",
  "url": "https://raw.githubusercontent.com/voce/meuapp/main/packages/meuapp.zip",
  "target": "auto",
  "author": "Seu Nome",
  "license": "MIT",
  "source": "https://github.com/voce/meuapp",
  "experimental": true,
  "requires_root": true
}
```

Requisitos obrigatórios do app externo:

- Os mesmos campos obrigatórios do app interno: `id` (regex/único/estável),
  `name`, `description`, `warning`, `version`, `kind`, `target`,
  `experimental`, `requires_root`.
- `url`: **HTTPS absoluta** (`https://...`; `http://` é recusado), sem
  credenciais embutidas (`user:pass@`), apontando para o **ZIP direto**
  (GitHub `raw.githubusercontent.com`, assets de Releases, GitHub Pages do
  autor ou outra hospedagem HTTPS confiável). Prefira URL de release/tag/commit
  imutável a branch mutável.
- O download precisa ser **direto** (sem página de login/HTML/JS intermediário)
  e funcionar no browser/manager web, ou seja, o servidor deve responder com
  CORS **`Access-Control-Allow-Origin: *`** no GET do ZIP (o manager usa
  `fetch`/`new URL(rel, base)`). Redirects são aceitos se terminarem no ZIP e
  mantiverem o CORS.
- `kind`: `"ndk"` se o manifest tiver `ndk_app_path` existente no ZIP; `"app"`
  caso contrário. O ZIP precisa seguir os mesmos requisitos de manifest e
  segurança dos apps internos (o CI não baixa a URL externa, mas o maintainer
  pode baixar e revisar).
- `size` e `md5` são **opcionais** no schema para URL externa e **não são
  verificáveis pelo CI** (o validador apenas avisa). Boa prática: publique
  tamanho, MD5/SHA256 e o link do release no seu repo e informe no PR os
  valores que você conferiu.
- Sem `package` local (se você incluir `package` junto de URL externa, o
  validador emite aviso).

### Como testar sua URL externa antes de abrir o PR

```sh
# deve responder 200/redirect e entregar o ZIP
curl -IL "https://SUA-URL-DO-ZIP"

# CORS para o manager (troque a origem se usar outra porta/host)
curl -sI -H "Origin: http://127.0.0.1:8090" "https://SUA-URL-DO-ZIP" \
  | grep -i '^access-control-allow-origin:'

# baixar, conferir hash/tamanho e manifest
curl -L -o /tmp/meuapp.zip "https://SUA-URL-DO-ZIP"
md5sum /tmp/meuapp.zip && stat -c%s /tmp/meuapp.zip
unzip -t /tmp/meuapp.zip && unzip -p /tmp/meuapp.zip manifest
```

Lembre-se: **a disponibilidade, a integridade e a licença da URL externa são
responsabilidade do autor**. O CI não baixa URLs externas e não valida o
conteúdo; o maintainer pode recusar URLs suspeitas (HTTP, encurtadores,
domínios estranhos, credenciais embutidas, conteúdo que não seja o ZIP
declarado) e pode deslistar/remover o app se a URL cair, mudar sem aviso ou
for comprometida. Avise com um PR de atualização/remoção se isso acontecer.

---

## 3) Atualizar app existente

Use o template `atualizar_app.md`. Regras:

- **Mantenha o `id` estável**. Trocar o `id` é, na prática, remover um app e
  adicionar outro; explique o motivo no PR e remova a entrada antiga.
- Atualize no `index.json`: `version`, `description`, `warning` (se mudou algo
  relevante), `updated` (data do PR) e, quando aplicável, `size`, `md5`, `url`,
  `package`, `kind`, `entry`, `target`, `requires_root`/`experimental`.
- **Pacote local substituído**: troque `packages/<algo>.zip`, recalcule
  `size` e `md5` e atualize `index.json`. Não deixe ZIPs órfãos em `packages/`
  sem referência no catálogo.
- **Troca de local para externo (ou vice-versa)**: remova os campos que não se
  aplicam (ex.: sem `package` ao apontar para URL externa) e explique no PR;
  se o ZIP antigo sai do repo, remova-o se nenhuma outra entrada o usar.
- **Troca de URL externa**: informe a nova URL exata (preferindo release/tag),
  confira CORS/download direto e o hash; o CI não valida o conteúdo remoto.
- **Bump apenas de metadados/avisos**: não precisa trocar o ZIP, mas mantenha
  `version` coerente com o pacote.

Rode `python3 tools/validate_repo.py` e teste instalar/remover na TV antes de
enviar.

## 4) Corrigir, remover ou deslistar app

Use o template `correcao_remocao.md`. Sempre informe **qual app/id**, o
**motivo** e as **evidências** (sem payload funcional/exploit em issue/PR
pública).

- **Correção**: ajuste metadado, descrição/aviso, hash/tamanho, `kind`/manifest
  ou URL; rode o validador.
- **Deslistar**: remova a entrada de `index.json` e atualize `updated`. Se o
  pacote local continuar em `packages/` sem uso, prefira removê-lo no mesmo PR
  (explique se quiser manter por histórico).
- **Remover**: além de tirar do `index.json`, apague `packages/<algo>.zip` se
  nenhuma outra entrada o referencia.
- **Segurança**: se houver risco ativo (malware, DRM, firmware/flash, URL
  comprometida), descreva o impacto sem publicar exploit/payload, evite
  credenciais/dados pessoais e contate o maintainer
  ([`@teogabrielofc`](https://github.com/teogabrielofc)) pelo GitHub; o
  maintainer pode deslistar o app imediatamente, antes de revisar o PR.
- Solicitações de remoção pelo próprio autor são aceitas; o maintainer também
  pode remover qualquer app a critério próprio.

---

## Checklist de revisão e segurança

Antes de abrir o PR, confirme:

- [ ] É um PR focado em um tipo (interno, externo, atualização ou
  correção/remoção) e estou usando o template certo.
- [ ] `python3 tools/validate_repo.py` passa sem erros.
- [ ] `id` válido, único, estável; `version`, `kind`, `target` corretos.
- [ ] Para app interno: `packages/<algo>.zip` existe, `size`/`md5` batem,
  manifest na raiz com `title=` e (`kind: ndk` ⇒ `ndk_app_path` existente no
  ZIP), sem symlink/path traversal, ≤ 32 MiB.
- [ ] Para app externo: `url` HTTPS absoluta, download direto, CORS
  `Access-Control-Allow-Origin: *`, tag/release preferencialmente imutável, sem
  `package` local, hash/tamanho publicados no repo do autor.
- [ ] `description` e `warning` avisam que é experimental/PoC/ruim, exigem
  root+superroot, explicam o risco e não incentivam flash/MTD/U-Boot.
- [ ] Origem, autoria e licença do app, binários e assets estão claras e
  tenho direito de redistribuir.
- [ ] Nada de DRM/assinatura/firmware/flash/MTD/U-Boot/burla de terceiros,
  malware, backdoor, coleta oculta ou credenciais.
- [ ] Não substituo slots/apps de sistema; `target` é `auto` ou seguro e
  justificado.
- [ ] Testei instalar/executar/remover na TV (ou indiquei claramente o que
  testei e o que não testei).
- [ ] Não alterei `channel/` nem adicionei site/página estática.

O maintainer revisa o diff, o CI e (para apps externos/binários fechados) pode
baixar o ZIP e inspecionar manifest/conteúdo. PRs incompletos, suspeitos ou
com licença duvidosa podem ser fechados sem merge.

## Validação local e no CI

O validador é Python 3 **somente stdlib** (sem dependências):

```sh
# na raiz do repositório
python3 tools/validate_repo.py

# simula a checagem de diff do PR contra a branch base
git fetch origin main
python3 tools/validate_repo.py --check-pr --base origin/main
```

O que ele verifica:

- `index.json`: JSON válido (inclusive chaves duplicadas), `schema: 1`,
  `name`, `description`, `updated` em `YYYY-MM-DD`, `apps` não vazio;
- por app: campos obrigatórios/tipos, `id` regex/único, `kind`, `target`,
  avisos de `description`/`warning`, `package`/`url`;
- URL relativa: confinada ao repo (sem `/` inicial, `..`, `?`, `#`, `\`),
  arquivo `.zip` existe, `size` e `md5` conferem, limite de 32 MiB;
- URL `http(s)` externa: exige `https://`, sem credenciais; **avisa** que o
  conteúdo não é baixado/validado e que `size`/`md5` não são verificáveis;
- ZIP local: abre com `zipfile`, testa CRC, exige `manifest` na raiz (sem
  maiúsculas/outro caminho), `title=` não vazio, rejeita path traversal
  (`..`, caminho absoluto, `\`), symlinks, entradas criptografadas/duplicadas;
  confere `kind: "ndk"` ⇔ `ndk_app_path` existente no ZIP e `entry` existente;
- modo `--check-pr`: compara o diff com a base e avisa arquivos fora do escopo
  típico (`index.json`, `packages/*.zip`, `README.md`, `CONTRIBUTING.md`,
  `docs/`, `.github/`, `tools/`), cobra coerência entre ZIPs adicionados/
  alterados em `packages/` e referências no `index.json`, e avisa sobre novos
  apps/URLs externas para revisão manual.

O workflow [`.github/workflows/validate.yml`](.github/workflows/validate.yml)
roda em `pull_request`, `push` na `main` e `workflow_dispatch`, com permissões
mínimas (`contents: read`), Python 3 e `actions/checkout` com histórico para o
`--check-pr` funcionar em PRs.

Limitações conhecidas: o CI **não** baixa URLs externas nem testa os apps em
uma TV. Para URLs externas, a verificação de disponibilidade, CORS, licença e
integridade continua sendo manual (autor + maintainer).

## Resumo em inglês (English summary)

Contributions are Pull Requests against `teogabrielofc/miragem-apps`.
**Warning:** catalog apps are experimental/PoC ("bad") apps that run with
**root + superroot** on the TV; do not submit DRM/signature bypasses,
firmware/flash/MTD/U-Boot changes, third-party service circumvention, malware,
or apps that replace system slots.

Choose a PR template in `.github/PULL_REQUEST_TEMPLATE/` (`?template=<file>`):
`novo_app_interno.md` (ZIP in `packages/<name>.zip` + relative `url` in
`index.json`; `size`/`md5` must match; `manifest` at ZIP root with `title=`,
and `ndk_app_path` when `kind` is `"ndk"`),
`app_externo_url.md` (HTTPS absolute `url` hosted by the author, direct ZIP
download with CORS `Access-Control-Allow-Origin: *`; no local package; CI
cannot verify remote content), `atualizar_app.md` (version/package/URL/desc
updates, stable `id`), and `correcao_remocao.md` (fix/delist/remove, including
security reports without functional exploits). `id` must match
`^[A-Za-z0-9._-]{1,63}$` and be unique. Run
`python3 tools/validate_repo.py` (stdlib-only, also run by CI on every PR/push
to `main`); `--check-pr --base origin/main` checks diff/package coherence.
Full schema: `docs/APP-SCHEMA.md`.
