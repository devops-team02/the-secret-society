# The Node Exporter
Its a tool that collects host metrics.
It operates on localhost:9100 where you can view metrics
With our current implementation it will return the Linux WSL2 metrics, not specific conainer metrics.
But it can be still usefull especially if we migrate to AWS EC2 in the future.

# The cAdvisor
Its a tool that collects container metrics.
It operates on localhost:8080 where you can view metrics
It autodetects containers so you don't have to configure anything additionaly when we introduce more containers.

# How to run
Both containers will run after regular 'docker compose up -d', nothing else is needed.
It is implemented through "include" command in docker-compose.yml file.
