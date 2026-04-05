FROM apache/airflow:latest

RUN pip install apache-airflow-providers-docker

# 1. Create local .env (DO NOT COMMIT)
cp .env.example .env
# Edit with real credentials

# 2. Create local dbt profile (DO NOT COMMIT)
cp custom_postgres/profiles.yml.example custom_postgres/profiles.yml
# Edit with real credentials

# 3. Install dependencies
pip install -r requirements.txt

# 4. Verify nothing sensitive gets committed
git status  # Should show no .env or profiles.yml
git diff --cached | grep -i password  # Should be empty

# 5. Push safely
git push origin main