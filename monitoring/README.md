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
