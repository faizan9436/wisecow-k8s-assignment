# Test Cases — AccuKnox QA Trainee Assignment

Candidate: Faizan Khurshid
Scope: Wisecow containerisation/Kubernetes deployment (Problem Statement 1)
and the two Python scripts (Problem Statement 2, Objectives 1 and 3).

## A. Docker image

| ID | Test case | Steps | Expected result |
|---|---|---|---|
| TC-D1 | Image builds successfully | `docker build -t wisecow .` | Build completes without errors; image `wisecow` exists |
| TC-D2 | Container starts and serves HTTP | `docker run -p 4499:4499 wisecow`, then `curl http://localhost:4499` | HTTP 200 response containing cowsay-rendered fortune text inside `<pre>` tags |
| TC-D3 | Repeated requests work | Send 5 consecutive `curl` requests | Every request returns HTTP 200 (the app loops on its socket) |
| TC-D4 | Missing prerequisite handling | Run `wisecow.sh` on a machine without cowsay/fortune | Script prints "Install prerequisites." and exits with code 1 |
| TC-D5 | Port exposure | `docker port <container>` | Port 4499 is published as declared by `EXPOSE 4499` |

## B. Kubernetes deployment

| ID | Test case | Steps | Expected result |
|---|---|---|---|
| TC-K1 | Deployment creates healthy pods | `kubectl apply -f k8s/deployment.yaml`, then `kubectl get pods -l app=wisecow` | 2 pods reach Running/Ready state |
| TC-K2 | Readiness probe gates traffic | Watch pod events during rollout | Pod becomes Ready only after the TCP probe on port 4499 succeeds |
| TC-K3 | Service routes traffic | `kubectl apply -f k8s/service.yaml`, then `curl http://<service-ip>` | HTTP 200 cowsay response through the service |
| TC-K4 | Self-healing | `kubectl delete pod <one-pod>` | Deployment recreates the pod; service keeps responding via the surviving pod |
| TC-K5 | Rolling update | Change the image tag and re-apply | New pods roll out with no downtime; `kubectl rollout status` reports success |
| TC-K6 | Resource limits applied | `kubectl describe pod <pod>` | Requests 100m/128Mi and limits 250m/256Mi are shown |

## C. TLS ingress

| ID | Test case | Steps | Expected result |
|---|---|---|---|
| TC-T1 | Certificate is issued | Apply `k8s/ingress-tls.yaml`, then `kubectl get certificate` | Certificate `wisecow-tls` becomes Ready |
| TC-T2 | HTTPS serves the app | `curl https://wisecow.example.com` | HTTP 200 over TLS with a valid certificate |
| TC-T3 | HTTP redirects to HTTPS | `curl -I http://wisecow.example.com` | 308/301 redirect to the https URL |

## D. CI/CD pipeline

| ID | Test case | Steps | Expected result |
|---|---|---|---|
| TC-C1 | Push triggers build | Commit a change and push to `main` | GitHub Actions workflow starts automatically |
| TC-C2 | Image is pushed | Check Docker Hub after the run | `wisecow:latest` and `wisecow:<sha>` tags exist |
| TC-C3 | Deployment updates | Check `kubectl get pods` after the deploy job | Pods run the new image tag; rollout completes |
| TC-C4 | Bad build fails safely | Introduce a Dockerfile syntax error and push | Build job fails; the running deployment is untouched |

## E. System Health Monitoring Script (Objective 1)

| ID | Test case | Steps | Expected result |
|---|---|---|---|
| TC-S1 | Normal report | `python3 scripts/system_health_monitor.py` | Prints CPU, memory, disk percentages and top 5 processes; status OK when within thresholds |
| TC-S2 | Threshold breach alerts | Run with `--cpu 1` (a threshold real usage will exceed) | Prints "ALERT: CPU usage … exceeds threshold" and appends the alert to `health_alerts.log` |
| TC-S3 | Custom thresholds respected | Run with `--cpu 99 --memory 99 --disk 99` | No alerts; status OK |
| TC-S4 | Continuous mode | Run with `--interval 5`, wait, then Ctrl+C | Report repeats every 5 seconds; stops cleanly with "Monitoring stopped by user." |
| TC-S5 | Log file append | Trigger an alert twice | `health_alerts.log` contains both timestamped alert lines |

## F. Log File Analyzer (Objective 3)

| ID | Test case | Steps | Expected result |
|---|---|---|---|
| TC-L1 | Summary counts | `python3 scripts/log_file_analyzer.py scripts/sample_access.log` | Total requests, unique IPs, and skipped-line count match the sample log |
| TC-L2 | 404 counting | Check the status breakdown on the sample log | 404 count equals the number of 404 lines in the sample |
| TC-L3 | Top pages and IPs | Compare the top-5 output with a manual count | Pages and IPs are ranked by request count, descending |
| TC-L4 | Missing file handling | Run with a non-existent path | Error message "log file not found" and exit code 1 |
| TC-L5 | Malformed lines | Add a garbage line to a copy of the sample log | Line is counted under "Lines skipped"; the rest of the report is unaffected |

## Execution summary

Executed locally on 19 December 2026: TC-S1, TC-S2, TC-S3 (system health
script) and TC-L1–TC-L4 (log analyzer) — all passed. Docker/Kubernetes cases
(TC-D, TC-K, TC-T, TC-C) are documented for execution in a Docker/Kubernetes
environment.
