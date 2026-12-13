from datetime import datetime
from airflow import DAG
from airflow.providers.amazon.aws.sensors.sqs import SqsSensor
from airflow.providers.standard.operators.bash import BashOperator


DBT_DIR = '/opt/airflow/dbt_venv/bin/dbt'
DBT_PROJECT_DIR = '/opt/airflow/dbt/spotify_ts'
DBT_PROFILES_DIR = '/home/airflow/.dbt'
SQS_QUEUE_URL = 'https://sqs.us-east-2.amazonaws.com/047719649991/spotify-airflow-events'



with DAG (
    dag_id = "spotify_ts_batch",
    start_date=datetime(2024, 1, 1),
    schedule=None, # @continuous
    catchup=False,
    tags=["spotify_ts","batch","dbt", "aws_sensor"],
    max_active_runs=1,
    doc_md="__doc__"
) as DAG:

    # wait_for_s3_event = SqsSensor(
    #     task_id="wait_for_s3_event",
    #     sqs_queue=SQS_QUEUE_URL,
    #     aws_conn_id="aws_default",
    #     region_name="us-east-2",
    #     max_messages=1,
    #     wait_time_seconds=20,
    #     poke_interval=30,
    #     timeout=604800,
    # )
    
    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"{DBT_DIR} build --exclude tag:ai --project-dir {DBT_PROJECT_DIR} --profiles-dir {DBT_PROFILES_DIR}"
    )
    
    # enrich_tracks = BashOperator(
    #     task_id="enrich_tracks",
    #     bash_command=f"python opt/airflow/ai/enrich_reviews.py"
    # )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=f"{DBT_DIR} test --project-dir {DBT_DIR} --profiles-dir {DBT_PROFILES_DIR}"
    )

    dbt_update_docs = BashOperator(
        task_id="dbt_docs_generate",
        bash_command=f"{DBT_DIR} docs generate --project-dir {DBT_DIR} --profiles-dir {DBT_PROFILES_DIR}"
    )

dbt_build >> [dbt_test, dbt_update_docs]


