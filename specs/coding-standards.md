# Padrões de desenvolvimento

## Geral

- Mudanças de comportamento começam por spec atualizada e critérios de aceite testáveis.
- Nomes em inglês no código; documentação explicativa pode ser em português.
- Evitar segredos, nomes de conta, ARNs e identificadores de ambiente hardcoded.
- Funções pequenas, logs estruturados e mensagens sem dados pessoais.

## Python/Airflow

- DAGs declarativas; sem chamadas AWS ou consultas em tempo de importação.
- `start_date` timezone-aware, `catchup=False` por padrão, retries e timeout explícitos.
- Tasks idempotentes; parâmetros externos via Connections/Variables ou secrets backend.
- Não transferir datasets grandes via XCom.

## dbt/SQL

- Modelos em `models/<camada>/`, nomes `snake_case`, descrições em YAML.
- Preferir modelos incrementais quando há chave e watermark confiáveis.
- Testar chaves e campos obrigatórios; documentar semântica e granularidade.
- Evitar `SELECT *` em modelos publicados e filtros não sargáveis.

## Terraform

- Recursos nomeados e tags `project`, `environment`, `managed_by`.
- Sem credenciais ou state local commitado. Revisar plano e controlar mudanças destrutivas.
- Validar `fmt`, `init -backend=false` e `validate` quando a configuração estiver completa.

## Pull request

Incluir contexto, spec/ADR relacionada, critérios de aceite, validações e limitações. O checklist está em `.github/pull_request_template.md`.
