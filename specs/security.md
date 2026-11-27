# Segurança

- IAM least privilege para DMS, Airflow, tasks dbt, Athena e Metabase; papéis separados por função.
- Criptografar S3, S3 Tables, logs e resultados Athena com KMS conforme política do ambiente.
- Manter ECS, bancos, endpoints e Metabase em sub-redes privadas; egress controlado.
- Segredos em AWS Secrets Manager/SSM SecureString; nunca em Git, imagem, DAG, log ou state Terraform.
- Terraform state remoto com criptografia, versionamento e locking; acesso restrito e auditoria.
- Habilitar bloqueio de acesso público no S3 e políticas explícitas para buckets e table buckets.
- Aplicar retenção e mascaramento conforme classificação de dados; logs não devem registrar payloads sensíveis.
- GitHub Actions recebe acesso AWS via OIDC e role limitada; não armazenar access keys estáticas.
- Proteger branches, exigir revisão e checks antes de merge. `plan` em PR; `apply` somente por fluxo protegido e aprovação operacional.
- Rotacionar credenciais/keys e revisar CloudTrail, CloudWatch e findings de segurança.
