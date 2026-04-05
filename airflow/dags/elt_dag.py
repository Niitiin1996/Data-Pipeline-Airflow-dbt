from datetime import datetime, timedelta
from airflow import DAG
from docker.types import Mount
# Standard operators are built into core in 2.x
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator

# Docker operator is in the docker provider
from airflow.providers.docker.operators.docker import DockerOperator
import subprocess

#default arguments for the DAG
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
}

def run_elt_script():
    script_path = '/opt/airflow/elt/elt_script.py'
    result = subprocess.run(['python', script_path], capture_output=True, text=True)
    if result.returncode != 0:
        raise Exception(f"ELT script failed with error: {result.stderr}")
    else:
        print(f"ELT script output: {result.stdout}")

dag = DAG(
    'elt_and_dbt',
    default_args=default_args,
    description='A DAG to run ELT script and dbt transformations',
    start_date=datetime(2026, 3, 8),
    catchup=False,

)

t1 = PythonOperator(
    task_id='run_elt_script',
    python_callable=run_elt_script,
    dag=dag
)
project_root = "/home/niitiin/projects/data_engineering_db"

t2 = DockerOperator(
    task_id='dbt_run',
    image='ghcr.io/dbt-labs/dbt-postgres:1.4.7',
    command=[
        "run",
        "--profiles-dir",
        "/dbt",
        "--project-dir",
        "/dbt"
    ],
    auto_remove='success',
    docker_url='unix://var/run/docker.sock',
    network_mode='data_engineering_db_elt_network',
    mounts=[
        Mount(source=f"{project_root}/custom_postgres", target='/dbt', type='bind')
    ],
    dag=dag
)

t1 >> t2