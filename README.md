# Wisecow on Kubernetes — AccuKnox QA Trainee Assignment

Containerisation and deployment of the [Wisecow](https://github.com/nyrahul/wisecow)
application on Kubernetes, with a GitHub Actions CI/CD pipeline and TLS
termination. This repository also contains the two Python scripts for
Problem Statement 2 (objectives 1 and 3).

## Repository layout

```
.
├── wisecow.sh                  # Wisecow application source (upstream)
├── Dockerfile                  # Container image for Wisecow
├── k8s/
│   ├── deployment.yaml         # Deployment (2 replicas, probes, resources)
│   ├── service.yaml            # LoadBalancer service exposing the app
│   └── ingress-tls.yaml        # HTTPS ingress with cert-manager TLS
├── .github/workflows/
│   └── ci-cd.yaml              # Build/push image, then deploy to Kubernetes
└── scripts/
    ├── system_health_monitor.py  # Problem Statement 2, Objective 1
    ├── log_file_analyzer.py      # Problem Statement 2, Objective 3
    └── sample_access.log         # Sample log used to demo the analyzer
```

## Problem Statement 1 — Wisecow on Kubernetes

### Run locally with Docker

```bash
docker build -t wisecow .
docker run -p 4499:4499 wisecow
# In another terminal:
curl http://localhost:4499
```

The response is an HTML page containing a fortune message rendered by
`cowsay`.

### Deploy to Kubernetes

```bash
# 1. Build and push the image (or let CI do it)
docker build -t <dockerhub-username>/wisecow:latest .
docker push <dockerhub-username>/wisecow:latest

# 2. Update the image name in k8s/deployment.yaml, then apply
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl get pods,svc -l app=wisecow
```

### TLS (challenge goal)

TLS is terminated at an NGINX Ingress with certificates issued automatically
by cert-manager:

```bash
# Install cert-manager and create a Let's Encrypt ClusterIssuer
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.14.4/cert-manager.yaml
kubectl apply -f k8s/ingress-tls.yaml
```

Update `wisecow.example.com` in `k8s/ingress-tls.yaml` to a real domain
pointing at the ingress controller, and HTTP requests are redirected to
HTTPS (`ssl-redirect: "true"`).

### CI/CD (challenge goal)

`.github/workflows/ci-cd.yaml` runs on every push to `main`:

1. **build-and-push** — builds the Docker image and pushes
   `<username>/wisecow:latest` and `<username>/wisecow:<commit-sha>` to
   Docker Hub.
2. **deploy** — applies the Kubernetes manifests with the new image tag and
   waits for the rollout to complete.

Required GitHub repository secrets:

| Secret | Purpose |
|---|---|
| `DOCKERHUB_USERNAME` | Docker Hub account name |
| `DOCKERHUB_TOKEN` | Docker Hub access token |
| `KUBE_CONFIG` | kubeconfig contents for the target cluster |

## Problem Statement 2 — Python scripts

### Objective 1: System Health Monitoring Script

```bash
python3 scripts/system_health_monitor.py
python3 scripts/system_health_monitor.py --cpu 80 --memory 80 --disk 85 --interval 60
```

Reports CPU, memory, and disk usage plus the top processes by CPU time. Any
metric above its threshold prints an alert and appends it to
`health_alerts.log`. Standard library only; reads `/proc` directly.

### Objective 3: Log File Analyzer

```bash
python3 scripts/log_file_analyzer.py scripts/sample_access.log
```

Parses Apache/Nginx combined-format access logs and reports total requests,
status-code breakdown (including 404 count), most requested pages, top
visitor IPs, and requests per hour.

## Testing

Manual test cases for the deployment and both scripts are documented in
`TEST_CASES.md`.
