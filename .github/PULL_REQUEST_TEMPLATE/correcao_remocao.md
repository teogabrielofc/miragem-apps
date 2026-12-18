# PR — Corrigir, deslistar ou remover app

> Template: `correcao_remocao.md`. Use para corrigir metadados/hashes/URL,
> deslistar (remover do `index.json`) ou remover um app/pacote do catálogo,
> inclusive por motivo de segurança. Para vulnerabilidades com exploit ativo,
> evite publicar payload funcional no PR/issue pública; descreva o impacto e
> peça revisão/remoção ao maintainer (`@teogabrielofc`).

## 1) App afetado

- **id**:
- **name / versão atual**:
- **Onde está listado**: `index.json` / `packages/<arquivo>.zip` / URL externa
- **Quem está solicitando** (autor, usuário, maintainer):

## 2) Tipo de pedido

- [ ] Correção de metadado (descrição/aviso/versão/target/kind/entry)
- [ ] Correção de hash/tamanho/URL quebrada
- [ ] Deslistar do catálogo (manter ou não o ZIP no repo?)
- [ ] Remover app e pacote do repo
- [ ] Remoção emergencial por segurança (malware, DRM, firmware/flash, conteúdo proibido, URL comprometida)
- [ ] Outro (descreva):

## 3) Motivo e evidências

- **Motivo detalhado** (o que está errado, desde quando, impacto para quem instalou):
- **Evidências** (links, hashes, logs, commits; sem dados pessoais/credenciais/exploits funcionais):
- **Ação proposta**:
  - [ ] Remover a entrada de `index.json` e atualizar `updated`
  - [ ] Apagar `packages/<arquivo>.zip` (somente se nenhuma entrada usar o arquivo)
  - [ ] Corrigir campos específicos (liste antes → depois)
  - [ ] Trocar/remover URL externa
  - [ ] Avisar usuários/autores (se aplicável)
- **Algum usuário corre risco imediato?** [ ] sim / [ ] não — detalhe:

## 4) Checklist

- [ ] Rodei `python3 tools/validate_repo.py` e passou (se o PR altera `index.json`/`packages/`).
- [ ] Se removi um app, não deixei referência órfã em `index.json` nem `packages/` sem uso (ou explique por que manter o arquivo).
- [ ] Se corrigi hash/tamanho/URL local, conferi o arquivo real e o manifest (`unzip -t`, `unzip -p ... manifest`, `md5sum`, `stat -c%s`).
- [ ] Se corrigi URL externa, ela é HTTPS direta com CORS e o conteúdo é o esperado (ou foi removida/deslistada).
- [ ] Não incluí exploit funcional, credenciais, dados pessoais ou conteúdo ilegal no PR.
- [ ] Descrição/avisos continuam deixando claro: experimental/PoC, root+superroot, risco, nada de flash/MTD/U-Boot.
- [ ] Não alterei `channel/` nem criei site/página estática.

## 5) Testes / validação

```
# cole aqui a saída de python3 tools/validate_repo.py (se aplicável)
```

## 6) Observações para o maintainer

<!-- Urgência, prazo, se é remoção temporária (deslistar) ou definitiva etc. -->
