import subprocess
import time
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def wait_for_postgres(host, max_retries=5, delay=5):
    retries = 0
    while retries < max_retries:
        try:
            result = subprocess.run(['pg_isready', '-h', host], check=True, capture_output=True, text=True)

            if "accepting connections" in result.stdout:
                print(f"PostgreSQL is ready on {host}")
                return True
            
        except subprocess.CalledProcessError as e:
            print(f"PostgreSQL is not ready on {host}")
            retries += 1
            print(
                f"Retrying in {delay} seconds... (Attempt {retries}/{max_retries})"
            )
            time.sleep(delay)
    
    print("Max retries reached. PostgreSQL is not ready.")
    return False

if not wait_for_postgres(host=os.getenv('SOURCE_DB_HOST', 'source_postgres')):
    exit(1) 

print("Starting ETL process...")

# Configuration for the source postgres database
source_config = {
    "dbname": os.getenv('SOURCE_DB_NAME', 'source_db'),
    'user': os.getenv('SOURCE_DB_USER', 'postgres'),
    'password': os.getenv('SOURCE_DB_PASSWORD', 'secret'),
    "host": os.getenv('SOURCE_DB_HOST', 'source_postgres'),
}

# Configuration for the target postgres database
destination_config = {
    'dbname': os.getenv('DESTINATION_DB_NAME', 'destination_db'),
    'user': os.getenv('DESTINATION_DB_USER', 'postgres'),
    'password': os.getenv('DESTINATION_DB_PASSWORD', 'secret'),
    # Use the service name from docker-compose as the hostname
    'host': os.getenv('DESTINATION_DB_HOST', 'destination_postgres')
}

# Use pg_dump to dump the source database to a SQL file
dump_command = [
    'pg_dump',
    '-h', source_config['host'],
    '-U', source_config['user'],
    '-d', source_config['dbname'],
    '-f', 'data_dump.sql',
    '-w'  # Do not prompt for password
]

# Set the PGPASSWORD environment variable to avoid password prompt
subprocess_env = dict(PGPASSWORD=source_config['password'])

# Execute the dump command
subprocess.run(dump_command, env=subprocess_env, check=True)

# Use psql to load the dumped SQL file into the destination database
load_command = [
    'psql',
    '-h', destination_config['host'],
    '-U', destination_config['user'],
    '-d', destination_config['dbname'],
    '-a', '-f', 'data_dump.sql'
]

# Set the PGPASSWORD environment variable for the destination database
subprocess_env = dict(PGPASSWORD=destination_config['password'])

# Execute the load command
subprocess.run(load_command, env=subprocess_env, check=True)

print("Ending ELT script...")
