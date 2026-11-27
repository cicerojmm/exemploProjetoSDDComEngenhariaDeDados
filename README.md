# SDD Data Platform — exemplo

Projeto didático de engenharia de dados orientado a **Spec-Driven Development (SDD)**. A especificação vive em `specs/`; código, infraestrutura e CI devem seguir essas decisões.

## Arquitetura de referência

```mermaid
flowchart LR
  DB[(Banco de origem)] --> DMS[AWS DMS CDC]
  DMS --> RAW[(S3 landing/raw)]
  RAW --> AF[Airflow no ECS]
  AF --> DBT[dbt + Cosmos]
  DBT --> ST[(S3 Tables / Iceberg)]
  ST --> ATH[Athena]
  ATH --> META[Metabase]
```

DMS aterrissa arquivos CDC em S3 convencional. Um job de ingestão promove esses arquivos para tabelas Iceberg no S3 Tables; dbt transforma e testa as tabelas analíticas. Não se deve assumir que o endpoint S3 do DMS escreve diretamente em S3 Tables. Metabase conecta ao Athena por driver/serviço compatível.

## Processo SDD

1. Leia [`AGENTS.md`](AGENTS.md) para instruções dos agentes e [`specs/constitution.md`](specs/constitution.md) para princípios do projeto.
2. Siga [`specs/sdd-workflow.md`](specs/sdd-workflow.md): Brainstorm → Plan → Design → Build → Test → Deploy → Maintain, pulando ou combinando etapas conforme o risco.
3. Consulte arquitetura, stack, segurança e padrões em [`specs/`](specs/); registre decisões arquiteturais duradouras em [`specs/adr/`](specs/).
4. Use `specs/changes/` para acompanhar iniciativas maiores. Mudanças pequenas podem registrar plano e evidências no PR.

## Estrutura

```text
specs/                 princípios, arquitetura, stack, segurança e padrões
specs/adr/             decisões arquiteturais
specs/changes/         templates e registros de mudanças SDD relevantes
AGENTS.md              instruções de trabalho para agentes de código
terraform/             esqueleto IaC, sem valores de conta/ambiente
airflow/dags/          orquestração de exemplo usando Cosmos
airflow/glue/          job Glue de ingestão do CDC normalizado para S3 Tables
dbt/                   projeto dbt mínimo para Athena
.github/workflows/     validações de pull request
```

## Limites deste exemplo

É um scaffold para discussão e aprendizado, não uma plataforma pronta para produção. Os módulos Terraform deixam recursos com dependências externas como contratos/tarefas; complete-os por ambiente, valide permissões e confirme compatibilidade do catálogo S3 Tables com o adapter dbt escolhido antes de aplicar. Nenhum `terraform apply` é executado pela CI.

Consulte [`specs/architecture.md`](specs/architecture.md) para os limites de componentes e [`specs/adr/0001-reference-data-platform.md`](specs/adr/0001-reference-data-platform.md) para as decisões registradas.

O exemplo de vendas trimestrais está especificado em [`SPEC-001`](specs/changes/SPEC-001.md). A DAG exige um Glue job pré-criado e Airflow Variables descritas nessa spec; os valores de conta e ambiente não são fornecidos aqui.
