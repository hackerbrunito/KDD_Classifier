# Evaluación de Técnica de Prompting

Este comando evalúa una técnica específica de prompting en el dataset de test.

**Uso**: `/evaluate <technique>`

**Técnicas válidas**: `zero_shot`, `few_shot`, `cot`, `self_consistency`

**Argumento recibido**: $ARGUMENTS

---

## Proceso de Evaluación

### 1. Validar Argumento

Verifica que `$ARGUMENTS` contiene una técnica válida:

- `zero_shot` → ZeroShotClassifier
- `few_shot` → FewShotClassifier
- `cot` → ChainOfThoughtClassifier
- `self_consistency` → SelfConsistencyClassifier

Si no es válido, muestra error y lista de técnicas disponibles.

### 2. Cargar Dataset de Test

Lee `data/test_balanced.csv`:

```python
import pandas as pd

df_test = pd.read_csv("data/test_balanced.csv")
```

Muestra estadísticas:
- Total de muestras
- Muestras por clase
- Características principales

### 3. Instanciar Clasificador

Según la técnica especificada:

```python
from kdd_classifier.classifiers import (
    ZeroShotClassifier,
    FewShotClassifier,
    ChainOfThoughtClassifier,
    SelfConsistencyClassifier
)

if technique == "zero_shot":
    classifier = ZeroShotClassifier()
elif technique == "few_shot":
    classifier = FewShotClassifier()
    # Cargar ejemplos demostrativos
    classifier.set_demos(load_demo_examples())
elif technique == "cot":
    classifier = ChainOfThoughtClassifier()
elif technique == "self_consistency":
    classifier = SelfConsistencyClassifier(n_samples=5, temperature=0.7)
```

### 4. Ejecutar Clasificación

Para cada muestra del dataset:

1. Formatear registro de red como string
2. Llamar a `classifier.forward(network_record=record_str)`
3. Extraer predicción
4. Registrar con loguru:
   - Input original
   - Predicción
   - Ground truth
   - Correcto/Incorrecto
   - (Si CoT) Razonamiento generado

Mostrar barra de progreso:

```
Evaluando [zero_shot]: 125/500 (25%) - ETA: 2m 30s
```

### 5. Calcular Métricas

Usa sklearn para calcular:

```python
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
    classification_report
)

# Métricas globales
accuracy = accuracy_score(y_true, y_pred)

# Métricas por clase
precision, recall, f1, support = precision_recall_fscore_support(
    y_true, y_pred, average=None, labels=['normal', 'dos', 'probe', 'r2l', 'u2r']
)

# Métricas agregadas
precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
    y_true, y_pred, average='macro'
)

# Matriz de confusión
cm = confusion_matrix(y_true, y_pred, labels=['normal', 'dos', 'probe', 'r2l', 'u2r'])
```

### 6. Guardar Resultados

Guarda en `results/{technique}_results.json`:

```json
{
  "technique": "zero_shot",
  "timestamp": "2026-01-05T14:30:00Z",
  "dataset": {
    "total_samples": 500,
    "samples_per_class": {"normal": 100, "dos": 100, "probe": 100, "r2l": 100, "u2r": 100}
  },
  "metrics": {
    "accuracy": 0.XX,
    "precision_macro": 0.XX,
    "recall_macro": 0.XX,
    "f1_macro": 0.XX,
    "per_class": {
      "normal": {"precision": 0.XX, "recall": 0.XX, "f1": 0.XX, "support": 100},
      "dos": {"precision": 0.XX, "recall": 0.XX, "f1": 0.XX, "support": 100},
      "probe": {"precision": 0.XX, "recall": 0.XX, "f1": 0.XX, "support": 100},
      "r2l": {"precision": 0.XX, "recall": 0.XX, "f1": 0.XX, "support": 100},
      "u2r": {"precision": 0.XX, "recall": 0.XX, "f1": 0.XX, "support": 100}
    }
  },
  "confusion_matrix": [[...], [...], ...],
  "configuration": {
    "model": "ollama_chat/llama3.1:8b",
    "temperature": 0.0,
    "seed": 42,
    "n_samples": 5  // solo para self_consistency
  }
}
```

### 7. Mostrar Resumen en Consola

Tabla formateada:

```
╔════════════════════════════════════════════════════════════╗
║           RESULTADOS: {TECHNIQUE}                          ║
╠════════════════════════════════════════════════════════════╣
║ Accuracy:           XX.XX%                                 ║
║ Precision (macro):  XX.XX%                                 ║
║ Recall (macro):     XX.XX%                                 ║
║ F1-score (macro):   XX.XX%                                 ║
╠════════════════════════════════════════════════════════════╣
║ POR CLASE:                                                 ║
║                                                            ║
║ Class    | Precision | Recall | F1-score | Support        ║
║----------|-----------|--------|----------|-------------   ║
║ normal   | XX.XX%    | XX.XX% | XX.XX%   | 100            ║
║ dos      | XX.XX%    | XX.XX% | XX.XX%   | 100            ║
║ probe    | XX.XX%    | XX.XX% | XX.XX%   | 100            ║
║ r2l      | XX.XX%    | XX.XX% | XX.XX%   | 100            ║
║ u2r      | XX.XX%    | XX.XX% | XX.XX%   | 100            ║
╠════════════════════════════════════════════════════════════╣
║ Resultados guardados en: results/{technique}_results.json  ║
╚════════════════════════════════════════════════════════════╝
```

### 8. Comparación con Técnicas Anteriores

Si existen resultados de otras técnicas, mostrar comparativa:

```
Comparación con técnicas anteriores:

Técnica           | Accuracy | F1-macro | Delta vs anterior
------------------|----------|----------|-------------------
zero_shot         | XX.XX%   | XX.XX%   | baseline
few_shot          | XX.XX%   | XX.XX%   | +XX.XX%
cot               | XX.XX%   | XX.XX%   | +XX.XX%
self_consistency  | XX.XX%   | XX.XX%   | +XX.XX%
```

### 9. Insights y Recomendaciones

Analiza los resultados y sugiere:

- ¿Qué clases tienen peor rendimiento?
- ¿Hay clases que se confunden entre sí? (revisar matriz de confusión)
- ¿Qué podría mejorarse en la siguiente técnica?
- ¿El razonamiento CoT es coherente? (si aplica)
- ¿La votación es consistente? (si aplica)

---

## Notas Importantes

- **Reproducibilidad**: Asegurar que SEED=42 está configurado
- **Logging**: Registrar TODAS las predicciones para análisis posterior
- **Errores**: Si falla Ollama, mostrar mensaje claro y verificar conexión
- **Performance**: Estimar tiempo de ejecución (500 muestras puede tardar varios minutos)
