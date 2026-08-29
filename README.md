# Cloud-Native Asynchronous E-Commerce Order Processing Pipeline

[![Kubernetes](https://shields.io)](https://kubernetes.io)
[![Jenkins](https://shields.io)](https://jenkins.io)
[![Docker](https://shields.io)](https://docker.com)
[![AWS S3](https://shields.io)](https://amazon.com)

An enterprise-grade, high-throughput, event-driven e-commerce transaction pipeline designed to handle extreme web traffic surges. This project transitions a traditional monolithic e-commerce structure into a decoupled, asynchronous microservices architecture orchestrated on a **Kubernetes Cluster** and automated via a programmatic **GitOps Jenkins Pipeline**.

---

## 🏗️ System Architecture Profile

[ Public Client HTTP Traffic ]│▼ (NodePort: Port 80)┌─────────────────────────────────────────┐│       Flask checkout-api Pods           │  ◀── [ Scaled to 2 Replicas ]└─────────────────────────────────────────┘│▼ (Asynchronous Ingestion Loop)┌─────────────────────────────────────────┐│     High-Speed Redis Broker Pod         │  ◀── [ In-Memory Stateful Queue ]└─────────────────────────────────────────┘│▼ (Blocking Message POP Engine)┌─────────────────────────────────────────┐│     Asynchronous async-worker Pods      │  ◀── [ Scaled to 2 Replicas ]└─────────────────────────────────────────┘│▼ (Boto3 SDK Cloud Pipeline)┌─────────────────────────────────────────┐│      AWS S3 Transaction Data Lake       │  ◀── [ Persistent JSON Storage ]└─────────────────────────────────────────┘
AWS S3 Transaction Data Lake       │  ◀── [ Persistent JSON Storage ]└─────────────────────────────────────────┘
### Key Engineering Decisions & Patterns
* **Decoupled Architecture:** Separating the HTTP ingress layer (`checkout-api`) from the transactional write compute layer (`async-worker`) using **Redis Lists** as a message queue. This structure ensures that database slowdowns or spikes in customer traffic do not cause the user-facing application to crash.
* **Cloud-Native Storage Integration:** Rather than maintaining a heavy on-cluster storage footprint, transactions are offloaded into an **AWS S3 Object Data Lake** partitioned dynamically by date. This setup optimizes analytics and reporting pipelines down the road.
* **Immutable Infrastructure (GitOps):** Container base images are generated programmatically, securely tagged by Jenkins build IDs, and deployed declaratively using `kubectl` tracking configurations.

---

## 📂 Repository Directory Tree

```text
├── app/
│   ├── checkout_app.py      # Flask Web API (Ingress Handler Engine)
│   ├── worker.py            # Asynchronous Boto3 background processing worker
│   ├── requirements.txt     # Python system dependency bindings
│   └── Dockerfile           # Optimized multi-purpose compilation engine
├── k8s/
│   └── deployment.yaml      # Unified K8s configurations (StatefulSets & Services)
├── Jenkinsfile              # Programmatic Jenkins Declarative CI/CD Automation
└── README.md
```

---

## 🛠️ Automated CI/CD Engine Workflow (`Jenkinsfile`)

The repository includes a production-grade **Jenkins Declarative Pipeline** that automates the lifecycle of your code upon integration:

1. **Code Sourcing:** Grabs code adjustments from your GitHub repository branch.
2. **Quality Testing:** Runs syntax checks and evaluates configuration structures.
3. **Docker Compilation Engine:** Builds a minimal Python image, caching dependency layers to speed up execution.
4. **Registry Upstream Ship:** Logs securely into Docker Hub using masked credentials and pushes the newly compiled build tag along with the `latest` tag.
5. **Kubernetes Cluster Rollout:** Updates the deployment manifests using `sed` to insert the explicit build tag, applies the configurations, and monitors the rollout state. It executes automated rollbacks (`kubectl rollout undo`) if any containers fail to initialize.

---

## 🚀 Quick-Start Execution Guide

### 1. Pre-requisites & Local Cluster Prep
Ensure `kubectl` and a working Kubernetes cluster (e.g., Kops, MicroK8s, Minikube) are available on your machine.

Inject your AWS storage access keys into the target cluster securely as a Kubernetes Secret:
```bash
# Provision the infrastructure namespace
kubectl create namespace ecommerce-prod

# Store cloud access tokens
kubectl create secret generic aws-cloud-credentials \
  --from-literal=access_key='YOUR_AWS_ACCESS_KEY' \
  --from-literal=secret_key='YOUR_AWS_SECRET_KEY' \
  -n ecommerce-prod
```

### 2. Executing the Automated Pipeline
1. Add your Docker Hub login tokens as a global **Username with Password** credential block in Jenkins with the ID `dockerhub-login-token`.
2. Connect this repository to a Jenkins **Pipeline Job**.
3. Trigger a manual execution run or set up a web-hook to automatically build your application on code changes.

### 3. Verification & Live Load Generation
Find the external `NodePort` mapping assigned to your frontend checkout service:
```bash
kubectl get svc checkout-service -n ecommerce-prod
```

Simulate traffic and verify your cluster setup by generating automated HTTP requests:
```bash
# Replace 31452 with your actual service node port string
for i in {1..20}; do
  curl -X POST http://localhost:31452/checkout \
       -H "Content-Type: application/json" \
       -d '{"item_name": "DevOps-Keychron-K2", "quantity": 1}'
  sleep 0.2
done
```

Review the live operational logs from the async worker pods to see items streaming out to your S3 bucket:
```bash
kubectl logs -n ecommerce-prod deployment/async-worker --tail=20 -f
```

---

## 🎯 Core Skillset Displayed
* **Containerization & Orchestration:** Docker, multi-replica deployments, Kubernetes lifecycle hooks, and StatefulSet structures.
* **Asynchronous Networking:** Implementing Redis queues to build decoupled, fault-tolerant microservices.
* **Continuous Integration / Continuous Deployment:** Programmatic Jenkinsfile pipelines, secret masking, and automated deployment updates.
* **Cloud Architecture:** Utilizing the AWS Boto3 SDK to implement modern object storage design patterns.
