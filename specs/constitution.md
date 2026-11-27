# Constituição do projeto

## Propósito

Demonstrar SDD em uma plataforma de dados AWS pequena: especificações revisáveis precedem código e infraestrutura.

## Princípios

1. **Specification first:** mudança começa com requisito, critérios de aceite e impacto nas specs.
2. **Reprodutibilidade:** versões e dependências são declaradas; deploy é revisável e automatizado.
3. **Separação de responsabilidades:** DMS captura; Airflow orquestra; dbt transforma; Athena consulta; Metabase apresenta.
4. **Dados em camadas:** landing imutável no S3; tabelas de consumo com schema, testes e ownership.
5. **Segurança por padrão:** menor privilégio, criptografia, segredos fora do Git e logs sem dados sensíveis.
6. **Mudanças pequenas:** cada PR deve ter escopo, validação e documentação suficientes para revisão independente.
7. **Decisões explícitas:** trade-offs estruturais são documentados em ADR; decisões substituídas mantêm histórico.

## Fluxo obrigatório de mudança

O processo detalhado está em [`sdd-workflow.md`](sdd-workflow.md). Brainstorm, Design, Deploy e Maintain são aplicados quando o tipo de mudança exige; Plan, Build e Test são proporcionais ao escopo e risco. Toda mudança de comportamento deve ter critérios de aceite e evidência de validação. Atualize specs e ADRs antes do Build quando os requisitos ou decisões permanentes mudarem.

## Não objetivos

Este repositório não provisiona uma conta AWS, não inclui credenciais, dados reais nem promete compatibilidade de produção sem validação por conta/região.
