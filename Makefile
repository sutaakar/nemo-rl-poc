# NeMo RL POC — to_roman GRPO training on OpenShift
#
# Gym image: quay.io/abdhumal/nemo-gym:latest (Abhijeet's, no build needed)
# RL image:  thin layer on quay.io/abdhumal/nemo-rl:latest (~30s build)
#
# Usage:
#   source .env
#   make deploy-gym deploy-rl secrets-rl
#   make build-rl push-rl
#   make run

.PHONY: deploy-gym deploy-rl secrets-rl build-rl push-rl run

# ── Gym namespace (CPU, restricted SCC) ──────────────────────────────────────

deploy-gym:
	envsubst < manifests/gym/namespace.yaml | kubectl apply -f -
	envsubst < manifests/gym/rbac.yaml | kubectl apply -n $(GYM_NAMESPACE) -f -
	envsubst < manifests/gym/raycluster.yaml | kubectl apply -n $(GYM_NAMESPACE) -f -
	@echo "Gym namespace deployed. Waiting for Ray head pod..."
	kubectl wait --for=condition=Ready pod -l ray.io/cluster=nemo-gym -n $(GYM_NAMESPACE) --timeout=120s

# ── RL namespace (GPU, anyuid SCC) ───────────────────────────────────────────

deploy-rl:
	envsubst < manifests/rl/namespace.yaml | kubectl apply -f -
	envsubst < manifests/rl/pvc.yaml | kubectl apply -n $(RL_NAMESPACE) -f -

secrets-rl:
	@echo "Creating HF_TOKEN secret in $(RL_NAMESPACE)..."
	kubectl create secret generic nemo-rl-secrets \
	  --from-literal=HF_TOKEN=$(HF_TOKEN) \
	  -n $(RL_NAMESPACE) \
	  --dry-run=client -o yaml | kubectl apply -f -

# ── Image build (thin layer, ~30s) ──────────────────────────────────────────

build-rl:
	podman build -t $(IMAGE_REGISTRY)/nemo-rl:latest \
	  -f images/Containerfile.nemo-rl .

push-rl:
	podman push $(IMAGE_REGISTRY)/nemo-rl:latest

# ── Training run ─────────────────────────────────────────────────────────────

run:
	nrl-k8s run runs/grpo-to-roman/recipe.yaml \
	  --infra runs/grpo-to-roman/infra.yaml \
	  --raycluster --wait
