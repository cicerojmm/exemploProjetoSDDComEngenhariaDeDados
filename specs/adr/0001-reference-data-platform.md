# ADR-0001: Plataforma de dados de referência

- **Status:** Aceita para o exemplo
- **Data:** 2026-11-26

## Contexto

Precisamos de um exemplo que demonstre especificação antes de implementação usando serviços AWS gerenciados e tecnologias comuns de dados.

## Decisão

Usar DMS para replicação CDC em landing S3; uma etapa de ingestão promove dados a S3 Tables/Iceberg; Airflow em ECS orquestra dbt através do Cosmos; Athena consulta e Metabase apresenta.

## Consequências

- Responsabilidades e replay ficam explícitos entre landing e camada analítica.
- Há componentes operacionais relevantes no Airflow/ECS e no acesso ao Athena.
- Adapter dbt, catálogo e permissões devem ser testados para garantir gravação em S3 Tables.
- O scaffold pode ser revisado localmente sem conta AWS; deploy permanece trabalho futuro.

## Alternativas consideradas

- DMS gravando diretamente no destino analítico: descartado porque o fluxo de referência separa captura de CDC e promoção para tabela Iceberg.
- Transformação inteiramente em Glue: válida para outros casos, mas não demonstra dbt/Cosmos solicitado.
