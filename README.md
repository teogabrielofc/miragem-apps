# Miragem Apps — loja experimental (apps ruins) via GitHub

Loja/catálogo do **Miragem** hospedado no GitHub: **Doom NDK** e **Miragem NDK**
(mais o canal Roku `Miragem Apps` e uma página de loja com popup de instruções).

> **Aviso honesto:** os apps aqui são **experimentais / ruins (PoC)**. Rodam
> apenas na sua TV, exigem **root + superroot** (sessão, resetam no reboot),
> podem travar/bagunçar a sessão e não têm DRM, assinatura, multiplayer nem
> YouTube. Nada de flash/MTD/U-Boot. Use por sua conta e risco.

- Catálogo (index.json):
  `https://raw.githubusercontent.com/teogabrielofc/miragem-apps/main/index.json`
- Página da loja (GitHub Pages): `https://teogabrielofc.github.io/miragem-apps/`
- Repositório: `https://github.com/teogabrielofc/miragem-apps`

## Catálogo

| id | App | Pacote | Tamanho | MD5 | Descrição curta |
|---|---|---|---|---|---|
| `doom` | Doom NDK | `packages/doom.zip` | 5 029 278 B | `1f362d8604a447bcf786130a12ac7e0f` | Port do Doom em NDK. Pesado, experimental e meio ruim; root+superroot. |
| `miragem` | Miragem NDK | `packages/miragem-ndk.zip` | 2 293 189 B | `19a58726c1b02faa8fc70fd2e07d49f7` | Miragem em NDK nativo. UI própria simples/feia, sem YouTube (use Playlet 693751); root+superroot. |

Ambos são `kind: "ndk"`, `target: "auto"`: o instalador escolhe um **slot oculto
seguro** (tema/screensaver, ex. `696778` → `696778mir`) ou você escolhe **um app
que já existe** no seletor de slot (ex. `dev`); o slot é retagado em RAM e
restaurado em `remove`/`restore`. Nada é gravado em partição/flash.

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
ROKU_HOST=<tv> bash tools/apps.sh remove doom             # restaura o slot
```

### 3) Canal dev / portal do dev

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
> Para baixar na mão: abra `packages/doom.zip` ou `packages/miragem-ndk.zip` no
> GitHub (botão **Download**) ou use
> `curl -LO https://raw.githubusercontent.com/teogabrielofc/miragem-apps/main/packages/doom.zip`.

## Estrutura

```
index.json                 catálogo (schema 1, mesma Loja do Miragem)
packages/doom.zip          pacote NDK do Doom (ROKU app + bin/helpers/libDfb/WAD)
packages/miragem-ndk.zip   pacote NDK do Miragem (app + bin/helpers/libDfb)
index.html                 página da loja (GitHub Pages) com popup "Como instalar"
channel/                   canal Roku BrightScript "Miragem Apps" (fonte + dist)
  manifest, config.json, source/main.brs
  components/AppsStoreScene.*, AppsRow.*, AppsStoreTask.*
  images/                  bg, logo, ícones, splash
  dist/miragem-apps-channel.zip
```

## Limites e riscos

- Root/superroot são de sessão: após reboot refaça o root pelo instalador Ginga
  e rode `apps.sh install ...`/Loja de novo.
- Os apps são **ruins/experimentais de propósito** (PoC): UI simples, sem
  DRM/assinatura, sem YouTube, sujeitos a travar. Use slots ocultos ou apps que
  você não usa e mantenha backups/originais do LinkDB (o `remove` restaura).
- Nada de flash/MTD/U-Boot/atualização de firmware; não use em TV de terceiros.
- `DOOM1.WAD` é shareware (uso local). DirectFB/libDfb vem do pacote Ginga da
  própria TV; não redistribua firmware da Roku.
