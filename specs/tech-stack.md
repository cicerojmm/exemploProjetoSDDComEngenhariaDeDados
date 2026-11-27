# Stack tecnológica

## Baseline do exemplo

As versões abaixo são uma linha de base ilustrativa. Antes de uso real, atualizar conjuntamente e testar compatibilidade entre Airflow, provider AWS, Cosmos e dbt.

| Tecnologia | Baseline |
|---|---|
| AWS | DMS, ECS/Fargate, S3, S3 Tables, Athena, Glue Data Catalog, Glue 5.0+ |
| Terraform | >= 1.6, < 2.0 |
| Python | 3.11 |
| Apache Airflow | 2.10.x |
| Amazon provider | 9.x |
| Astronomer Cosmos | 1.x |
| dbt Core | 1.12.x (S3 Tables catalogs) |
| dbt-athena | >= 1.11.1 (S3 Tables catalog support) |
| SQL | Athena engine version 3 |
| CI | GitHub Actions, versões de actions fixadas por SHA em produção |

## Resolução de dependências

- Usar constraints oficiais correspondentes à versão exata do Airflow na imagem final.
- Fixar dependências Python e imagem de container por digest na publicação.
- Não atualizar Airflow/providers/Cosmos/dbt isoladamente sem validar parsing do DAG e execução do adapter.
- A versão de Terraform e os providers devem ser bloqueados em `terraform/.terraform.lock.hcl` quando o projeto passar a conter módulos executáveis.

## Compatibilidade a validar

Confirme que a versão/região escolhida suporta a integração S3 Tables–Athena desejada e que o adapter dbt grava corretamente no catálogo e nas tabelas Iceberg. O scaffold apresenta o padrão, não certifica a matriz de compatibilidade.
