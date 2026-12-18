# PR — Novo app hospedado neste repositório

> Template: `novo_app_interno.md`. Use quando o ZIP do app vai ficar em
> `packages/<algo>.zip` **neste** repositório e a entrada no `index.json` usa
> `url` relativa.
>
> **Segurança:** apps da Loja rodam com **root + superroot** na TV. Só envie
> código/binários que você tem direito de distribuir, sem DRM/assinatura,
> firmware, flash/MTD/U-Boot, malware ou burla de terceiros. Nada de substituir
> slots/apps de sistema.

## 1) Dados do app

- **id** (regex `^[A-Za-z0-9._-]{1,63}$`, único, estável):
- **name**:
- **subtitle**:
- **version** (ex.: `1.0.0`):
- **kind** (`ndk` se o manifest tiver `ndk_app_path`; senão `app`):
- **author / mantenedor**:
- **licença do app** (e dos binários/assets):
- **fonte/código** (URL do repo/fonte, ou justificativa se binário fechado):
- **manifest**: `title=...` e, se `kind: ndk`, `ndk_app_path=...`
- **entry** (arquivo executável/principal dentro do ZIP, se aplicável):
- **target**: `auto` (padrão) ou slot numérico seguro justificado:
- **requires_root**: `true`/`false` — **experimental**: `true`/`false`

## 2) Pacote e entrada no catálogo

- **Arquivo**: `packages/<algo>.zip` (somente letras/números/`. _ -`, sem diretórios)
- **URL relativa no index.json**: `packages/<algo>.zip`
- **Tamanho em bytes (`size`)**: <!-- stat -c%s packages/<algo>.zip -->
- **MD5 (`md5`)**: <!-- md5sum packages/<algo>.zip -->
- **kind coerente com o manifest?** [ ] sim — `ndk` tem `ndk_app_path` apontando para arquivo existente no ZIP; `app` não tem `ndk_app_path`.
- **Alterei `index.json`** adicionando a entrada e atualizando `updated` (YYYY-MM-DD): [ ] sim
- **ZIP ≤ 32 MiB**, sem symlinks, sem path traversal (`..`, caminho absoluto), sem entradas duplicadas/criptografadas: [ ] sim
- **Pacotes existentes (`doom.zip`, `miragem-ndk.zip`) intactos** (a menos que o PR seja de atualização deles): [ ] sim

## 3) Descrição e avisos (obrigatórios)

- **description** (deve dizer que é experimental/PoC/ruim e o que funciona/não funciona):
- **warning** (deve citar root+superroot, risco de travar/bagunçar a sessão, uso por conta e risco, nada de flash/MTD/U-Boot):
- **target_hint** (opcional; explique slot oculto/restauração se aplicável):

## 4) Checklist de segurança e conformidade

- [ ] O app é meu ou tenho licença/permissão para redistribuir o ZIP e todos os binários/assets (incluindo WAD/libs de terceiros).
- [ ] Não contém DRM, assinatura, patch de firmware, flash/MTD/U-Boot, burla de assinatura de terceiros ou credenciais.
- [ ] Não contém malware, backdoor, mineração, exfiltração de dados nem coleta oculta.
- [ ] Não substitui nem corrompe slots/apps de sistema; `target` é `auto` ou seguro/justificado.
- [ ] Root/superroot é necessário e está explicado? [ ] sim (ou justifique por que não)
- [ ] Nada de conteúdo comercial/pago/DRM de terceiros.
- [ ] Os avisos deixam claro o risco para quem instalar.

## 5) Testes executados

- [ ] `python3 tools/validate_repo.py` passou na raiz do repo (cole a saída abaixo).
- [ ] `unzip -t packages/<algo>.zip` OK e `unzip -p packages/<algo>.zip manifest` conferido.
- [ ] Testei instalar/rodar/remover na TV (informe modelo/firmware e o que funcionou):
- [ ] Testei `remove`/restore do slot, se aplicável:

```
# cole aqui a saída de python3 tools/validate_repo.py
```

## 6) Observações para revisão

<!-- Limitações conhecidas, dependências, créditos, dúvidas. -->
