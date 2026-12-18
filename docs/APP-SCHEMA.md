# Schema do catálogo (`index.json`, schema 1)

Este documento descreve os campos aceitos pelo gerenciador Miragem e pelo
validador [`tools/validate_repo.py`](../tools/validate_repo.py). O `index.json`
atual é consumido pela aba **Loja** do Miragem via
`https://raw.githubusercontent.com/teogabrielofc/miragem-apps/main/index.json`.

> **Root + superroot:** os apps são experimentais/PoC e rodam com root na TV.
> Nada de DRM/assinatura/firmware/flash/MTD/U-Boot/burla de terceiros.

## Topo do `index.json`

| Campo | Tipo | Obrigatório | Regra |
|---|---|---|---|
| `schema` | inteiro | sim | deve ser `1` |
| `name` | string | sim | não vazio |
| `description` | string | sim | não vazia; descreva o catálogo/risco |
| `updated` | string | sim | data `YYYY-MM-DD` válida |
| `apps` | lista | sim | não vazia; cada item é um objeto de app |
| `notes` | string | não | observações gerais |

O validador também rejeita chaves JSON duplicadas.

## Campos de um app

| Campo | Tipo | Obrigatório | Observações |
|---|---|---|---|
| `id` | string | sim | regex `^[A-Za-z0-9._-]{1,63}$`, único no catálogo, estável; não pode ser `.`/`..`. Usado em `/api/store/package/<id>` e `apps.sh install <id> [slot]` |
| `name` | string | sim | nome exibido |
| `subtitle` | string | não | linha curta; recomendado |
| `description` | string | sim | não vazia; apps experimentais devem avisar que são experimentais/PoC/ruins |
| `warning` | string | sim | não vazio; com `requires_root: true` deve citar root/superroot e risco |
| `version` | string | sim | ex.: `1.0.4`; atualize ao trocar o pacote |
| `kind` | string | sim | `"ndk"` (manifest tem `ndk_app_path`) ou `"app"` (Roku normal, sem `ndk_app_path`) |
| `package` | string | condicional | nome do arquivo em `packages/` (só `[A-Za-z0-9._-]+\.zip`, sem diretórios); obrigatório junto de `url: packages/<package>` em app interno; omita em URL externa |
| `url` | string | condicional | `package` e/ou `url` obrigatório. Relativa (ex.: `packages/foo.zip`, confinada ao repo, sem `..`, `/` inicial, `?`, `#`, `\`) para app interno; ou **HTTPS absoluta** para app externo |
| `size` | inteiro | local: sim / externo: não | bytes do ZIP local (deve bater); em URL externa é metadado não verificável (só aviso) |
| `md5` | string | local: sim / externo: não | 32 hex minúsculos do ZIP local (deve bater); em URL externa é metadado não verificável (só aviso) |
| `target` | string | sim | `"auto"` (recomendado) ou slot numérico seguro de 3–9 dígitos (gera aviso); nunca slot/app de sistema |
| `target_hint` | string | não | dica de slot/restauração |
| `entry` | string | não | caminho do arquivo principal dentro do ZIP; precisa existir no ZIP |
| `author` | string | não | autoria no schema; preencha no PR |
| `license` | string | não | licença; preencha no PR |
| `source` / `repo` / `homepage` | string | não | URL de fonte/repo do autor; recomendado/útil na revisão |
| `experimental` | booleano | sim | `true`/`false` |
| `requires_root` | booleano | sim | `true`/`false`; apps via `apps.sh` usam root/superroot na TV |

## Requisitos do pacote ZIP (app interno e conteúdo de app externo)

- ZIP válido, **≤ 32 MiB** (limite de upload do `miragemd`); conteúdo
  descompactado ≤ 128 MiB (limite de segurança do validador).
- `manifest` **na raiz**, nome exato minúsculo `manifest`, UTF-8, linhas
  `chave=valor`; `title=` não vazio.
- Sem entradas criptografadas, duplicadas, symlinks, caminhos absolutos,
  backslash ou `..` (path traversal).
- `kind: "ndk"` ⇔ manifest contém `ndk_app_path=/bin/...` e esse caminho
  existe como arquivo dentro do ZIP. `id=` no manifest é opcional (Doom não
  tem; Miragem tem `id=miragem`); se existir e divergir do `id` do catálogo,
  gera aviso.
- `entry`, se presente no `index.json`, deve existir no ZIP (e em NDK é bom
  bater com `ndk_app_path`; divergência gera aviso).
- `title` do manifest deve ser coerente com `name` do `index.json` (caso
  contrário, aviso).

## App interno vs. app externo

| | Interno | Externo |
|---|---|---|
| Onde fica o ZIP | `packages/<algo>.zip` neste repo | repo/release/Pages do autor |
| `url` | relativa: `packages/<algo>.zip` | `https://...` absoluta, ZIP direto |
| `package` | `<algo>.zip` (igual ao arquivo) | omitir |
| `size`/`md5` | obrigatórios e conferidos pelo CI | opcionais, não conferidos pelo CI |
| CORS | N/A (raw.githubusercontent) | obrigatório `Access-Control-Allow-Origin: *` |
| Validação no CI | hash, manifest, segurança do ZIP | apenas sintaxe/HTTPS + avisos; conteúdo é revisão manual |

O manager web resolve `url` relativa com `new URL(rel, base)` a partir da URL
do `index.json`; por isso a `url` relativa deve ser `packages/<arquivo>.zip`
(sem `/` inicial).

## Exemplo de entrada (app externo)

```json
{
  "id": "meuapp",
  "name": "Meu App",
  "description": "App RUIM/experimental (PoC): ...",
  "warning": "Experimental/PoC. Root+superroot obrigatórios. Pode travar; nada de flash/MTD. Use por sua conta e risco.",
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

Mais detalhes de fluxo de contribuição, templates de PR e checklist de
segurança: [`CONTRIBUTING.md`](../CONTRIBUTING.md).

## Limites do validador/CI

- Não baixa nem executa URLs externas (sem checagem de disponibilidade, CORS,
  tamanho real, hash ou conteúdo remoto).
- Não testa os apps em TV/root/superroot; isso é revisão manual e teste do
  autor.
- Não detecta malware/DRM por análise de binário; a revisão humana e as
  declarações do autor/checklist são obrigatórias.
- Avisos (`AVISO:`) não reprovam o CI; erros (`ERRO:`) reprovam.
