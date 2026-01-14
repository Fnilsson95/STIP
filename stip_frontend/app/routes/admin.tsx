import { Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import type { Route } from "../../.react-router/types/app/+types/root";
import { useState, useEffect } from "react";
import { Button, Card, StatusBadge } from "~/components/ui";
import { FiDatabase, FiRefreshCw, FiCpu, FiClock, FiMapPin, FiLogOut, FiTrash2, FiAlertTriangle, FiPlus, FiCheck, FiX } from "react-icons/fi";
import { Input } from "~/components/ui";
import { Link } from "react-router-dom";
import { ML_API_URL } from "~/config/api";
import { StatusMessage } from "~/components/common/StatusMessage";

export function meta({ }: Route.MetaArgs) {
  return [
    { title: "STIP - Admin Dashboard" },
    {
      name: "description",
      content: "STIP - Admin Dashboard for system management",
    },
  ];
}

type ModelVersion = {
  id: number;
  version: string;
  created_at: string;
  status: string;
};

type Model = {
  id: number;
  name: string;
  current_version?: {
    id: number;
    version: string;
    created_at: string;
    status?: string;
    metrics?: {
      regression?: { tolerance_accuracy: number };
      classification?: { accuracy: number };
    };
  } | null;
  is_active?: boolean;
};

export default function AdminPage() {
  const auth = useAuth();
  const navigate = useNavigate();
  const [models, setModels] = useState<Model[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [pipelineStatus, setPipelineStatus] = useState("Idle");
  const [lastPipelineRun, setLastPipelineRun] = useState("2 hours ago");
  const [deletingModel, setDeletingModel] = useState<Model | null>(null);
  const [deleteConfirmation, setDeleteConfirmation] = useState("");
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [newModelName, setNewModelName] = useState("");
  const [createStatus, setCreateStatus] = useState<"idle" | "loading" | "success" | "error">("idle");
  const [createdModelName, setCreatedModelName] = useState("");
  const [createErrorMsg, setCreateErrorMsg] = useState("");
  const [versionsByModel, setVersionsByModel] = useState<Record<number, ModelVersion[]>>({});
  const [selectedVersion, setSelectedVersion] = useState<Record<number, number>>({});
  const [switchingVersion, setSwitchingVersion] = useState<number | null>(null);
  const [versionError, setVersionError] = useState<string | null>(null);


  const token = auth?.token;
  const logout = auth?.logout;
  const isHydrated = auth?.isHydrated ?? false;
  const isAdmin = auth?.isAdmin ?? false;

  async function fetchModels() {
    try {
      const res = await fetch(`${ML_API_URL}/models/`);
      const data = await res.json();
      setModels(data);
    } catch (err) {
      setError("Failed to load models. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  async function fetchVersions(modelId: number) {
    const res = await fetch(`${ML_API_URL}/models/${modelId}/versions/`);
    if (!res.ok) {
      throw new Error("Failed to load versions");
    }
    const data = await res.json();
    const readyVersions = Array.isArray(data)
      ? data.filter((version: ModelVersion) => version.status === "ready")
      : [];
    setVersionsByModel((prev) => ({
      ...prev,
      [modelId]: readyVersions.length ? readyVersions : data,
    }));
  }

  async function handleSetVersion(model: Model) {
    const fallbackId = model.current_version?.id;
    const versionId = selectedVersion[model.id] ?? fallbackId;
    if (!versionId) {
      return;
    }

    setSwitchingVersion(model.id);
    setVersionError(null);

    try {
      const res = await fetch(`${ML_API_URL}/models/${model.id}/set-version/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ version_id: versionId }),
      });

      if (!res.ok) throw new Error("Failed to switch version");

      await fetchModels();
    } catch (err: any) {
      setVersionError(err.message || "Failed to switch version");
    } finally {
      setSwitchingVersion(null);
    }
  }

  useEffect(() => {
    fetchModels();
  }, []);

  async function handleSetActive(model: Model) {
    try {
      const res = await fetch(`${ML_API_URL}/load-model/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: model.name }),
      });

      if (!res.ok) throw new Error("Failed to set model as active");

      await fetchModels(); // Refresh the list
    } catch (err: any) {
      setError(err.message || "Failed to set model as active");
    }
  }

  async function confirmDelete() {
    if (!deletingModel || deleteConfirmation !== "DELETE") return;

    try {
      const res = await fetch(`${ML_API_URL}/models/${deletingModel.id}/`, {
        method: "DELETE",
      });

      if (!res.ok) throw new Error("Failed to delete model");

      setDeletingModel(null);
      setDeleteConfirmation("");
      await fetchModels();
    } catch (err: any) {
      setError(err.message || "Failed to delete model");
    }
  }

  async function handleCreateModel(e: React.FormEvent) {
    e.preventDefault();
    if (!newModelName.trim()) return;

    setCreateStatus("loading");
    setCreatedModelName(newModelName); // Store for loading/success message
    setIsCreateModalOpen(false); // Close modal immediately
    setCreateErrorMsg("");

    try {
      const res = await fetch(`${ML_API_URL}/models/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: newModelName }),
      });

      if (!res.ok) throw new Error("Failed to create model");

      setNewModelName("");
      setCreateStatus("success");
      await fetchModels();
    } catch (err: any) {
      setCreateStatus("error");
      setCreateErrorMsg(err.message || "Failed to create model");
    }
  }

  if (!isHydrated) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full" />
      </div>
    );
  }

  if (!token) {
    return <Navigate to="/login" replace />;
  }

  if (!isAdmin) {
    return <Navigate to="/user" replace />;
  }

  const activeModel = models.find(m => m.is_active) || (models.length > 0 ? models[0] : null);
  const activeModelCreatedAt = activeModel?.current_version?.created_at;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-slate-50 to-blue-100">
      {/* Page Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-blue-600">System Operations</h1>
          <p className="text-gray-500 mt-1">Manage data pipelines and ML models</p>
        </div>

        {/* System Operations Cards */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-10">
          {/* Run Data Pipeline Card */}
          <Card padding="lg">
            <div className="flex items-start gap-4 mb-6">
              <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center">
                <FiDatabase className="w-6 h-6 text-blue-600" />
              </div>
              <div>
                <h3 className="font-semibold text-blue-600">Run Data Pipeline</h3>
                <p className="text-sm text-gray-500">Process and update transit data</p>
              </div>
            </div>
            <div className="space-y-2 mb-6">
              <p className="text-sm text-gray-600">
                <span className="font-medium">Last run:</span> {lastPipelineRun}
              </p>
              <p className="text-sm text-gray-600">
                <span className="font-medium">Status:</span> {pipelineStatus}
              </p>
            </div>
            <div className="relative group">
              <Button
                fullWidth
                disabled
                leftIcon={<FiDatabase className="w-4 h-4" />}
                className="bg-gray-300 text-gray-600 cursor-not-allowed pointer-events-none"
              >
                Run Pipeline
              </Button>

              {/* Tooltip */}
              <div
                className="
                  absolute left-1/2 -translate-x-1/2 -top-12
                  opacity-0 group-hover:opacity-100
                  transition-opacity
                  pointer-events-none
                  z-50
                "
              >
                <div className="bg-gray-900 text-white text-xs px-3 py-2 rounded-lg shadow-lg whitespace-nowrap">
                  Pipeline Unavailable: Pipeline can only be ran locally
                </div>
              </div>
            </div>
          </Card>

          {/* Re-train Model Card */}
          <Card padding="lg">
            <div className="flex items-start gap-4 mb-6">
              <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center">
                <FiRefreshCw className="w-6 h-6 text-blue-600" />
              </div>
              <div>
                <h3 className="font-semibold text-blue-600">Re-train Model</h3>
                <p className="text-sm text-gray-500">Update ML model with new data</p>
              </div>
            </div>
            <div className="space-y-2 mb-6">
              <p className="text-sm text-gray-600">
                <span className="font-medium">Model:</span>{" "}
                {activeModel?.name || "Delay Prediction"} v{activeModel?.current_version?.version || "2.3"}
              </p>
              <p className="text-sm text-gray-600">
                <span className="font-medium">Last trained:</span>{" "}
                {activeModelCreatedAt
                  ? new Date(activeModelCreatedAt).toLocaleDateString()
                  : "3 days ago"}
              </p>
            </div>
            <Button
              fullWidth
              leftIcon={<FiRefreshCw className="w-4 h-4" />}
              onClick={() => navigate("/retrain-model")}
            >
              Start Training
            </Button>
          </Card>
        </div>

        {/* Available Models Section */}
        <div className="mb-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 bg-blue-100 rounded-xl flex items-center justify-center">
              <FiCpu className="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-blue-600">Available Models</h2>
              <p className="text-sm text-gray-500">View and manage deployed ML models</p>
            </div>
          </div>

          {/* Create Model Status Messages */}
          {createStatus === "loading" && (
            <StatusMessage type="loading" title="Creating Model...">
              <p>Creating <span className="font-medium">{createdModelName}</span>. This may take a moment.</p>
            </StatusMessage>
          )}

          {createStatus === "success" && (
            <StatusMessage type="success" title="Model Created Successfully">
              <p><span className="font-medium">{createdModelName}</span> has been added to the available models.</p>
            </StatusMessage>
          )}

          {createStatus === "error" && (
            <StatusMessage type="error" title="Failed to Create Model">
              <p>{createErrorMsg}</p>
            </StatusMessage>
          )}

          {error && (
            <div className="p-4 bg-red-50 border border-red-200 rounded-xl mb-4">
              <p className="text-red-600">{error}</p>
              <Button
                variant="outline"
                size="sm"
                className="mt-2"
                onClick={() => window.location.reload()}
              >
                Retry
              </Button>
            </div>
          )}
          {versionError && (
            <div className="p-4 bg-red-50 border border-red-200 rounded-xl mb-4">
              <p className="text-red-600">{versionError}</p>
            </div>
          )}

          {loading ? (
            <div className="flex justify-center py-12">
              <div className="animate-spin w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full" />
            </div>
          ) : (
            <div className="space-y-4">
              {models.length === 0 ? (
                <Card padding="lg" className="text-center">
                  <p className="text-gray-500">No models found</p>
                </Card>
              ) : (
                models.map((model) => {
                  const modelCreatedAt = model.current_version?.created_at;
                  const regressionAccuracy = model.current_version?.metrics?.regression?.tolerance_accuracy;
                  const classificationAccuracy = model.current_version?.metrics?.classification?.accuracy;

                  return (
                    <Card key={model.id} padding="lg">
                      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
                        <div className="flex items-start gap-4">
                          <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center">
                            <FiRefreshCw className="w-5 h-5 text-blue-500" />
                          </div>
                          <div>
                            <h4 className="font-semibold text-blue-600">
                              {model.name} v{model.current_version?.version || "1.0"}
                            </h4>
                            <p className="text-sm text-gray-500">
                              Last trained:{" "}
                              {modelCreatedAt
                                ? new Date(modelCreatedAt).toLocaleDateString()
                                : "Unknown"}
                            </p>
                          </div>
                        </div>

                        <div className="flex flex-col sm:flex-row items-start sm:items-center gap-4 lg:gap-8">
                          {model.is_active && (
                            <div className="flex items-center gap-2 px-3 py-1 bg-green-50 border border-green-200 rounded-lg">
                              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                              <span className="text-xs font-medium text-green-700">ACTIVE</span>
                            </div>
                          )}
                          <div className="text-left">
                            <p className="text-xs text-gray-500 uppercase tracking-wide">Regression Accuracy</p>
                            <p className="text-lg font-semibold text-blue-600">
                              {regressionAccuracy !== undefined
                                ? `${regressionAccuracy.toFixed(1)}%`
                                : "N/A"}
                            </p>
                          </div>
                          <div className="text-left">
                            <p className="text-xs text-gray-500 uppercase tracking-wide">Logistic Accuracy</p>
                            <p className="text-lg font-semibold text-blue-600">
                              {classificationAccuracy !== undefined
                                ? `${(classificationAccuracy * 100).toFixed(1)}%`
                                : "N/A"}
                            </p>
                          </div>
                          <div className="flex flex-col gap-2">
                            <p className="text-xs text-gray-500 uppercase tracking-wide">Switch Version</p>
                            <div className="flex items-center gap-2">
                              <select
                                className="border border-gray-300 rounded-lg px-2 py-1 text-sm text-gray-700"
                                value={selectedVersion[model.id] ?? model.current_version?.id ?? ""}
                                onFocus={() => {
                                  if (!versionsByModel[model.id]) {
                                    fetchVersions(model.id).catch((err: any) =>
                                      setVersionError(err.message || "Failed to load versions")
                                    );
                                  }
                                }}
                                onChange={(e) =>
                                  setSelectedVersion((prev) => ({
                                    ...prev,
                                    [model.id]: Number(e.target.value),
                                  }))
                                }
                              >
                                {(versionsByModel[model.id] ||
                                  (model.current_version ? [model.current_version] : [])
                                ).map((v) => (
                                  <option key={v.id} value={v.id}>
                                    v{v.version} ({new Date(v.created_at).toLocaleDateString()})
                                  </option>
                                ))}
                              </select>
                              <Button
                                size="sm"
                                disabled={switchingVersion === model.id}
                                onClick={() => handleSetVersion(model)}
                              >
                                {switchingVersion === model.id ? "Switching..." : "Set Version"}
                              </Button>
                            </div>
                          </div>
                          <Button
                            disabled={model.is_active}
                            onClick={() => handleSetActive(model)}
                            className={
                              model.is_active
                                ? "bg-gray-300 text-gray-500 cursor-not-allowed hover:bg-gray-300"
                                : "bg-blue-600 text-white hover:bg-blue-700"
                            }
                          >
                            Set Active
                          </Button>
                          <div className="relative group">
                            <Button
                              className={
                                model.is_active
                                  ? "bg-gray-300 text-gray-500 cursor-not-allowed pointer-events-none"
                                  : "bg-red-600 hover:bg-red-700 text-white"
                              }
                              leftIcon={<FiTrash2 className="w-4 h-4" />}
                              disabled={model.is_active}
                              onClick={() => !model.is_active && setDeletingModel(model)}
                            >
                              Delete
                            </Button>
                            {model.is_active && (
                              <div
                                className="
                                  absolute left-1/2 -translate-x-1/2 -top-10
                                  opacity-0 group-hover:opacity-100
                                  transition-opacity
                                  pointer-events-none
                                  z-50
                                  w-48
                                "
                              >
                                <div className="bg-gray-900 text-white text-xs px-3 py-2 rounded-lg shadow-lg text-center">
                                  Switch active model to in order to delete this model
                                </div>
                              </div>
                            )}
                          </div>
                        </div>
                      </div>
                    </Card>
                  );
                })
              )}
            </div>
          )}

          {/* Create Model Button */}
          <div className="flex justify-center mt-8">
            <Button
              onClick={() => setIsCreateModalOpen(true)}
              className="bg-blue-600 hover:bg-blue-700 text-white min-w-[200px]"
              leftIcon={<FiPlus className="w-5 h-5" />}
            >
              Create a new model
            </Button>
          </div>
        </div>
      </div>

      {/* Delete Confirmation Dialog */}
      {/* Delete Confirmation Dialog */}
      {deletingModel && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
          <Card className="w-full max-w-md bg-white shadow-2xl animate-in fade-in zoom-in duration-200">
            <div className="p-6">
              <div className="flex items-center gap-4 mb-4 text-red-600">
                <div className="w-12 h-12 bg-red-100 rounded-full flex items-center justify-center">
                  <FiAlertTriangle className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="text-lg font-bold">Delete Model?</h3>
                  <p className="text-sm text-red-600 font-medium">This action cannot be undone.</p>
                </div>
              </div>

              <p className="text-gray-600 mb-6">
                You are about to delete <span className="font-semibold text-gray-900">{deletingModel.name}</span> (v{deletingModel.current_version?.version ?? "unknown"}).
                Please type <span className="font-mono font-bold text-red-600">DELETE</span> below to confirm.
              </p>

              <div className="space-y-4">
                <Input
                  value={deleteConfirmation}
                  onChange={(e) => setDeleteConfirmation(e.target.value)}
                  placeholder="Type DELETE to confirm"
                  className="w-full border-red-200 focus:border-red-500 focus:ring-red-500"
                />

                <div className="flex gap-3 justify-end">
                  <Button
                    variant="outline"
                    onClick={() => {
                      setDeletingModel(null);
                      setDeleteConfirmation("");
                    }}
                  >
                    Cancel
                  </Button>
                  <Button
                    className="bg-red-600 hover:bg-red-700 text-white disabled:opacity-50 disabled:cursor-not-allowed"
                    disabled={deleteConfirmation !== "DELETE"}
                    onClick={confirmDelete}
                  >
                    Delete Model
                  </Button>
                </div>
              </div>
            </div>
          </Card>
        </div>
      )}

      {/* Create Model Dialog */}
      {isCreateModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
          <Card className="w-full max-w-md bg-white shadow-2xl animate-in fade-in zoom-in duration-200">
            <div className="p-6">
              <div className="flex items-center gap-4 mb-6">
                <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                  <FiPlus className="w-6 h-6 text-blue-600" />
                </div>
                <div>
                  <h3 className="text-lg font-bold text-gray-900">Create New Model</h3>
                  <p className="text-sm text-gray-500">Enter a name for the new ML model</p>
                </div>
              </div>

              <form onSubmit={handleCreateModel} className="space-y-4">
                <div>
                  <label htmlFor="modelName" className="block text-sm font-medium text-gray-700 mb-1">
                    Model Name
                  </label>
                  <Input
                    id="modelName"
                    value={newModelName}
                    onChange={(e) => setNewModelName(e.target.value)}
                    placeholder="e.g., Delay Prediction v2"
                    className="w-full"
                    autoFocus
                  />
                </div>

                <div className="flex gap-3 justify-end mt-6">
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => {
                      setIsCreateModalOpen(false);
                      setNewModelName("");
                    }}
                  >
                    Cancel
                  </Button>
                  <Button
                    type="submit"
                    className="bg-blue-600 hover:bg-blue-700 text-white"
                    disabled={!newModelName.trim()}
                  >
                    Create Model
                  </Button>
                </div>
              </form>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
