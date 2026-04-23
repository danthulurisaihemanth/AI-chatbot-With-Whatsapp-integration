# Start port forwarding in background jobs

Write-Host "Starting Kubernetes port-forwarding..."

Start-Job { kubectl port-forward svc/prometheus-server 9090:80 }
Start-Job { kubectl port-forward svc/grafana 3000:80 }
Start-Job { kubectl port-forward svc/blog-service 5001:5000 }
Start-Job { kubectl port-forward svc/prometheus-alertmanager 9093:9093 }

# Wait a bit to ensure services are up
Start-Sleep -Seconds 5

Write-Host "Opening dashboards in browser..."

Start-Process "http://localhost:9090"   # Prometheus
Start-Process "http://localhost:3000"   # Grafana
Start-Process "http://localhost:5001"   # App
Start-Process "http://localhost:9093"   # Alertmanager

Write-Host "All services started 🚀"