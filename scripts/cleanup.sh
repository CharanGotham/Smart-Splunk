#!/bin/bash
# Cleanup Splunk Log Test from Minikube
set -e

echo "=== Cleanup Splunk Log Test ==="

# Check if Splunk Connect is installed
if helm list -n splunk-test | grep -q "splunk-connect"; then
    echo "Uninstalling Splunk Connect for Kubernetes..."
    helm uninstall splunk-connect -n splunk-test
fi

# Delete Kubernetes resources
echo "Deleting Kubernetes resources..."
kubectl delete namespace splunk-test --ignore-not-found

echo ""
echo "=== Cleanup Complete ==="
echo ""
echo "To stop Minikube:"
echo "  minikube stop"
echo ""
echo "To delete Minikube cluster:"
echo "  minikube delete"
