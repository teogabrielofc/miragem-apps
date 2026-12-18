# Pull Request — Miragem Apps

Obrigado por contribuir! Este repositório é o catálogo consumido pela aba
**Loja** do gerenciador Miragem. Os apps são **experimentais / PoC / ruins** e
rodam com **root + superroot** na TV: revise os avisos e nunca inclua
DRM, assinatura, firmware, flash/MTD/U-Boot ou burla de terceiros.

## Escolha o template certo

Ao abrir o PR, selecione o template no link (adicione `?template=...` à URL) ou
copie o conteúdo do arquivo correspondente em `.github/PULL_REQUEST_TEMPLATE/`:

| Tipo de contribuição | Template |
|---|---|
| Novo app hospedado aqui (`packages/<algo>.zip` + `index.json`) | [`novo_app_interno.md`](?template=novo_app_interno.md) |
| Novo app hospedado no repo do próprio autor (URL externa HTTPS) | [`app_externo_url.md`](?template=app_externo_url.md) |
| Atualizar app existente (versão, pacote, URL, descrição/hashes) | [`atualizar_app.md`](?template=atualizar_app.md) |
| Corrigir, deslistar ou remover app (motivo/segurança) | [`correcao_remocao.md`](?template=correcao_remocao.md) |

> Dica: abra o PR com
> `https://github.com/teogabrielofc/miragem-apps/compare/main...SEU_BRANCH?expand=1&template=novo_app_interno.md`
> (trocando o nome do template conforme a tabela).

Leia o **[CONTRIBUTING.md](../CONTRIBUTING.md)** e o
**[docs/APP-SCHEMA.md](../docs/APP-SCHEMA.md)** antes de enviar.

## Checklist geral (preencha mesmo que use um template específico)

- [ ] Meu PR se encaixa em **um** dos tipos acima e eu usei o template certo.
- [ ] Rodei `python3 tools/validate_repo.py` na raiz e passou sem erros.
- [ ] Se mexi em `packages/` e/ou `index.json`, os hashes/tamanhos/URLs estão coerentes e o CI vai validar.
- [ ] Não alterei `channel/` nem criei site/página estática (`index.html` etc.).
- [ ] Descrevi a origem/licença do app e dos binários (sem DRM/assinatura/firmware/flash/MTD/burla).
- [ ] Os avisos deixam claro: experimental/PoC, root+superroot, risco de travar/bagunçar a sessão e uso por conta e risco.
- [ ] Não incluí dados pessoais, credenciais, chaves ou exploits funcionais.

## Descrição do PR

<!-- O que muda, por quê, e qual app/id é afetado. -->

## Evidências de teste

<!-- Ex.: saída de `python3 tools/validate_repo.py`, md5sum/stat do ZIP, teste na TV (modelo/firmware), screenshots. -->

## Observações para o maintainer

<!-- Qualquer coisa que exija revisão manual (ex.: URL externa, binário fechado, mudança de aviso). -->
