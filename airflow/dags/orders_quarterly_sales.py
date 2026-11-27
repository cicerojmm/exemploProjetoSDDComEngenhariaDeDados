"""Pipeline de exemplo para ingestão e vendas trimestrais de pedidos.

Airflow espera um manifesto no S3, dispara um Glue job para aplicar CDC
normalizado em S3 Tables e executa os modelos dbt via Cosmos.
"""

from datetime import datetime, timezone

from airflow import DAG
from airflow.providers.amazon.aws.sensors.s3 import S3KeySensor
from airflow.providers.amazon.aws.operators.glue import GlueJobOperator
from cosmos import DbtTaskGroup, ExecutionConfig, ProfileConfig, ProjectConfig
from cosmos.config import RenderConfig
from cosmos.constants import LoadMode, TestBehavior

DBT_PROJECT = "/opt/airflow/dbt"

with DAG(
    dag_id="orders_quarterly_sales",
    description="DMS landing -> Glue/S3 Tables -> dbt/Cosmos -> vendas trimestrais",
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    schedule="@daily",
    catchup=False,
    default_args={"owner": "data-platform", "retries": 2},
    max_active_runs=1,
    tags=["example", "sdd", "orders", "sales"],
) as dag:
    wait_for_dms_manifest = S3KeySensor(
        task_id="wait_for_dms_manifest",
        bucket_name="{{ var.value.orders_landing_bucket }}",
        bucket_key="{{ var.value.orders_landing_manifest_key }}",
        aws_conn_id="aws_default",
        mode="reschedule",
        timeout=60 * 60 * 12,
        poke_interval=60 * 5,
    )

    ingest_orders_to_s3_tables = GlueJobOperator(
        task_id="ingest_orders_to_s3_tables",
        job_name="sdd-orders-landing-to-s3tables",
        aws_conn_id="aws_default",
        script_args={
            "--S3_SOURCE_URI": "{{ var.value.orders_landing_uri }}",
            "--TABLE_BUCKET_NAME": "{{ var.value.orders_table_bucket }}",
            "--NAMESPACE": "{{ var.value.orders_table_namespace }}",
            "--AWS_ACCOUNT_ID": "{{ var.value.aws_account_id }}",
        },
        wait_for_completion=True,
        verbose=True,
    )

    transform_orders = DbtTaskGroup(
        group_id="dbt_orders",
        project_config=ProjectConfig(dbt_project_path=DBT_PROJECT),
        profile_config=ProfileConfig(
            profile_name="sdd_lakehouse",
            target_name="dev",
            profiles_yml_filepath=f"{DBT_PROJECT}/profiles.yml",
        ),
        execution_config=ExecutionConfig(dbt_executable_path="/usr/local/bin/dbt"),
        render_config=RenderConfig(
            load_method=LoadMode.DBT_LS,
            test_behavior=TestBehavior.AFTER_EACH,
        ),
    )

    wait_for_dms_manifest >> ingest_orders_to_s3_tables >> transform_orders
