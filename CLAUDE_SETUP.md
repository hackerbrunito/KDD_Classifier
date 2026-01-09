# Configuración para Claude Haiku 3.0

Este documento explica cómo cambiar de Ollama local a Claude Haiku 3.0 para obtener mejores resultados.

## ✅ Por Qué Cambiar a Claude

**Problema detectado con llama3.1:8b en MacBook Air M3:**
- Self-Consistency obtuvo **peor resultado** que Zero-Shot (32.80% vs 37.60%)
- Esto es anómalo: teóricamente Self-Consistency debería ser el mejor
- Posible causa: recursos limitados → respuestas degradadas

**Ventajas de Claude Haiku:**
- ✅ Modelo más potente que llama3.1:8b
- ✅ Optimizado para velocidad y costo
- ✅ Ejecución en la nube (sin limitaciones de hardware)
- ✅ Resultados más consistentes y precisos

---

## 🔧 Pasos de Configuración

### 1. Obtener API Key de Anthropic

1. Ve a: https://console.anthropic.com/settings/keys
2. Crea una nueva API key
3. Copia la key (empieza con `sk-ant-...`)

### 2. Configurar el Archivo `.env`

El archivo `.env` ya está creado en la raíz del proyecto. **Edítalo** con tu API key:

```bash
# Abrir el archivo
nano .env

# O con cualquier editor
code .env
```

**Reemplaza esta línea:**
```bash
ANTHROPIC_API_KEY=tu_api_key_aqui
```

**Por tu API key real:**
```bash
ANTHROPIC_API_KEY=sk-ant-api03-tu-key-aqui-12345
```

**Guarda el archivo** (Ctrl+O, Enter, Ctrl+X en nano).

### 3. Verificar Configuración

El archivo `.env` ya tiene configurado Claude Haiku:

```bash
KDD_CLASSIFIER_MODEL_NAME=anthropic/claude-3-haiku-20240307
```

**Otras configuraciones importantes:**
```bash
KDD_CLASSIFIER_TEMPERATURE=0.0                        # Determinista
KDD_CLASSIFIER_MAX_TOKENS=500                         # Respuestas cortas
KDD_CLASSIFIER_SEED=42                                # Reproducibilidad

# Self-Consistency (para mejorar resultados)
KDD_CLASSIFIER_SELF_CONSISTENCY_SAMPLES=5             # 5 muestras por votación
KDD_CLASSIFIER_SELF_CONSISTENCY_TEMPERATURE=0.7       # Diversidad en muestras
```

---

## 🚀 Ejecutar Evaluaciones con Claude

Los comandos **no cambian**, solo usa los mismos:

### Evaluar Zero-Shot
```bash
uv run python -m kdd_classifier.cli evaluate zero_shot
```

### Evaluar Few-Shot
```bash
uv run python -m kdd_classifier.cli evaluate few_shot
```

### Evaluar Chain-of-Thought
```bash
uv run python -m kdd_classifier.cli evaluate cot
```

### Evaluar Self-Consistency
```bash
uv run python -m kdd_classifier.cli evaluate self_consistency
```

---

## 📊 Generar Reporte Comparativo

Después de ejecutar las 4 evaluaciones:

```bash
uv run python scripts/generate_report.py
```

**Output:**
- `reports/COMPARATIVE_REPORT.md` - Reporte completo
- `reports/metrics_comparison.png` - Gráfico de métricas
- `reports/confusion_matrices.png` - Matrices de confusión
- `reports/per_class_f1.png` - F1 por clase

---

## 💰 Costos Estimados

**Claude Haiku 3.0 pricing (enero 2024):**
- Input: $0.25 / 1M tokens
- Output: $1.25 / 1M tokens

**Estimación para este proyecto:**

| Evaluación | Muestras | Tokens aprox. | Costo estimado |
|------------|----------|---------------|----------------|
| Zero-Shot | 250 | ~150k input + 25k output | ~$0.07 |
| Few-Shot | 250 | ~200k input + 25k output | ~$0.08 |
| CoT | 250 | ~150k input + 75k output | ~$0.13 |
| Self-Consistency | 250×5 | ~750k input + 375k output | ~$0.66 |
| **TOTAL** | - | - | **~$0.94** |

**Menos de $1 USD para las 4 evaluaciones completas.**

---

## 🔄 Volver a Ollama Local

Si quieres volver a usar llama3.1:8b local, edita `.env`:

```bash
# Comentar Claude
# KDD_CLASSIFIER_MODEL_NAME=anthropic/claude-3-haiku-20240307
# ANTHROPIC_API_KEY=sk-ant-...

# Descomentar Ollama
KDD_CLASSIFIER_MODEL_NAME=ollama_chat/llama3.1:8b
KDD_CLASSIFIER_API_BASE=http://localhost:11434
```

O simplemente **renombra/elimina** el archivo `.env` y el código usará los defaults de `config.py` (Ollama).

---

## 🐛 Solución de Problemas

### Error: "API key not found"

**Causa:** La variable de entorno `ANTHROPIC_API_KEY` no está configurada.

**Solución:**
```bash
# Verifica que el .env tiene tu API key
cat .env | grep ANTHROPIC_API_KEY

# Debe mostrar:
# ANTHROPIC_API_KEY=sk-ant-api03-...
```

### Error: "Invalid API key"

**Causa:** La API key es incorrecta o inválida.

**Solución:**
1. Ve a https://console.anthropic.com/settings/keys
2. Verifica que la key está activa
3. Genera una nueva si es necesaria
4. Actualiza `.env` con la nueva key

### Error: "Rate limit exceeded"

**Causa:** Has excedido el límite de requests por minuto.

**Solución:**
- Espera 1 minuto y vuelve a intentar
- O reduce `KDD_CLASSIFIER_TEST_SAMPLES_PER_CLASS` a 25 (evaluación más rápida)

### El modelo sigue usando Ollama

**Causa:** El archivo `.env` no se está cargando.

**Solución:**
```bash
# Verifica que .env está en la raíz del proyecto
ls -la /Users/bruno/modulo_8/kdd-classifier/.env

# Verifica el contenido
cat .env
```

### Error: "anthropic module not found"

**Causa:** Falta la dependencia de Anthropic.

**Solución:**
```bash
uv sync
# O reinstala:
uv add anthropic
```

---

## 📝 Logs y Debugging

**Ver qué modelo se está usando:**

Cuando ejecutes una evaluación, las primeras líneas del log mostrarán:

```
INFO | Configuring DSPy with model: anthropic/claude-3-haiku-20240307
INFO | Using cloud API: anthropic
SUCCESS | DSPy configured successfully
```

Si ves `ollama_chat/llama3.1:8b`, el `.env` no se está cargando correctamente.

---

## ✅ Checklist Pre-Ejecución

Antes de ejecutar las evaluaciones con Claude, verifica:

- [ ] Tengo una API key válida de Anthropic
- [ ] He editado `.env` con mi API key real
- [ ] El archivo `.env` está en `/Users/bruno/modulo_8/kdd-classifier/.env`
- [ ] La key empieza con `sk-ant-`
- [ ] He ejecutado `uv sync` para instalar dependencias
- [ ] Tengo créditos en mi cuenta de Anthropic (~$1 necesario)

---

## 🎯 Resultados Esperados con Claude

Con Claude Haiku deberías obtener resultados teóricamente superiores:

**Esperado:**
- Zero-Shot: ~40-50% F1 (baseline)
- Few-Shot: ~50-60% F1 (mejora con ejemplos)
- **Chain-of-Thought: ~60-70% F1** (razonamiento explícito)
- **Self-Consistency: ~65-75% F1** (votación + diversidad)

**Comparado con tus resultados actuales (Ollama):**
- Zero-Shot: 37.60% F1
- Few-Shot: 39.20% F1
- CoT: 39.20% F1
- Self-Consistency: 32.80% F1 ❌ (anómalo)

---

## 🚨 Importante: Seguridad de la API Key

**NUNCA subas tu `.env` a git:**

El archivo `.gitignore` ya incluye:
```
.env
```

Esto previene que tu API key se suba al repositorio.

**Verifica:**
```bash
git status
# .env NO debe aparecer en "Changes to be committed"
```

---

## 📧 Soporte

Si tienes problemas:

1. Revisa los logs en consola (muestran errores detallados)
2. Verifica que `.env` está bien configurado
3. Consulta la documentación de Anthropic: https://docs.anthropic.com/
4. Verifica tu uso y créditos: https://console.anthropic.com/settings/billing

---

**¡Buena suerte con las nuevas evaluaciones!** 🚀

Los resultados con Claude deberían reflejar mejor el comportamiento teórico esperado de cada técnica de prompting.
