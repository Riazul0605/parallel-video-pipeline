Follow the below steps:

1. Prerequisites check

docker --version
kubectl version --client
minikube version

2. Start Minikube

minikube start --driver=docker

3. Verify cluster is running

minikube status
kubectl get nodes

Expected:

minikube
host: Running
kubelet: Running
apiserver: Running

4. Repository Structure

parallel-video-pipeline/
├── docker/
│   ├── Dockerfile
├── workflows/
│   └── video-pipeline.yaml
├── k8s/
│   ├── pvc.yaml
├── test_cloud_scripts/
│   ├── phase_0.py
│   ├── phase_1.py
│   ├── phase_2.py
│   └── phase_3.py
└── README.md

5. Dockerization

FROM python:3.10-slim
WORKDIR /app
COPY ./test_cloud_scripts/ .
RUN pip install --no-cache-dir argparse
ENTRYPOINT ["python"]

6. Build

docker build -t video-pipeline:latest -f docker/Dockerfile .

7. Shared Persistent Volume

nano k8s/pvc.yaml

apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: video-data-pvc
spec:
  accessModes:
    - ReadWriteMany
  resources:
    requests:
      storage: 1Gi

8. Node Isolation

kubectl label node minikube high-cpu=true

Phase 1: nodeSelector: high-cpu=true

Phase 0,2,3: no selector → general nodes

9. Argo Workflow Definition

  nano workflows/video-pipeline.yaml

  apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  name: video-pipeline
spec:
  entrypoint: pipeline
  volumeClaimTemplates:
    - metadata:
        name: shared-data
      spec:
        accessModes: ["ReadWriteMany"]
        resources:
          requests:
            storage: 1Gi

  templates:

  # ---------------- PIPELINE DAG ----------------
  - name: pipeline
    dag:
      tasks:
        # Phase 0 — runs once
        - name: phase-0
          template: phase-0

        # Phase 1 — fan-out
        - name: phase-1
          dependencies: [phase-0]
          template: phase-1
          arguments:
            parameters:
              - name: interval
                value: "{{item}}"
          withItems:
            - "0-100"
            - "100-200"
            - "200-300"

        # Phase 2 — chained per interval (dynamic downstream)
        - name: phase-2
          dependencies: [phase-1]
          template: phase-2
          withItems:
           - "0-100"
           - "100-200"
           - "200-300"
          arguments:
            parameters:
              - name: interval
                value: "{{item}}"

        # Phase 3 — fan-in aggregation
        - name: phase-3
          dependencies: [phase-2]
          template: phase-3

  # ---------------- TEMPLATES ----------------
  - name: phase-0
    container:
      image: video-pipeline:latest
      imagePullPolicy: Never
      command: ["python", "phase_0.py"]
      volumeMounts:
        - name: shared-data
          mountPath: /data

  - name: phase-1
    inputs:
      parameters:
        - name: interval
    container:
      image: video-pipeline:latest
      imagePullPolicy: Never
      command:
        - python
        - phase_1.py
        - --interval
        - "{{inputs.parameters.interval}}"
        - --data-dir
        - /data
      volumeMounts:
        - name: shared-data
          mountPath: /data
      nodeSelector:
        high-cpu: "true"

  - name: phase-2
    inputs:
      parameters:
        - name: interval
    container:
      image: video-pipeline:latest
      imagePullPolicy: Never
      command:
        - python
        - phase_2.py
        - --interval
        - "{{inputs.parameters.interval}}"
        - --data-dir
        - /data
      volumeMounts:
        - name: shared-data
          mountPath: /data

  - name: phase-3
    container:
      image: video-pipeline:latest
      imagePullPolicy: Never
      command:
        - python
        - phase_3.py
        - --data-dir
        - /data
      volumeMounts:
        - name: shared-data
          mountPath: /data

    10. Install Argo Workflows

    kubectl create namespace argo
    kubectl apply -n argo -f https://raw.githubusercontent.com/argoproj/argo-workflows/stable/manifests/install.yaml
    Expose UI:
    kubectl -n argo port-forward svc/argo-server 2746:2746

    11. Running the Pipeline

    kubectl apply -f k8s/pvc.yaml
    kubectl apply -f workflows/video-pipeline.yaml

    UI: https://localhost:2746

