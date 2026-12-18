# PR — Atualizar app existente

> Template: `atualizar_app.md`. Use para bump de versão, novo ZIP, troca de
> URL, correção de `size`/`md5`, descrição/avisos ou manifest. Mantenha o `id`
> estável (mudança de id é tratada como remoção + novo app; explique o motivo).
>
> **Segurança:** qualquer novo binário/ZIP passa por revisão. Apps rodam com
> **root + superroot**; nada de DRM/assinatura/firmware/flash/MTD/U-Boot/burla.

## 1) App existente

- **id**:
- **name**:
- **versão anterior → nova** (`version`):
- **kind** (mudou?): `ndk` / `app`
- **author/mantenedor**:
- **licença** (se mudou, informe):

## 2) Tipo de atualização (marque o que se aplica)

- [ ] Novo pacote local em `packages/<algo>.zip` (substituído/alterado)
- [ ] Nova URL externa HTTPS em `url` (ou troca de hospedagem)
- [ ] Bump de versão/changelog/descrição/avisos
- [ ] Correção de `size`/`md5`/`entry`/manifest
- [ ] Outro (descreva):

## 3) Mudanças concretas

| Campo | Antes | Depois |
|---|---|---|
| `version` | | |
| `url` | | |
| `package` | | |
| `size` | | |
| `md5` | | |
| `kind` | | |
| `target` | | |
| `requires_root` / `experimental` | | |

- **Arquivo alterado**: `packages/<algo>.zip` (se aplicável)
- **`index.json` atualizado** (incluindo `updated` YYYY-MM-DD): [ ] sim
- **Motivo/changelog** (o que mudou no app, correções, riscos novos):
- **Se URL externa mudou**: nova URL + tag/release/commit exato; CORS e download direto conferidos? [ ] sim
- **O pacote antigo foi removido/substituído?** Explique se o arquivo antigo continua em `packages/` (não deve ficar órfão sem referência).

## 4) Checklist de segurança e coerência

- [ ] `id` mantido (ou justificativa clara para renomear/remover o antigo).
- [ ] `size` e `md5` do ZIP local conferem com o arquivo novo (`stat -c%s`, `md5sum`).
- [ ] `url` relativa corresponde a `packages/<package>`; ZIP continua ≤ 32 MiB, sem symlink/path traversal/manifest fora da raiz.
- [ ] `kind` coerente com o manifest (`ndk` ⇔ `ndk_app_path` existente no ZIP).
- [ ] Descrição/avisos atualizados (experimental/PoC/ruim, root+superroot, risco, sem flash/MTD/U-Boot).
- [ ] O novo conteúdo não adiciona DRM/assinatura/firmware/flash/MTD/burla de terceiros, malware, backdoor ou coleta oculta.
- [ ] Nada de substituir apps/slots de sistema; `target` continua `auto` ou seguro justificado.
- [ ] Se trocou para URL externa: `package` local não ficou inconsistente e a URL é HTTPS direta com CORS `*` (CI não baixa URL externa).

## 5) Testes executados

- [ ] `python3 tools/validate_repo.py` passou (cole a saída).
- [ ] Testei a instalação/execução/remoção da nova versão na TV (modelo/firmware e resultado):
- [ ] Testei atualização por cima da versão anterior e `remove`/restore do slot:

```
# cole aqui a saída de python3 tools/validate_repo.py
```

## 6) Observações para revisão
