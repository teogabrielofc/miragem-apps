# Miragem Apps — loja experimental (apps ruins) via GitHub

Catálogo/loja de apps do **Miragem** hospedado no GitHub: **Doom NDK**,
**Miragem NDK**, **Quake** (shareware), **Fruit Ninja**, **Half-Life (Xash3D)**
e o app de privacidade **Miragem Privacy** (Dumb TV, repo próprio
`teogabrielofc/miragem-privacy`: bloqueia ACR/telemetria/anúncios/voz/update,
LinkDB persistente no NVRAM; mantém apps/casting/ECP/SSH).
(consumido pela aba de loja do gerenciador Miragem / repo `index.json`).

> **Aviso honesto:** os apps aqui são **experimentais / ruins (PoC)**. Rodam
> apenas na sua TV, exigem **root + superroot** (sessão, resetam no reboot),
> podem travar/bagunçar a sessão e não têm DRM, assinatura, multiplayer nem
> YouTube. Nada de flash/MTD/U-Boot. Use por sua conta e risco.

- Catálogo (index.json):
  `https://raw.githubusercontent.com/teogabrielofc/miragem-apps/main/index.json`
- Repositório: `https://github.com/teogabrielofc/miragem-apps`

## Catálogo

| id | App | Pacote | Tamanho | MD5 | Descrição curta |
|---|---|---|---|---|---|
| `doom` | Doom NDK | `packages/doom.zip` | 5 029 278 B | `1f362d8604a447bcf786130a12ac7e0f` | Port do Doom em NDK. Pesado, experimental e meio ruim; root+superroot. |
| `miragem` | Miragem NDK | `packages/miragem-ndk.zip` | 2 293 189 B | `19a58726c1b02faa8fc70fd2e07d49f7` | Miragem em NDK nativo. UI própria simples/feia, sem YouTube (use Playlet 693751); root+superroot. |
| `quake` | Quake | `packages/quake.zip` | 11 887 736 B | `1f549df8228c45bcc88770f2f345e282` | Quake 1 Shareware v1.06 (Episódio 1 legal incluído, TyrQuake + SDL2 Roku). Experimental; ~30 fps 640x480; saves de sessão; root+superroot. |
| `fruitninja` | Fruit Ninja | `packages/fruitninja.zip` | 3 367 996 B | `601110fd6cda61b9273984bc5c95dab0` | Fruit Ninja (Bada v1.6.1 + SDL2 Roku). **NÃO inclui `FruitNinjaBada/Data` v1.6.1**; exige a cópia própria no pendrive em `/media/RW/ext1:/fruitninja/Data`. Experimental; root+superroot. |
| `xash3d` | Half-Life (Xash3D) | `packages/xash3d.zip` | 6 921 740 B | `a44a23ea8dda89cfe3150a0b93f8a7ba` | Half-Life via Xash3D FWGS + HLSDK-portable + SDL2 Roku. **NÃO inclui os dados do Half-Life** (nem mapas/WADs/models/sounds): exige a cópia legal do usuário no pendrive em `/media/RW/ext1:/hl/valve`. Sem DRM/Steam bypass; experimental; root+superroot. |
| `privacy` | Miragem Privacy | `packages/miragem-privacy.zip` | 339 865 B | `8da7fbccab5254f98c8d0b543b83d425` | App BrightScript/SceneGraph “Dumb TV” 1.0.2 (repo próprio: github.com/teogabrielofc/miragem-privacy): bloqueia ACR/DAI, logs/telemetria, anúncios, voz e updates automáticos; **LinkDB persistente no NVRAM real** (11 chaves, backup/restore) + firewall IPv4+IPv6/hosts/DNS de sessão; mantém apps/casting/ECP/SSH. Requer root+superroot; restore completo em janela de manutenção. |

Todos são `kind: "ndk"`, `target: "auto"`: o instalador escolhe um **slot oculto
seguro** (tema/screensaver, ex. `696778` → `696778mir`) ou você escolhe **um app
que já existe** no seletor de slot (ex. `dev`); o slot é retagado em RAM e
restaurado em `remove`/`restore`. Nada é gravado em partição/flash.

## Contribuir / adicionar seu app via PR

Você pode contribuir com apps próprios via **Pull Request** neste repositório
(`https://github.com/teogabrielofc/miragem-apps`, branch `main`). Leia o
**[CONTRIBUTING.md](CONTRIBUTING.md)**, o schema em
**[docs/APP-SCHEMA.md](docs/APP-SCHEMA.md)** e escolha **um** template de PR em
`.github/PULL_REQUEST_TEMPLATE/` (adicione `?template=<arquivo>` à URL do PR ou
copie o arquivo):

| Tipo de PR | Template | Resumo |
|---|---|---|
| **App hospedado aqui** (interno) | [`novo_app_interno.md`](https://github.com/teogabrielofc/miragem-apps/blob/main/.github/PULL_REQUEST_TEMPLATE/novo_app_interno.md) | ZIP em `packages/<algo>.zip` + entrada no `index.json` com `url` relativa `packages/<algo>.zip`; `size`/`md5` corretos; manifest na raiz com `title=` e `ndk_app_path` se `kind: "ndk"` |
| **App no repo do autor** (externo) | [`app_externo_url.md`](https://github.com/teogabrielofc/miragem-apps/blob/main/.github/PULL_REQUEST_TEMPLATE/app_externo_url.md) | Sem ZIP aqui: `url` **HTTPS absoluta** direta para o ZIP (raw/releases/Pages do autor), com CORS `Access-Control-Allow-Origin: *`; disponibilidade é do autor e o maintainer pode recusar URLs suspeitas |
| **Atualizar app existente** | [`atualizar_app.md`](https://github.com/teogabrielofc/miragem-apps/blob/main/.github/PULL_REQUEST_TEMPLATE/atualizar_app.md) | Bump de `version`, novo ZIP/URL, `size`/`md5`, descrição/avisos; mantenha o `id` |
| **Corrigir / remover / deslistar** | [`correcao_remocao.md`](https://github.com/teogabrielofc/miragem-apps/blob/main/.github/PULL_REQUEST_TEMPLATE/correcao_remocao.md) | Corrige metadado/hash/URL ou remove do `index.json`/`packages/`, com motivo; segurança sem exploit público |

Regras rápidas: `id` único com regex `^[A-Za-z0-9._-]{1,63}$`; `name`,
`description` (experimental/PoC/ruim), `warning` (root+superroot e riscos),
`version`, `kind` (`ndk` só com `ndk_app_path` no manifest; senão `app`),
`target: "auto"` (ou alvo seguro justificado), `experimental` e `requires_root`
são obrigatórios. Apps rodam com **root + superroot** na TV: **proibido**
DRM/assinatura, firmware, flash/MTD/U-Boot, burla de terceiros, malware ou
substituir slots de sistema. Nada de site/página estática (`index.html`) nem
mexer em `packages/doom.zip` / `packages/miragem-ndk.zip` em PR de app novo.

Valide localmente antes de abrir o PR (Python 3 stdlib, sem dependências):

```sh
python3 tools/validate_repo.py
# opcional: simula a checagem de diff do PR
python3 tools/validate_repo.py --check-pr --base origin/main
```

O CI ([`.github/workflows/validate.yml`](.github/workflows/validate.yml)) roda
o validador em todo `pull_request`, em `push` na `main` e manualmente
(`workflow_dispatch`), com `contents: read`: confere schema/hashes/segurança
dos ZIPs locais e a coerência do diff. **Limitação:** URLs externas não são
baixadas nem validadas pelo CI (disponibilidade/CORS/conteúdo são revisão
manual do autor e do maintainer). Issues também podem ser abertas pelos
templates em `.github/ISSUE_TEMPLATE/`.

## Como instalar

### 1) Pela Loja do Miragem (gerenciador na TV, porta 8090)

1. No PC, com root na TV: `ROKU_HOST=<tv> bash tools/install_manager.sh`
   (sobe `miragemd` em `0.0.0.0:8090`).
2. Abra `http://127.0.0.1:8090` na TV (ou `http://<IP-da-TV>:8090` no PC) →
   **Loja**. O repositório padrão do Miragem pode ser este; para adicionar à
   mão, use **Adicionar repositório** com a URL do `index.json` acima.
3. Escolha o app e, se quiser, o **Aplicativo alvo / substituir slot**
   (auto/oculto ou um app existente que você não usa). Clique em **Instalar**.
   O gerenciador baixa o ZIP do GitHub, envia para a TV e chama `apps.sh`.
4. `Remover` restaura o slot/atributos originais.

### 2) Pelo `apps.sh` (PC com root na TV)

```sh
cd miragem-repo
ROKU_HOST=<tv> bash tools/apps.sh install doom            # slot oculto seguro
ROKU_HOST=<tv> bash tools/apps.sh install doom 696684     # slot escolhido
ROKU_HOST=<tv> bash tools/apps.sh install miragem         # ou 696684 / outro livre
ROKU_HOST=<tv> bash tools/apps.sh install quake            # shareware Episodio 1 incluido
ROKU_HOST=<tv> bash tools/apps.sh install fruitninja       # exige /media/RW/ext1:/fruitninja/Data
ROKU_HOST=<tv> bash tools/apps.sh install xash3d           # exige /media/RW/ext1:/hl/valve
ROKU_HOST=<tv> bash tools/apps.sh install privacy          # Miragem Privacy (Dumb TV)
ROKU_HOST=<tv> bash tools/apps.sh remove doom             # restaura o slot
```

### 3) Canal dev / portal do dev (opcional)

O canal Roku **Miragem Apps** fica em `channel/` e o ZIP pronto em
`channel/dist/miragem-apps-channel.zip`. Ele lê este `index.json` pelo GitHub,
lista os apps (com as descrições ruins/experimentais) e mostra um **popup** ao
abrir com o passo a passo de como baixar do GitHub e instalar pela Loja do
Miragem, por `apps.sh` ou pelo canal dev/portal do dev.

Para colocar no **portal do dev** da TV (Roku Developer Kit, Digest `rokudev`):

```sh
curl --digest -u rokudev:<senha-do-dev> \
  -F mysubmit=Install \
  -F archive=@channel/dist/miragem-apps-channel.zip \
  http://<IP-da-TV>/plugin_install
```

No `dev` já existente também dá para usar o overlay de sessão do Miragem:

```sh
ROKU_HOST=<tv> bash tools/zipapp.sh push dev <pasta-channel>
ROKU_HOST=<tv> bash tools/zipapp.sh apply dev
ROKU_HOST=<tv> bash tools/zipapp.sh restore dev
```

> O portal do dev só sideloada o canal: para os apps **NDK** (`roNDK`) saírem
> da tela de erro, ainda é preciso root + superroot e o patch de AuthToken/overlay
> executado pelo `apps.sh install <id>` (o pacote do app já vai com os helpers
> corrigidos, inclusive `mmap64` do DirectFB).
>
> Para baixar na mão: abra `packages/doom.zip`, `packages/miragem-ndk.zip`,
> `packages/quake.zip`, `packages/fruitninja.zip` ou `packages/xash3d.zip` no
> GitHub (botão **Download**) ou use
> `curl -LO https://raw.githubusercontent.com/teogabrielofc/miragem-apps/main/packages/<arquivo>.zip`.

## Estrutura

```
index.json                 catálogo (schema 1, mesma Loja do Miragem)
packages/doom.zip          pacote NDK do Doom (ROKU app + bin/helpers/libDfb/WAD)
packages/miragem-ndk.zip   pacote NDK do Miragem (app + bin/helpers/libDfb)
packages/quake.zip         pacote NDK do Quake 1 Shareware v1.06 (Episodio 1)
packages/fruitninja.zip    pacote NDK do Fruit Ninja (SEM FruitNinjaBada/Data)
packages/xash3d.zip        pacote NDK do Half-Life/Xash3D (SEM dados do Half-Life)
channel/                   canal Roku BrightScript "Miragem Apps" (fonte + dist)
  manifest, config.json, source/main.brs
  components/AppsStoreScene.*, AppsRow.*, AppsStoreTask.*
  images/                  bg, logo, ícones, splash
  dist/miragem-apps-channel.zip
CONTRIBUTING.md            como contribuir via PR (interno/externo/atualizar/corrigir)
docs/APP-SCHEMA.md         schema do index.json e requisitos de manifest/ZIP
tools/validate_repo.py     validador local/CI (Python 3 stdlib)
.github/workflows/validate.yml  CI: valida index.json, packages/ e diff do PR
.github/PULL_REQUEST_TEMPLATE/  templates de PR diferenciados
.github/ISSUE_TEMPLATE/    templates de issue (novo app, bug, segurança)
```

## Limites e riscos

- Root/superroot são de sessão: após reboot refaça o root pelo instalador Ginga
  e rode `apps.sh install ...`/Loja de novo.
- Os apps são **ruins/experimentais de propósito** (PoC): UI simples, sem
  DRM/assinatura, sem YouTube, sujeitos a travar. Use slots ocultos ou apps que
  você não usa e mantenha backups/originais do LinkDB (o `remove` restaura).
- Nada de flash/MTD/U-Boot/atualização de firmware; não use em TV de terceiros.
- `DOOM1.WAD` e o `pak0.pak` do Quake 1 Shareware v1.06 (Episódio 1) são
  shareware redistribuíveis sob suas licenças; os dados proprietários do
  **Half-Life** (`/media/RW/ext1:/hl/valve`) e do **Fruit Ninja**
  (`/media/RW/ext1:/fruitninja/Data`) **não** estão neste repositório nem nos
  ZIPs: use a sua própria cópia legal no pendrive. DirectFB/libDfb vem do
  pacote Ginga da própria TV; não redistribua firmware da Roku.
