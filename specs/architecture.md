# Arquitetura de referência

## Fluxo lógico

1. AWS DMS replica alterações do banco fonte para um prefixo S3 de landing, particionado por schema/tabela e data.
2. Uma etapa de ingestão com AWS Glue/Spark lê arquivos DMS e grava tabelas Iceberg em S3 Tables.
3. Airflow é executado como serviço containerizado em ECS e agenda o pipeline.
4. Cosmos converte modelos dbt em tasks/TaskGroups visíveis no DAG.
5. dbt lê a camada de tabelas no catálogo Athena e produz modelos analíticos Iceberg.
6. Athena consulta os modelos; Metabase acessa Athena com identidade e driver configurados pelo operador.

## Componentes e limites

| Componente | Responsabilidade | Fronteira |
|---|---|---|
| DMS | CDC da origem até landing S3 | Não é o writer direto do S3 Tables neste desenho |
| S3 landing | Arquivos brutos e replay | Retenção e lifecycle definidos por ambiente |
| Ingestão | Converter/registrar dados landing no catálogo S3 Tables | Implementação varia por formato e origem |
| Airflow/ECS | Agendamento, dependências, retries e observabilidade | Sem transformação SQL dentro do DAG |
| Cosmos/dbt | Grafo de transformação e testes | dbt executado em container versionado no ECS |
| S3 Tables/Iceberg | Armazenamento analítico gerenciado | Validar permissões/catálogo e suporte do adapter |
| Athena | SQL interativo e backend de consulta | Workgroup e localização de resultados próprios |
| Metabase | Consumo BI | Rede privada e credenciais IAM/secret manager |

## Execução no ECS

Neste scaffold, o container de Airflow no ECS também contém dbt e Cosmos executa os modelos nesse ambiente. Isso mantém o exemplo pequeno. Para isolamento/escalabilidade, pode-se mudar a execução para tasks ECS separadas, registrando a decisão em ADR e ajustando o modo de execução do Cosmos. Uma instalação real precisa escolher metadatabase, scheduler/webserver, executor, rede, balanceador, autoscaling, logs, secrets e estratégia de deploy. O scaffold não provisiona esses componentes integralmente.

## Contrato de dados

- Landing preserva os arquivos produzidos pelo DMS para replay.
- Modelos dbt têm nomes e schemas estáveis, descrições e testes de chave/nulidade adequados.
- Dados incrementais definem chave de merge, coluna de ordenação/CDC e política de deletes.
- Mudança incompatível de schema requer plano de migração e ADR se alterar contratos de consumo.

## Falhas e recuperação

DAGs devem ser idempotentes, limitar retries e distinguir falha transitória de erro de dados. Backfills são explícitos, limitados por intervalo e não sobrescrevem landing. Alarmes e runbooks de produção ficam fora do escopo deste scaffold.
