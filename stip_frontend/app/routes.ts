import { type RouteConfig, index, route } from "@react-router/dev/routes";

// Export a list of routes for the app
export default [
  index("routes/home.tsx"),
  route("login", "routes/login.tsx"),
  route("register", "routes/register.tsx"),
  route("user", "routes/user.tsx"),
  route("admin", "routes/admin.tsx"),
  route("retrain-model", "routes/retrain-model.tsx"),
  route("monitor-performance", "routes/monitor-performance.tsx"),
  route("available-models", "routes/available-models.tsx"),
  route("run-pipeline", "routes/run-pipeline.tsx")
] satisfies RouteConfig;
// satifies RouteConfig --> "Make sure this array matches the RouteConfig shape"
