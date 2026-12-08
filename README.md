# Wiremit Transfers API

A small first version of a USD transfers service. I focused on a clearly validated backend API, cent-accurate fees, database constraints, and repeatable local setup. The API uses PostgreSQL in Compose and SQLite by default for a quick local run and automated tests.

## Requirements

- Python 3.12 or newer for local use
- Docker and Docker Compose for the PostgreSQL setup

## Start with Docker

```sh
cp .env.example .env
docker compose up --build
```

On Windows PowerShell, use `Copy-Item .env.example .env` instead of `cp`. The database loads `schema.sql` and `seed.sql` on its first start. Open <http://localhost:8000/docs> for the interactive API documentation and <http://localhost:8000/health> for the health check. To reset the sample database, run `docker compose down -v` and start it again.

The example credentials are for local development only. Set a private `POSTGRES_PASSWORD` in `.env` before exposing the service outside your machine.

## Run locally without Docker

```sh
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
uvicorn app.main:app --reload
```

SQLite is created as `wiremit.db` in the current directory. For PostgreSQL, set `DATABASE_URL`, for example `postgresql+psycopg://user:password@localhost:5432/wiremit`.

## Run tests

```sh
pytest -q
```

The tests cover the five fee examples, cent rounding, invalid fees, API health, transfer creation, invalid amount handling, and cancellation.

## Try the API

With the Compose sample data, customer 1 owns recipient 1. Create a transfer:

```sh
curl -X POST http://localhost:8000/transfers -H 'Content-Type: application/json' -d '{"customerId":1,"recipientId":1,"amount":"100.00"}'
```

Try an invalid amount by changing it to `9.99`. To cancel a newly created transfer, use its returned ID:

```sh
curl -X PATCH http://localhost:8000/transfers/11/cancel
```

Run the three reporting queries in `queries.sql` against PostgreSQL. They show pending transfers older than an hour, this month's per-customer totals, and customers without transfers.

## Assumptions and design notes

- Fees equal 3% of the amount, rounded to the nearest cent using half-up rounding, with a USD 2.00 minimum. Monetary values use `Decimal` in application code and `NUMERIC(12,2)` in PostgreSQL.
- The amount bounds are inclusive. Malformed request fields are rejected by request validation; valid numeric amounts outside the bounds receive HTTP 400.
- A recipient must belong to the same customer as the transfer. The API validates this, and a composite database foreign key enforces it too.
- Query (b) totals all transfers created this month, regardless of status, because the brief does not specify a status filter.
- PostgreSQL initialization scripts run only when the database volume is first created.

## Next steps

Add authentication and authorization, migrations, idempotency keys, pagination, structured logging, and concurrency-safe cancellation. Expand API tests to cover recipient ownership, missing IDs, status filtering, non-pending cancellation, and database outages. Add a small client for the transfer flow.

## Submission note

Candidate: Ashley C Badza (`ashleybadza13@gmail.com`). This folder is ready to commit and push to a public GitHub, GitLab, or Bitbucket repository. Email the public repository URL to `hr@wiremit.com` with the subject `GT Practical: Ashley C Badza`. The destination repository link is still needed before the submission can be sent.
