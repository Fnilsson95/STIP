# Frontend Build & Deploy Guide

## Build and Push

```bash
docker buildx build --platform linux/amd64 \
  --build-arg VITE_USER_API_URL=http://34.88.132.189 \
  --build-arg VITE_TRAVEL_API_URL=http://35.228.164.89 \
  --build-arg VITE_ML_API_URL=http://34.88.184.246 \
  -t registry.git.chalmers.se/courses/dit826/2025/team8/frontend:latest \
  --push .
```

## Restart Deployment

```bash
kubectl rollout restart deployment frontend
kubectl rollout status deployment frontend
```

## Verify

```bash
# Check logs
kubectl logs -l app=frontend

# Get frontend URL
kubectl get service frontend-loadbalancer
```

Access at: `http://34.88.58.9`

## Notes

- Environment variables are **build-time** for Vite (not runtime)
- Always include `--build-arg` flags when rebuilding
- Update IPs in build command if backend services change