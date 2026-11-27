# Instruções para agentes de código

Este arquivo contém instruções operacionais para Codex e outros agentes que leem `AGENTS.md`. Ele não substitui a constituição do projeto.

## Contexto do projeto

- Exemplo didático de Spec-Driven Development para uma plataforma AWS de dados.
- Princípios obrigatórios: [`specs/constitution.md`](specs/constitution.md).
- Fases e artefatos do processo: [`specs/sdd-workflow.md`](specs/sdd-workflow.md).
- Arquitetura, stack, segurança e padrões ficam em `specs/`.

## Como trabalhar

1. Antes de alterar comportamento, leia a constituição e aplique o fluxo SDD na proporção definida em `specs/sdd-workflow.md`.
2. Atualize a especificação/ADR antes do código quando uma decisão, requisito, contrato ou padrão mudar.
3. Mantenha alterações pequenas; não crie documentos cerimoniais para correções triviais ou documentação sem mudança de comportamento.
4. Nunca inclua credenciais, dados reais, ARNs de conta ou state Terraform no repositório.
5. Não execute deploy, `terraform apply` ou ações em contas externas como parte do exemplo sem solicitação explícita.
6. Ao concluir, informe arquivos alterados, validações realmente executadas e limitações restantes. Não diga que algo foi testado se não foi.

## Referências rápidas

- DAGs: `airflow/dags/`
- Projeto dbt: `dbt/`
- Infraestrutura: `terraform/`
- CI: `.github/workflows/`
- Especificações e ADRs: `specs/`
