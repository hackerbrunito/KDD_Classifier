# Generación de Sección del Informe

Este comando genera secciones del informe final en formato Markdown.

**Uso**: `/report <technique|all>`

**Opciones válidas**: `zero_shot`, `few_shot`, `cot`, `self_consistency`, `all`

**Argumento recibido**: $ARGUMENTS

---

## Proceso de Generación

### 1. Validar Argumento

- Si `$ARGUMENTS` es `all`: generar todas las secciones + informe consolidado
- Si es una técnica específica: generar solo esa sección
- Si es inválido: mostrar error y opciones disponibles

### 2. Cargar Resultados

Para la técnica especificada, lee `results/{technique}_results.json`:

```python
import json

with open(f"results/{technique}_results.json") as f:
    results = json.load(f)
```

Si el archivo no existe, error: "Ejecuta primero /evaluate {technique}"

### 3. Generar Sección Markdown

Para cada técnica, crear un documento con la siguiente estructura:

```markdown
# {TÉCNICA}: {Nombre Descriptivo}

## 1. Descripción de la Técnica

[Explicación de qué es esta técnica de prompting y cómo funciona]

**Características principales**:
- Punto 1
- Punto 2
- Punto 3

**Cuándo usar**: [Escenarios apropiados]

**Ventajas**:
- Ventaja 1
- Ventaja 2

**Limitaciones**:
- Limitación 1
- Limitación 2

## 2. Implementación

### Signature Utilizada

```python
[Código de la Signature DSPy]
```

### Módulo DSPy

```python
[Código del clasificador]
```

**Decisiones de diseño**:
- Por qué se estructuró así
- Qué parámetros se configuraron
- Justificación de elecciones

## 3. Prompt Final Generado

[Mostrar un ejemplo del prompt real que DSPy genera y envía al LM]

```
[Ejemplo de prompt]
```

## 4. Cambios Introducidos respecto a la Técnica Anterior

[Si no es zero-shot, explicar qué se añadió/modificó vs la técnica anterior]

**Hipótesis**: [Por qué esperamos que esto mejore los resultados]

## 5. Resultados Obtenidos

### Métricas Globales

| Métrica          | Valor   |
|------------------|---------|
| Accuracy         | XX.XX%  |
| Precision (macro)| XX.XX%  |
| Recall (macro)   | XX.XX%  |
| F1-score (macro) | XX.XX%  |

### Métricas por Clase

| Clase   | Precision | Recall | F1-score | Support |
|---------|-----------|--------|----------|---------|
| normal  | XX.XX%    | XX.XX% | XX.XX%   | 100     |
| dos     | XX.XX%    | XX.XX% | XX.XX%   | 100     |
| probe   | XX.XX%    | XX.XX% | XX.XX%   | 100     |
| r2l     | XX.XX%    | XX.XX% | XX.XX%   | 100     |
| u2r     | XX.XX%    | XX.XX% | XX.XX%   | 100     |

### Matriz de Confusión

```
              Predicted
           normal  dos  probe  r2l  u2r
Actual
normal        XX    XX    XX    XX   XX
dos           XX    XX    XX    XX   XX
probe         XX    XX    XX    XX   XX
r2l           XX    XX    XX    XX   XX
u2r           XX    XX    XX    XX   XX
```

[Opcional: visualización con heatmap si se genera imagen]

## 6. Análisis de Resultados

### Rendimiento por Clase

**Mejores clasificaciones**:
- [Clase con mejor F1]: [Análisis de por qué]

**Peores clasificaciones**:
- [Clase con peor F1]: [Análisis de por qué]

### Confusiones Comunes

[Analizar matriz de confusión]

- ¿Qué clases se confunden entre sí?
- ¿Por qué podría estar pasando esto?
- ¿Tiene sentido desde el punto de vista del dominio?

### Comparación con Técnica Anterior

[Si aplica]

| Métrica          | Técnica Anterior | Esta Técnica | Delta    |
|------------------|------------------|--------------|----------|
| Accuracy         | XX.XX%           | XX.XX%       | +XX.XX%  |
| F1-macro         | XX.XX%           | XX.XX%       | +XX.XX%  |

[Gráfico de barras comparando métricas - si se genera]

## 7. Elementos Clave que Produjeron Mejora

[Lista específica de elementos que contribuyeron a la mejora]

1. **[Elemento 1]**: [Por qué fue importante]
2. **[Elemento 2]**: [Por qué fue importante]
3. **[Elemento 3]**: [Por qué fue importante]

## 8. Ejemplos de Predicciones

### Caso Exitoso

**Registro de red**:
```
[Ejemplo de input]
```

**Ground truth**: [clase real]

[Si CoT/Self-Consistency: mostrar razonamiento]

**Predicción**: [clase predicha] ✓

**Por qué funcionó**: [Análisis]

### Caso Fallido

**Registro de red**:
```
[Ejemplo de input]
```

**Ground truth**: [clase real]

[Si CoT/Self-Consistency: mostrar razonamiento]

**Predicción**: [clase predicha] ✗

**Por qué falló**: [Análisis]

## 9. Lecciones Aprendidas

[Insights clave de esta técnica]

- Lección 1
- Lección 2
- Lección 3

## 10. Conclusiones

[Resumen de la técnica y su efectividad para este problema específico]

---

*Timestamp*: {timestamp}
*Configuración*: {model}, seed={seed}, temperature={temperature}
```

### 4. Guardar Sección

Guarda en `reports/{technique}_section.md`

### 5. Si $ARGUMENTS == "all": Generar Informe Completo

Consolida todas las secciones en `reports/INFORME_COMPLETO.md`:

```markdown
# INFORME FINAL - Clasificador de Intrusiones de Red con Prompt Engineering

**Asignatura**: Módulo 8 - Prompt Engineering y MCPs
**Programa**: Máster en IA Aplicada a la Ciberseguridad (UCAM)
**Fecha**: {fecha}

---

## Resumen Ejecutivo

[Resumen de 1-2 párrafos del proyecto]

## Introducción

### Objetivo del Proyecto

[Describir objetivo de la práctica]

### Dataset Utilizado

**KDD Cup 1999**:
- Descripción del dataset
- Preprocesamiento realizado
- Subconjunto de evaluación: 500 muestras (100 por clase)
- Clases: normal, dos, probe, r2l, u2r

### Metodología

[Descripción del enfoque iterativo con DSPy]

---

[INCLUIR TODAS LAS SECCIONES DE TÉCNICAS]

---

## Comparativa Global

### Tabla Resumen

| Técnica          | Accuracy | Precision | Recall | F1-macro |
|------------------|----------|-----------|--------|----------|
| Zero-shot        | XX.XX%   | XX.XX%    | XX.XX% | XX.XX%   |
| Few-shot         | XX.XX%   | XX.XX%    | XX.XX% | XX.XX%   |
| Chain-of-Thought | XX.XX%   | XX.XX%    | XX.XX% | XX.XX%   |
| Self-Consistency | XX.XX%   | XX.XX%    | XX.XX% | XX.XX%   |

### Gráficos Comparativos

[Instrucciones para generar gráficos con matplotlib/seaborn]

1. Gráfico de barras: Accuracy por técnica
2. Gráfico de líneas: Evolución de métricas
3. Heatmaps: 4 matrices de confusión lado a lado

## Conclusiones Generales

### Hallazgos Principales

1. [Hallazgo 1]
2. [Hallazgo 2]
3. [Hallazgo 3]

### Técnica Más Efectiva

[Análisis de cuál técnica funcionó mejor y por qué]

### Aprendizajes sobre Prompt Engineering

[Lecciones aplicables a otros dominios]

### Limitaciones del Estudio

[Reconocer limitaciones]

### Trabajo Futuro

[Posibles mejoras y extensiones]

---

## Referencias

- [KDD Cup 1999 Dataset](https://kdd.ics.uci.edu/databases/kddcup99/kddcup99.html)
- [DSPy Documentation](https://dspy.ai)
- [Papers relevantes]

---

## Anexos

### A. Configuración Técnica

```yaml
Hardware: MacBook Air M3, 16GB RAM
Software: Ollama, llama3.1:8b
Framework: DSPy 2.5+
Python: 3.11+
Seed: 42
```

### B. Repositorio de Código

[URL del repositorio GitHub]
```

### 6. Generar Visualizaciones

Si se solicita `all`, generar gráficos:

```python
import matplotlib.pyplot as plt
import seaborn as sns

# Gráfico de comparación de accuracy
plt.figure(figsize=(10, 6))
sns.barplot(x=techniques, y=accuracies)
plt.title("Comparación de Accuracy entre Técnicas")
plt.ylabel("Accuracy (%)")
plt.savefig("reports/comparison_accuracy.png")

# Heatmaps de matrices de confusión
fig, axes = plt.subplots(2, 2, figsize=(12, 12))
# ... generar 4 heatmaps
plt.savefig("reports/confusion_matrices.png")
```

### 7. Mostrar Preview

Muestra las primeras 100 líneas del informe generado:

```bash
head -n 100 reports/INFORME_COMPLETO.md
```

Y un resumen:

```
✓ Informe completo generado: reports/INFORME_COMPLETO.md
✓ Secciones incluidas: 4/4
✓ Total de líneas: XXX
✓ Gráficos generados: 2

Siguiente paso: Revisar el informe y generar PDF con:
  pandoc reports/INFORME_COMPLETO.md -o reports/INFORME_COMPLETO.pdf
```

---

## Notas

- Asegurar que los resultados existen antes de generar el reporte
- Incluir análisis cualitativos, no solo métricas
- Explicar el "por qué" de cada resultado
- Conectar hallazgos con teoría de prompt engineering
