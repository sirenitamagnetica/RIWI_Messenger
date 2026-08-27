from app.infrastructure.ai.prompts import (
    system_v1,
    system_v2,
    system_v3,
    system_v4,
    system_v5,
    system_v6,
    system_v7,
)

_VERSIONS = {
    system_v1.VERSION: system_v1.build_system_prompt,
    system_v2.VERSION: system_v2.build_system_prompt,
    system_v3.VERSION: system_v3.build_system_prompt,
    system_v4.VERSION: system_v4.build_system_prompt,
    system_v5.VERSION: system_v5.build_system_prompt,
    system_v6.VERSION: system_v6.build_system_prompt,
    system_v7.VERSION: system_v7.build_system_prompt,
}


def build_system_prompt(version: str, full_name: str, role: str) -> str:
    """El system prompt está versionado: cada versión vive en su propio módulo
    (system_v1.py, system_v2.py, ...) y esta función selecciona cuál usar
    según settings.system_prompt_version, sin tocar el código que la llama."""
    builder = _VERSIONS.get(version, system_v7.build_system_prompt)
    return builder(full_name, role)
