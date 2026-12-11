# Wiremit Transfers Service

A RESTful API for managing customer money transfers to saved recipients. Built with Python, FastAPI and PostgreSQL.

## 1. Features

- Customer and recipient management through PostgreSQL.
- Create transfers to recipients belonging to a customer.
- Automatic transfer fee calculation.
- Retrieve individual transfers.
- Cancel pending transfers.
- List customer transfers with optional status filtering.
- Input validation and appropriate HTTP error responses.
- Automated tests using pytest.
- Docker support for running the API and database together.
- GitHub Actions continuous integration.

## 2. Business Rules

| Rule | Requirement |
|---|---|
| Minimum transfer | USD 10 |
| Maximum transfer | USD 1,000 |
| Transfer fee | 3% |
| Minimum fee | USD 2 |
| Customer payment | Transfer amount + fee |
| Initial status | PENDING |

Monetary values are stored using PostgreSQL NUMERIC to avoid floating-point rounding errors.

## 3. Technology Stack

- Python 3.10
- FastAPI
- PostgreSQL 16
- Psycopg2
- Pydantic
- Pytest
- Docker and Docker Compose
- GitHub Actions

## 4. Project Structure

```text
Wireremit_Prac/
├── .github/
│   └── workflows/
│       └── tests.yml
├── app.py
├── database.py
├── fee.py
├── transfer_service.py
├── schema.sql
├── queries.sql
├── test_api.py
├── test_fee_calculator.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## 5. Running with Docker (Recommended)

### Prerequisites

- Docker Desktop installed and running.
- Docker Compose available.

### Step 1: Configure environment variables

Copy `.env.example` to `.env`.

Set your database password in `.env`:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=wiremit
DB_USER=postgres
DB_PASSWORD=your_secure_password
```

Use your own secure password. Do not commit `.env` to GitHub.

### Step 2: Build and start the application

Run:

```bash
docker compose up --build
```

Docker Compose starts PostgreSQL and the FastAPI application. The database schema and sample data are loaded automatically when the PostgreSQL data volume is first initialised.

### Step 3: Access the application

API base URL:

`http://localhost:8000`

Interactive API documentation:

`http://localhost:8000/docs`

Health check:

`http://localhost:8000/health`

Expected health response:

```json
{
  "status": "ok"
}
```

### Step 4: Stop the application

```bash
docker compose down
```

This stops the containers while preserving the database volume.

To remove the database volume and its stored data as well:

```bash
docker compose down -v
```

**Warning:** This permanently deletes the Docker database data. The schema and sample data will be loaded again when a new volume is created.

## 6. Running Locally Without Docker

### Prerequisites

- Python 3.10
- PostgreSQL
- pip

### Step 1: Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 2: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 3: Configure the database

Create a PostgreSQL database named `wiremit`.

Execute `schema.sql` against the database to create the tables and insert sample data.

Configure your `.env` file with the database connection details.

### Step 4: Start the API

```bash
python -m uvicorn app:app --reload
```

Access the API at `http://127.0.0.1:8000`.

## 7. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API and database availability |
| POST | `/transfers` | Create a new transfer |
| GET | `/transfers/{id}` | Retrieve a transfer |
| PATCH | `/transfers/{id}/cancel` | Cancel a pending transfer |
| GET | `/customers/{id}/transfers` | List customer transfers |

### Create a transfer

Request:

```json
{
  "customerId": 1,
  "recipientId": 1,
  "amount": 100.00
}
```

Expected successful response: HTTP 201.

```json
{
  "id": 12,
  "customer_id": 1,
  "recipient_id": 1,
  "amount": "100.00",
  "fee": "3.00",
  "total": "103.00",
  "status": "PENDING"
}
```

### Filter transfers by status

```text
GET /customers/1/transfers?status=PENDING
```

Supported statuses:

- PENDING
- PAID
- FAILED
- CANCELLED

## 8. Error Handling

The API returns appropriate HTTP status codes:

| Status code | Meaning |
|---|---|
| 200 | Successful retrieval or cancellation |
| 201 | Transfer successfully created |
| 400 | Invalid input or business rule violation |
| 404 | Transfer or customer not found |
| 409 | Transfer cannot be cancelled because it is not pending |
| 503 | Database unavailable during health check |

## 9. Running Automated Tests

Activate the virtual environment and run:

```bash
python -m pytest -v
```

The test suite covers transfer creation, transfer retrieval and fee calculation, including invalid inputs.

## 10. Continuous Integration

GitHub Actions is configured in:

`.github/workflows/tests.yml`

The workflow automatically installs project dependencies and runs pytest when code is pushed or a pull request targets the `main` or `master` branch.

## 11. Database Design

The application uses three main PostgreSQL tables:

- **customers:** Stores customer information.
- **recipients:** Stores recipients associated with customers.
- **transfers:** Stores transfer amounts, fees, totals, statuses and timestamps.

The database uses primary keys, foreign keys, constraints and indexes to maintain data integrity and support efficient queries.

## 12. Future Improvements

- Customer authentication and authorisation.
- Integration with actual payment providers.
- Transfer notifications.
- Transaction history and reporting.
- Improved monitoring and logging.
- Deployment to a cloud hosting platform.

---

**Project:** Wiremit Transfers Service  
**Backend:** Python / FastAPI  
**Database:** PostgreSQL  
**Testing:** Pytest

PREFERRED DISCIPLINE: DATA
I chose Data as my preferred discipline because I am passionate about using data to solve real-world problems and support informed decision-making. During my eight-month internship in the Business Intelligence team at Econet, I gained practical experience working with data using tools such as Power BI, Excel, Oracle and Cloudera Data Platform. I participated in data analysis, data validation, report generation and dashboard development, which helped me appreciate how valuable accurate and well-organised data is to an organisation.

Additionally, my Honours degree in Cloud Computing and Internet of Things has given me a technical foundation in databases, information systems and data management. I am particularly interested in developing my skills in data analytics, SQL, data engineering and business intelligence.

I believe the Data discipline will allow me to build on my existing experience, strengthen my technical abilities and contribute to transforming raw data into meaningful insights that drive business decisions.
