"""Deployment Service — Docker, Kubernetes, Helm support."""
from uuid import uuid4
from datetime import datetime, timezone


class DockerfileGenerator:
    """Generate Dockerfiles for different project types."""

    @staticmethod
    def generate(project_type: str = "python", port: int = 8000) -> str:
        if project_type == "python":
            return f"""FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE {port}
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "{port}"]
"""
        elif project_type == "node":
            return f"""FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --production
COPY . .
EXPOSE {port}
CMD ["node", "server.js"]
"""
        elif project_type == "go":
            return f"""FROM golang:1.22-alpine AS builder
WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -o main .

FROM alpine:3.19
COPY --from=builder /app/main /main
EXPOSE {port}
CMD ["/main"]
"""
        return f"# Unsupported project type: {project_type}"


class KubernetesManifestGenerator:
    """Generate Kubernetes deployment manifests."""

    @staticmethod
    def generate_deployment(name: str, image: str, namespace: str = "default",
                             replicas: int = 3, port: int = 8000) -> dict:
        return {
            "apiVersion": "apps/v1",
            "kind": "Deployment",
            "metadata": {"name": name, "namespace": namespace},
            "spec": {
                "replicas": replicas,
                "selector": {"matchLabels": {"app": name}},
                "template": {
                    "metadata": {"labels": {"app": name}},
                    "spec": {
                        "containers": [{
                            "name": name,
                            "image": image,
                            "ports": [{"containerPort": port}],
                            "resources": {
                                "requests": {"memory": "128Mi", "cpu": "100m"},
                                "limits": {"memory": "512Mi", "cpu": "500m"},
                            },
                            "readinessProbe": {
                                "httpGet": {"path": "/health", "port": port},
                                "initialDelaySeconds": 5,
                                "periodSeconds": 10,
                            },
                        }],
                    },
                },
            },
        }

    @staticmethod
    def generate_service(name: str, port: int = 8000,
                          target_port: int = 8000) -> dict:
        return {
            "apiVersion": "v1",
            "kind": "Service",
            "metadata": {"name": f"{name}-svc"},
            "spec": {
                "selector": {"app": name},
                "ports": [{"port": port, "targetPort": target_port}],
                "type": "ClusterIP",
            },
        }

    @staticmethod
    def generate_ingress(name: str, host: str, path: str = "/",
                          port: int = 8000) -> dict:
        return {
            "apiVersion": "networking.k8s.io/v1",
            "kind": "Ingress",
            "metadata": {"name": f"{name}-ingress"},
            "spec": {
                "rules": [{
                    "host": host,
                    "http": {
                        "paths": [{
                            "path": path,
                            "pathType": "Prefix",
                            "backend": {
                                "service": {"name": f"{name}-svc",
                                            "port": {"number": port}},
                            },
                        }],
                    },
                }],
            },
        }


class HelmChartGenerator:
    """Generate Helm chart structure."""

    @staticmethod
    def generate_chart_yaml(name: str, version: str = "0.1.0") -> dict:
        return {
            "apiVersion": "v2",
            "name": name,
            "description": f"Helm chart for {name}",
            "type": "application",
            "version": version,
            "appVersion": "1.0.0",
        }

    @staticmethod
    def generate_values(name: str, image: str, port: int = 8000,
                         replicas: int = 3) -> dict:
        return {
            "replicaCount": replicas,
            "image": {"repository": image, "tag": "latest", "pullPolicy": "IfNotPresent"},
            "service": {"type": "ClusterIP", "port": port},
            "resources": {
                "limits": {"cpu": "500m", "memory": "512Mi"},
                "requests": {"cpu": "100m", "memory": "128Mi"},
            },
        }


# Global instances
dockerfile_generator = DockerfileGenerator()
k8s_generator = KubernetesManifestGenerator()
helm_generator = HelmChartGenerator()
