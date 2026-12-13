from datetime import datetime
from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator

with DAG(
    dag_id="enrich_spotify_ts",
    start_date=datetime(2024, 1, 1),
    schedule="@hourly",
    catchup=False,
    tags=["spotify_ts", "enrich", "ai"],
    max_active_runs=1,
    doc_md="__doc__",
) as dag:

    enrich_tracks = BashOperator(
        task_id="enrich_tracks",
        bash_command="python /opt/airflow/ai/enrich_tracks.py",
    )

enrich_tracks