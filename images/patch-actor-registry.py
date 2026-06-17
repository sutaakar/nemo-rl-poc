#!/usr/bin/env python3
"""Patch ray_actor_environment_registry.py so NEMO_RL_PY_EXECUTABLES_SYSTEM=1
makes ALL actor classes use the system Python, not just VLLM/SGLANG/MCORE."""
import sys

path = sys.argv[1]
with open(path) as f:
    content = f.read()

# Add FSDP/AUTOMODEL/NEMO_GYM executables that respect the system flag
old_registry_start = 'ACTOR_ENVIRONMENT_REGISTRY: dict[str, str] = {'
new_preamble = (
    'FSDP_EXECUTABLE = PY_EXECUTABLES.SYSTEM if USE_SYSTEM_EXECUTABLE else PY_EXECUTABLES.FSDP\n'
    'AUTOMODEL_EXECUTABLE = PY_EXECUTABLES.SYSTEM if USE_SYSTEM_EXECUTABLE else PY_EXECUTABLES.AUTOMODEL\n'
    'NEMO_GYM_EXECUTABLE = PY_EXECUTABLES.SYSTEM if USE_SYSTEM_EXECUTABLE else PY_EXECUTABLES.NEMO_GYM\n'
    '\nACTOR_ENVIRONMENT_REGISTRY: dict[str, str] = {'
)
content = content.replace(old_registry_start, new_preamble)

replacements = {
    'PY_EXECUTABLES.FSDP': 'FSDP_EXECUTABLE',
    'PY_EXECUTABLES.AUTOMODEL': 'AUTOMODEL_EXECUTABLE',
    'PY_EXECUTABLES.NEMO_GYM': 'NEMO_GYM_EXECUTABLE',
    'PY_EXECUTABLES.VLLM': 'VLLM_EXECUTABLE',
}
for old, new in replacements.items():
    content = content.replace(f'": {old},', f'": {new},')

with open(path, 'w') as f:
    f.write(content)

print(f'patched: {path}')
