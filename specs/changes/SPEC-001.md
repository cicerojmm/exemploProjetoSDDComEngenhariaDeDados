# SPEC-001: Ingestão e transformação de pedidos do ecommerce

- **Status:** Build
- **Tipo:** Nova DAG de dados
- **Referências:** [`specs/sdd-workflow.md`](../sdd-workflow.md), [`specs/architecture.md`](../architecture.md)

## Brainstorm

### Problema

Serão analisados dados de pedidos do ecommerce para avaliar o total de vendas por trimestre.

### Resultado desejado

Disponibilizar dados de pedidos confiáveis e testados em tabelas Iceberg no S3 Tables, consultáveis pelo Athena.

### Fluxo candidato

```text
Banco de origem
  → AWS DMS
  → S3 landing
  → DAG Airflow: detectar/validar arquivos e promover dados
  → dbt + Cosmos: transformar pedidos e executar testes
  → S3 Tables / Iceberg
  → Athena
```

Para este exemplo, AWS Glue/Spark faz a promoção da landing para S3 Tables. A implementação assume o contrato de entrada descrito na seção Design; adaptar o leitor ao formato real do DMS continua pendente.

### Escopo candidato

- Orquestrar uma carga de pedidos a partir dos dados já entregues pelo DMS no S3 landing.
- Validar a disponibilidade e a estrutura dos dados antes da transformação.
- Produzir uma tabela analítica de pedidos usando dbt/Cosmos.
- Executar testes de qualidade apropriados e deixar os dados consultáveis pelo Athena.

### Fora do escopo inicial

- Provisionar ou alterar a configuração do DMS e do banco de origem.
- Implantar a infraestrutura AWS completa.
- Publicar ou executar deploy em uma conta AWS.

## Perguntas para fechar o Brainstorm

1. **Origem:** qual banco e qual tabela/schema de pedidos o DMS replica? Os dados DMS no S3 estão em CSV, JSON ou Parquet?
2. **Ingestão:** qual tecnologia você quer usar para promover landing a S3 Tables: AWS Glue/Spark, Athena SQL/dbt, ou outra? A arquitetura atual cita Glue/Spark como possibilidade.
3. **Carga:** a DAG deve processar CDC incremental, carga completa, ou ambos? Como tratar atualizações e exclusões de pedidos?
4. **Modelo:** quais campos são importantes no pedido e qual é a chave única? Há campos de cliente ou pagamento que devem ser mascarados/excluídos?
5. **Agendamento:** a DAG será diária, acionada após chegada de arquivos, ou iniciada manualmente?
6. **Consumo:** qual tabela final espera consultar no Athena e qual granularidade deseja (uma linha por pedido, item do pedido, ou ambas)?

## Critérios de aceite candidatos

Os critérios abaixo orientam o exemplo. A regra de negócio e o contrato ainda são hipóteses, não decisões confirmadas para dados reais.

- A DAG só transforma dados quando a entrada esperada estiver disponível e passar pelas validações de schema e qualidade.
- Reprocessar o mesmo período não duplica pedidos nem altera resultados já publicados de forma inconsistente.
- Falhas de ingestão ou validação interrompem o fluxo antes da publicação da tabela analítica e ficam visíveis no Airflow.
- O modelo permite consultar total de vendas agrupado por trimestre no Athena.
- Para este exemplo, a regra provisória de vendas, granularidade e campo de data são documentados; para dados reais, devem ser confirmados com o responsável de negócio.

## Plan

### Escopo planejado

1. Validar o contrato dos arquivos/tabelas de pedidos que o DMS entrega no S3 landing.
2. Definir e implementar a etapa de ingestão da landing para uma camada Iceberg no S3 Tables.
3. Criar modelos dbt para padronizar pedidos e produzir uma visão/fato que permita calcular vendas por trimestre.
4. Orquestrar disponibilidade, ingestão, transformação e testes em uma DAG do Airflow usando Cosmos para os modelos dbt.
5. Registrar no projeto como consultar o resultado no Athena.

### Sequência de trabalho proposta

| Ordem | Entrega | Dependência |
|---|---|---|
| 1 | Fechar origem, formato, schema e semântica de vendas | **Pendente** para dados reais; no exemplo foram adotadas hipóteses |
| 2 | Escolher o mecanismo landing → S3 Tables e o padrão de atualização Iceberg | Escolhido para o exemplo: Glue/Spark + Iceberg Merge |
| 3 | Especificar contrato de dados, DAG, retries e idempotência | Especificação provisória registrada em Design |
| 4 | Implementar validação/ingestão e modelos dbt | Implementado como scaffold, sem execução em AWS |
| 5 | Integrar dbt ao DAG com Cosmos e configurar testes de qualidade | DAG usa Cosmos com `AFTER_EACH`; testes dbt ainda não foram executados |
| 6 | Validar reprocessamento e consulta trimestral no Athena | Pendente para a etapa Test e ambiente de validação |

### Dependências

- A tarefa DMS já deve entregar os dados de pedidos em um prefixo S3 identificável.
- Devem existir (ou ser definidos para o exemplo) catálogo, database/schema e permissões para S3 Tables e Athena.
- O ambiente de execução precisa ter acesso à landing, ao catálogo e ao destino, sem credenciais embutidas no código.
- O adapter dbt escolhido precisa suportar o modo de escrita/catálogo definido para as tabelas Iceberg.

### Riscos e perguntas bloqueadoras

- **Métrica ambígua:** “total de vendas” pode incluir ou excluir pedidos cancelados, descontos, frete e reembolsos. A regra altera o resultado trimestral.
- **Data de referência:** data de criação, pagamento ou conclusão do pedido pode alocar a venda em trimestres diferentes.
- **CDC e reprocessamento:** sem chave, ordenação de eventos e política de delete/atualização, não é possível garantir resultado correto após replay.
- **Ingestão para S3 Tables:** Glue foi escolhido para o exemplo; bucket, catálogo e permissões ainda dependem de configuração de ambiente.
- **Frequência:** o agendamento depende da frequência de chegada e do SLA dos arquivos DMS.

## Design

Como o comando Build foi solicitado antes de as perguntas de negócio serem respondidas, o protótipo usa as hipóteses abaixo para tornar o fluxo concreto. Elas precisam de confirmação antes de qualquer uso com dados reais.

| Tema | Hipótese didática |
|---|---|
| Entrada | Arquivos Parquet sob um prefixo S3, com uma linha por evento CDC e as colunas abaixo |
| Contrato | `order_id`, `order_created_at`, `order_total`, `order_status`, `updated_at`, `operation` |
| Operações CDC | `I`, `U`, `D`; eventos são ordenados por `updated_at`; conflito com timestamp igual falha a ingestão; deletes viram tombstones |
| Chave e granularidade | Uma linha por `order_id` na tabela `ecommerce.orders`; deletes ficam como tombstones e são filtrados do modelo analítico |
| Data do trimestre | `order_created_at` |
| Definição de venda | `order_status = 'PAID'`; soma de `order_total`, sem ajustes adicionais para frete, desconto, impostos ou reembolsos |
| Moeda | Assume-se uma única moeda no conjunto de entrada; não há conversão cambial |
| Agendamento | Diário, após a presença do manifesto configurado |
| Escrita | Glue 5+ usa integração S3 Tables/Glue Data Catalog; dbt-athena 1.11.1+ com dbt Core 1.12+ publica Iceberg no catálogo S3 Tables |

## Build

| Entrega | Arquivo | Estado/limite |
|---|---|---|
| DAG sensor → Glue → Cosmos/dbt | `airflow/dags/orders_quarterly_sales.py` | Implementada; espera Airflow Variables e um Glue job pré-criado |
| Leitura Parquet, validação e merge CDC para Iceberg | `airflow/glue/orders_landing_to_s3tables.py` | Script didático; depende de Glue 5+, integração do table bucket e IAM |
| Staging e fato de pedidos | `dbt/models/staging/`, `dbt/models/marts/fct_orders.sql` | Implementados conforme contrato hipotético |
| Agregado trimestral | `dbt/models/marts/agg_quarterly_order_sales.sql` | Soma pedidos `PAID` por trimestre de criação |
| Catálogo Athena S3 Tables | `dbt/catalogs.yml` | Requer substituir o table bucket de exemplo e criar namespace `ecommerce` |
| Dependências dbt | `specs/tech-stack.md`, `.github/workflows/validate.yml` | Atualizadas para o mínimo documentado para catálogos S3 Tables |

### Configuração externa esperada

- Airflow Variables: `orders_landing_bucket`, `orders_landing_manifest_key`, `orders_landing_uri` (prefixo do lote diário), `orders_table_bucket`, `orders_table_namespace`, `aws_account_id`.
- Glue job `sdd-orders-landing-to-s3tables` com script apontando para `airflow/glue/orders_landing_to_s3tables.py`, Glue 5+, formato Iceberg ativado (`--datalake-formats iceberg`) e role com permissões mínimas para a landing, S3 Tables e Glue Data Catalog.
- O script Glue cria o namespace S3 Tables `ecommerce`. O valor de `orders_table_namespace` precisa ser `ecommerce` até que o script e os modelos sejam generalizados juntos.
- Substituir `CHANGE-ME-table-bucket` em `dbt/catalogs.yml` e em `dbt/models/staging/sources.yml` pelo mesmo table bucket configurado no Airflow.
- Configurar `orders_landing_uri` para apontar somente para o lote CDC que corresponde ao manifesto encontrado; o scaffold não filtra arquivos automaticamente por intervalo lógico.
- dbt profile válido baseado em `dbt/profiles.example.yml`, sem credenciais no repositório.
- A imagem/deployment Airflow precisa instalar as versões de Airflow, provider AWS, Cosmos e dbt compatíveis descritas em `specs/tech-stack.md`.

## Decisões ainda abertas antes de uso real

1. Qual tabela/schema de origem e formato real dos arquivos do DMS?
2. Qual regra define o total de vendas e qual campo de data determina o trimestre?
3. A origem é CDC incremental, carga completa ou ambos? Qual chave identifica o pedido e como são representados updates/deletes?
4. A tabela de saída será uma linha por pedido, um agregado trimestral, ou os dois modelos?
5. O prefixo/manifesto, a tecnologia Glue e a frequência diária servem para o ambiente alvo?

O código não foi executado contra AWS e nenhuma DAG/dbt validação foi executada nesta etapa. A validação local/CI e a revisão das hipóteses pertencem à etapa Test.

Consulta esperada no Athena após execução bem-sucedida:

```sql
SELECT sales_quarter, paid_order_count, gross_sales_amount
FROM "s3tablescatalog/CHANGE-ME-table-bucket".ecommerce.agg_quarterly_order_sales
ORDER BY sales_quarter;
```
