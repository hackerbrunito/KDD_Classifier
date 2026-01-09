# Estructura de Resultados por Modelo

## 📂 Organización de Archivos

Los resultados se organizan automáticamente por modelo para permitir comparaciones fáciles:

```
results/
├── ollama_llama3_1_8b/              # Resultados de Ollama llama3.1:8b
│   ├── zero_shot_results.json
│   ├── few_shot_results.json
│   ├── cot_results.json
│   └── self_consistency_results.json
├── claude_haiku_3/                  # Resultados de Claude Haiku 3.0
│   ├── zero_shot_results.json
│   ├── few_shot_results.json
│   ├── cot_results.json
│   └── self_consistency_results.json
└── gemini_1_5_pro/                  # Resultados de Gemini 1.5 Pro (futuro)
    ├── zero_shot_results.json
    └── ...

reports/prompts/
├── ollama_llama3_1_8b/              # Prompts de Ollama
│   ├── zero_shot_prompts.json
│   ├── few_shot_prompts.json
│   ├── cot_prompts.json
│   └── self_consistency_prompts.json
├── claude_haiku_3/                  # Prompts de Claude
│   └── ...
└── gemini_1_5_pro/                  # Prompts de Gemini
    └── ...
```

## 🎯 Nombres de Modelos

El sistema genera automáticamente slugs limpios para los directorios:

| Modelo Original | Slug Generado | Descripción |
|----------------|---------------|-------------|
| `ollama_chat/llama3.1:8b` | `ollama_llama3_1_8b` | Llama 3.1 8B local |
| `anthropic/claude-3-haiku-20240307` | `claude_haiku_3` | Claude Haiku 3.0 |
| `anthropic/claude-3-5-sonnet-20241022` | `claude_sonnet_3_5` | Claude Sonnet 3.5 |
| `anthropic/claude-3-opus-20240229` | `claude_opus_3` | Claude Opus 3.0 |
| `google/gemini-1.5-pro` | `gemini_1_5_pro` | Gemini 1.5 Pro |
| `google/gemini-1.5-flash` | `gemini_1_5_flash` | Gemini 1.5 Flash |
| `openai/gpt-4` | `openai_gpt4` | GPT-4 |
| `openai/gpt-3.5-turbo` | `openai_gpt3_5` | GPT-3.5 Turbo |

## 🚀 Uso

### Ejecutar Evaluación

```bash
# Los resultados se guardan automáticamente en la carpeta del modelo configurado en .env
uv run python -m kdd_classifier.cli evaluate zero_shot

# Ejemplo con Claude Haiku (según .env actual):
# → results/claude_haiku_3/zero_shot_results.json
# → reports/prompts/claude_haiku_3/zero_shot_prompts.json
```

### Cambiar de Modelo

Edita `.env` para cambiar el modelo:

```bash
# Para usar Gemini en lugar de Claude
KDD_CLASSIFIER_MODEL_NAME=google/gemini-1.5-pro

# Los resultados se guardarán en:
# → results/gemini_1_5_pro/
```

### Listar Resultados Disponibles

```bash
uv run python scripts/list_results.py
```

**Output:**
```
================================================================================
AVAILABLE EVALUATION RESULTS
================================================================================

📁 ollama_llama3_1_8b/
   ├── zero_shot_results.json
   ├── few_shot_results.json
   ├── cot_results.json
   └── self_consistency_results.json

📁 claude_haiku_3/
   ├── zero_shot_results.json
   └── ...

================================================================================
Total models: 2
================================================================================
```

### Generar Reporte

```bash
# Genera reporte para el modelo actual (configurado en .env)
uv run python scripts/generate_report.py

# El reporte se genera basándose en los resultados del modelo actual
```

## 📊 Comparación Multi-Modelo

Para comparar resultados entre diferentes modelos:

```python
from pathlib import Path
import json

# Cargar resultados de diferentes modelos
def compare_models(technique: str):
    results_dir = Path("results")

    for model_dir in results_dir.iterdir():
        if model_dir.is_dir():
            result_file = model_dir / f"{technique}_results.json"
            if result_file.exists():
                with open(result_file) as f:
                    data = json.load(f)
                    print(f"{model_dir.name}: F1={data['metrics']['f1_macro']:.2%}")

compare_models("zero_shot")
# Output:
# ollama_llama3_1_8b: F1=30.07%
# claude_haiku_3: F1=XX.XX%
```

## 🎨 Ventajas de Esta Estructura

### ✅ Sin Sobreescritura
Cada modelo tiene su propia carpeta → no se pierden resultados

### ✅ Fácil Comparación
```bash
# Comparar F1-score de Zero-Shot entre modelos
jq '.metrics.f1_macro' results/*/zero_shot_results.json
```

### ✅ Trazabilidad Completa
Cada archivo JSON incluye:
```json
{
  "technique": "zero_shot",
  "timestamp": "2026-01-09T01:30:00",
  "configuration": {
    "model": "anthropic/claude-3-haiku-20240307",
    "temperature": 0.0,
    "seed": 42
  },
  "metrics": {...}
}
```

### ✅ Organización Escalable
Añadir un nuevo modelo es automático:
1. Cambia `KDD_CLASSIFIER_MODEL_NAME` en `.env`
2. Ejecuta evaluaciones
3. Nueva carpeta creada automáticamente

## 🔄 Migración de Resultados Antiguos

Si tienes resultados en el formato antiguo (`results/zero_shot_results.json`), muévelos manualmente:

```bash
# Crear directorio para modelo antiguo
mkdir -p results/ollama_llama3_1_8b

# Mover resultados
mv results/*_results.json results/ollama_llama3_1_8b/
```

## 📝 Notas

- El slug del modelo se genera automáticamente desde `settings.model_name`
- Los nombres son filesystem-safe (sin caracteres especiales)
- El modelo original completo se guarda en el JSON de resultados
- Los scripts de generación de reportes detectan automáticamente el modelo actual

---

**Para añadir soporte a un nuevo modelo no listado**, el sistema genera automáticamente un slug limpiando el nombre (primeros 30 caracteres, caracteres especiales reemplazados).
