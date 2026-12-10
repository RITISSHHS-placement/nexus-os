"""Deployment generator tests."""
import pytest
from app.deployment import DockerfileGenerator, KubernetesManifestGenerator, HelmChartGenerator


def test_python_dockerfile():
    dockerfile = DockerfileGenerator.generate("python", 8000)
    assert "python:3.12-slim" in dockerfile
    assert "uvicorn" in dockerfile
    assert "8000" in dockerfile


def test_node_dockerfile():
    dockerfile = DockerfileGenerator.generate("node", 3000)
    assert "node:20-alpine" in dockerfile
    assert "npm ci" in dockerfile


def test_go_dockerfile():
    dockerfile = DockerfileGenerator.generate("go", 8080)
    assert "golang:1.22-alpine" in dockerfile


def test_k8s_deployment():
    k8s = KubernetesManifestGenerator.generate_deployment("nexus", "nexus:latest", "sandbox")
    assert k8s["kind"] == "Deployment"
    assert k8s["spec"]["replicas"] == 3


def test_k8s_service():
    svc = KubernetesManifestGenerator.generate_service("nexus")
    assert svc["kind"] == "Service"
    assert svc["spec"]["type"] == "ClusterIP"


def test_helm_chart():
    chart = HelmChartGenerator.generate_chart_yaml("nexus-os")
    assert chart["name"] == "nexus-os"
    assert chart["type"] == "application"
