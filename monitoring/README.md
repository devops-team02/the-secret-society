# The Node Exporter
Its a tool that collects host metrics.
It operates on localhost:9100 where you can view metrics
With our current implementation it will return the Linux WSL2 metrics, not specific conainer metrics.
But it can be still usefull especially if we migrate to AWS EC2 in the future.

# The cAdvisor
Its a tool that collects container metrics.
It operates on localhost:8080 where you can view metrics
It autodetects containers so you don't have to configure anything additionaly when we introduce more containers.

# Prometheus
It collects metrics from the exporters every 15 seconds and stores them for 15 days.
The UI is on http://localhost:9090, and the state of all targets is on http://localhost:9090/targets
Metrics are kept in the `prometheus_data` volume, so they survive restarts and `docker compose down`.
`docker compose down -v` deletes them.

To add a target, add a job to `prometheus/prometheus.yml` in the repo root and run `docker compose restart prometheus`.
Use the service name and the container port, for example `node-exporter:9100`.

# PostgreSQL exporter
It collects PostgreSQL metrics: status, connections and database size.
It connects with its own role that has only `pg_monitor` rights. The `postgres-exporter-init` container creates this role on every `docker compose up` and then exits, so "Exited (0)" is normal for it.
The login and password are `POSTGRES_EXPORTER_USER` and `POSTGRES_EXPORTER_PASSWORD` in `.env`.

# Nginx exporter
It collects metrics of the `loadbalancer`: status, connections and number of requests.
It reads `http://loadbalancer:8081/stub_status`. Port 8081 is open only inside the Docker network.
With no users the dashboard still shows about 0.17 requests per second. These are the healthcheck and the exporter itself.

Both exporters are shown on the "PostgreSQL and Nginx" dashboard in Grafana (`grafana/dashboards/postgres-nginx.json`).
After changing `loadbalancer/nginx.conf` run `docker compose up -d --build loadbalancer`.

# Alerts
Prometheus checks the rules from `prometheus/alerts.yml`. Alertmanager sends a message to Discord when a problem starts and when it is fixed.

- `ServiceDown`: a backend, mailer, PostgreSQL, Nginx or exporter is down for more than 1 minute
- `BackendErrors`: more than 5% of backend responses are 5xx for 5 minutes
- `EmailsNotSent`: the mailer could not send an email. It is fixed when there are no new errors for 5 minutes

To get the messages, add `DISCORD_WEBHOOK_URL` to your `.env`.

# Loki
It stores the logs of all services in one place. Grafana Alloy will send the logs to `http://loki:3100/loki/api/v1/push`.
Logs are kept for 7 days in the `loki_data` volume, so they survive restarts and `docker compose down`.
`docker compose down -v` deletes them.

To see the logs, open Grafana (http://localhost:3000) → Explore → choose the Loki data source, and filter by label:
- `{service="backend1"}`: one service from the compose files
- `{container="the-secret-society-mailer-1"}`: one container

The `service` and `container` labels are set by the sender (Alloy), Loki only stores them.
Configuration is in `loki/loki.yml` in the repo root. After changing it run `docker compose restart loki`.

# How to run
All containers will run after regular 'docker compose up -d', nothing else is needed.
It is implemented through "include" command in docker-compose.yml file.

# Grafana
Grafana shows the metrics from Prometheus on dashboards.
It runs on http://localhost:3000 after `docker compose up -d`.

## How to open the Containers dashboard
1. Add `GRAFANA_ADMIN_USER` and `GRAFANA_ADMIN_PASSWORD` to your `.env` (see `.env.example`)
2. Run `docker compose up -d`
3. Open http://localhost:3000 and log in with these values
4. Go to Dashboards → Containers

The dashboard shows CPU, memory, disk and network for each container.
Use the Container filter at the top to see one or more containers.

## How to change a dashboard
Dashboards and the Prometheus data source are loaded from files, so they can't be saved in the UI:
- Data source: `grafana/provisioning/datasources/prometheus.yml`
- Dashboards: `grafana/dashboards/*.json`

To change a dashboard: edit it in the UI → Save → Save JSON to file → replace the file in `grafana/dashboards/` → commit.

## Alloy Grafana(log collection)

Alloy finds running containers through the Docker socket and sends their logs to Loki.
Config: `monitoring/config.alloy`.

- Alloy UI: http://localhost:12345 (all components should be Healthy)
- Labels on every log line: `service` (compose service name) and `container` (container name)
- New containers are picked up automatically, so you don't need to restart Alloy

**View logs:** Grafana → Explore → Loki →
`{service="backend1"}`

**Troubleshooting:**
- Loki not in the Data sources list → `docker compose restart grafana`
- A service has no logs → it hasn't written anything yet; send it some traffic or restart it
