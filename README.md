# Data Engineering Pipeline with Airflow, ELT, and dbt

A comprehensive data engineering project that demonstrates a complete ELT (Extract, Load, Transform) pipeline using Apache Airflow for orchestration, PostgreSQL databases, and dbt for data transformation.

## 🏗️ Architecture Overview

This project implements a modern data engineering pipeline with the following components:

### **Data Flow**
```
Source DB (PostgreSQL) → ELT Script → Destination DB (PostgreSQL) → dbt Transformations → Analytics
```

### **Services**
- **Airflow**: Workflow orchestration and scheduling
- **Source PostgreSQL**: Raw data storage (films, actors, ratings)
- **Destination PostgreSQL**: Transformed data warehouse
- **dbt**: Data transformation and modeling
- **Docker**: Containerized environment

### **Key Components**
- `airflow/dags/elt_dag.py`: Main DAG orchestrating the pipeline
- `elt/elt_script.py`: Python script for data extraction and loading
- `custom_postgres/`: dbt project with models and transformations
- `docker-compose.yaml`: Multi-service container setup

## 📋 Prerequisites

- **Docker & Docker Compose**: For running the entire stack
- **Python 3.12+**: For local development
- **Git**: For version control
- **4GB+ RAM**: Recommended for running all services

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/Niitiin1996/Data-Pipeline-Airflow-dbt.git
cd data-engineering-db
```

### 2. Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your preferred credentials (optional - defaults work)
nano .env
```

### 3. dbt Profile Setup
```bash
# Copy dbt profile template
cp custom_postgres/profiles.yml.example custom_postgres/profiles.yml

# Edit with your database credentials (optional - defaults work)
nano custom_postgres/profiles.yml
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Start the Pipeline
```bash
# Start all services
docker compose up -d

# Or use the convenience script
./start.sh
```

### 6. Access Services
- **Airflow UI**: http://localhost:8080 (admin/password)
- **Source DB**: localhost:5433
- **Destination DB**: localhost:5434

## 📊 Data Pipeline Details

### **Source Data**
The pipeline uses a sample movie database with:
- **Films**: Movie catalog with titles, release years, ratings
- **Actors**: Actor information
- **Film-Actors**: Many-to-many relationship between films and actors

### **ELT Process**
1. **Extract**: pg_dump from source PostgreSQL
2. **Load**: psql restore to destination PostgreSQL
3. **Transform**: dbt models create analytics-ready tables

### **dbt Models**
- `films.sql`: Cleaned film data
- `actors.sql`: Actor information
- `film_actors.sql`: Film-actor relationships
- `film_ratings.sql`: Rating analysis with custom macro
- `specific_movie.sql`: Filtered movie data

## 🔧 Configuration

### **Environment Variables**
Key variables in `.env`:
```bash
# Database Credentials
SOURCE_DB_PASSWORD=your_source_password
DESTINATION_DB_PASSWORD=your_destination_password
AIRFLOW_DB_PASSWORD=your_airflow_password

# Airflow Security
AIRFLOW_CORE_FERNET_KEY=your_generated_fernet_key
AIRFLOW_WEBSERVER_SECRET_KEY=your_generated_secret_key
```

### **Docker Services**
- **source_postgres**: Port 5433, database `source_db`
- **destination_postgres**: Port 5434, database `destination_db`
- **postgres**: Port 5432, Airflow metadata database
- **init_airflow**: One-time Airflow setup
- **webserver**: Airflow UI on port 8080
- **scheduler**: Airflow task scheduler

## 🏃‍♂️ Running the Pipeline

### **Via Airflow UI**
1. Open http://localhost:8080
2. Login: `airflow` / `password`
3. Enable the `elt_and_dbt` DAG
4. Trigger manually or wait for schedule

### **Via Docker Compose**
```bash
# Run specific services
docker compose up init_airflow -d  # Initialize Airflow
docker compose up webserver scheduler -d  # Start Airflow

# View logs
docker compose logs -f scheduler
```

### **Manual Execution**
```bash
# Run ELT script directly
docker compose run --rm elt python elt_script.py

# Run dbt commands
docker compose run --rm dbt run
docker compose run --rm dbt test
```

## 🔒 Security Measures

This project implements several security best practices:

### **Environment Variables**
- All credentials loaded from `.env` file
- No hardcoded passwords in code
- Separate environments for different stages

### **Git Security**
- `.gitignore` excludes sensitive files
- `.env.example` provides safe templates
- `profiles.yml.example` for dbt credentials

### **Docker Security**
- Non-root users where possible
- Network isolation between services
- No exposed secrets in images

### **Airflow Security**
- FERNET key for encryption
- Secret key for web server
- User authentication enabled

## 🧪 Testing & Validation

### **dbt Tests**
```bash
# Run all tests
docker compose run --rm dbt test

# Run specific model tests
docker compose run --rm dbt test --models films
```

### **Data Validation**
```bash
# Check source data
docker compose exec source_postgres psql -U postgres -d source_db -c "SELECT COUNT(*) FROM films;"

# Check destination data
docker compose exec destination_postgres psql -U postgres -d destination_db -c "SELECT COUNT(*) FROM films;"
```

### **Pipeline Monitoring**
- Airflow UI: Task status and logs
- Container logs: `docker compose logs -f`
- dbt logs: `custom_postgres/logs/`

## 🛠️ Development

### **Local Development**
```bash
# Install dbt locally
pip install dbt-postgres

# Configure dbt profile
cp custom_postgres/profiles.yml.example ~/.dbt/profiles.yml

# Run dbt commands
cd custom_postgres
dbt run
dbt test
```

### **Code Structure**
```
├── airflow/                 # Airflow configuration and DAGs
├── custom_postgres/         # dbt project
│   ├── models/             # dbt models
│   ├── macros/             # Custom dbt macros
│   └── profiles.yml        # dbt connection config
├── elt/                     # ELT scripts
├── source_db_init/          # Initial data setup
├── docker-compose.yaml      # Service orchestration
├── .env.example            # Environment template
└── SECURITY.md             # Security documentation
```

### **Adding New Models**
1. Create SQL file in `custom_postgres/models/`
2. Update `schema.yml` with tests
3. Run `dbt run` to test
4. Commit changes

## 📈 Monitoring & Logging

### **Airflow Monitoring**
- **Web UI**: http://localhost:8080
- **Logs**: `airflow/logs/` directory
- **Task Status**: Real-time pipeline monitoring

### **dbt Monitoring**
- **Run Results**: `custom_postgres/target/run_results.json`
- **Logs**: `custom_postgres/logs/dbt.log`
- **Documentation**: `dbt docs generate && dbt docs serve`

### **Database Monitoring**
```bash
# Check connections
docker compose exec destination_postgres psql -U postgres -d destination_db -c "SELECT * FROM pg_stat_activity;"

# Monitor table sizes
docker compose exec destination_postgres psql -U postgres -d destination_db -c "SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) FROM pg_tables WHERE schemaname = 'public';"
```

## 🚨 Troubleshooting

### **Common Issues**

**Airflow DAG not running:**
```bash
# Check scheduler status
docker compose logs scheduler

# Restart scheduler
docker compose restart scheduler
```

**Database connection errors:**
```bash
# Verify services are running
docker compose ps

# Check database logs
docker compose logs source_postgres
```

**dbt profile errors:**
```bash
# Validate profile
docker compose run --rm dbt debug

# Check network connectivity
docker compose exec dbt ping destination_postgres
```

### **Reset Everything**
```bash
# Stop and remove all containers
docker compose down -v

# Rebuild from scratch
docker compose up --build -d
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-model`
3. Make changes and test thoroughly
4. Commit with clear messages: `git commit -m "Add new film analytics model"`
5. Push to your fork: `git push origin feature/new-model`
6. Create a Pull Request

### **Guidelines**
- Follow existing code style
- Add tests for new models
- Update documentation
- Ensure security best practices
- Test in Docker environment before submitting

## 📚 Resources

- [Apache Airflow Documentation](https://airflow.apache.org/docs/)
- [dbt Documentation](https://docs.getdbt.com/)
- [Docker Compose](https://docs.docker.com/compose/)
- [PostgreSQL](https://www.postgresql.org/docs/)

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙋‍♂️ Support

For questions or issues:
1. Check the [Issues](https://github.com/Niitiin1996/Data-Pipeline-Airflow-dbt/issues) page
2. Review the `SECURITY.md` for security-related concerns
3. Create a new issue with detailed information

---

**Built with ❤️ for data engineering learning and demonstration**