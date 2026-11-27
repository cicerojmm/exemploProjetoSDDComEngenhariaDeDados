# Terraform scaffold

Esta pasta define a organização pretendida. Os módulos de rede, Airflow/ECS, DMS, S3 landing/S3 Tables e Athena ainda não estão implementados: cada um exige parâmetros e decisões de ambiente. Não execute `apply` até completar os módulos, state remoto, IAM e revisão de plano.

Próximo passo sugerido: entregar um módulo por ADR/spec com entradas/saídas documentadas e testes estáticos, mantendo recursos sem acesso público por padrão.
