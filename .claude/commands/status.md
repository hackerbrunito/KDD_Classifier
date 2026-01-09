# Estado del Proyecto KDD Classifier

Analiza y muestra el estado actual del proyecto siguiendo estos pasos:

## 1. Identificar Técnicas Completadas

Busca archivos de resultados en `results/`:

```bash
ls -la results/*.json 2>/dev/null || echo "No results yet"
```

Para cada archivo JSON encontrado, extrae y muestra:
- Técnica evaluada
- Accuracy lograda
- F1-score macro
- Timestamp de ejecución

## 2. Determinar Técnica Actual en Progreso

Revisa qué clasificadores están implementados vs cuáles tienen resultados:

- `zero_shot.py` implementado → resultados existen? → completada / en progreso
- `few_shot.py` implementado → resultados existen? → completada / en progreso
- `chain_of_thought.py` implementado → resultados existen? → completada / en progreso
- `self_consistency.py` implementado → resultados existen? → completada / en progreso

Indica cuál es la técnica actual en la que deberíamos trabajar.

## 3. Tabla Resumen de Métricas

Genera una tabla markdown comparando todas las técnicas completadas:

```
| Técnica           | Accuracy | Precision | Recall | F1-macro | Timestamp |
|-------------------|----------|-----------|--------|----------|-----------|
| zero_shot         | 0.XX     | 0.XX      | 0.XX   | 0.XX     | YYYY-MM-DD|
| few_shot          | 0.XX     | 0.XX      | 0.XX   | 0.XX     | YYYY-MM-DD|
| chain_of_thought  | 0.XX     | 0.XX      | 0.XX   | 0.XX     | YYYY-MM-DD|
| self_consistency  | 0.XX     | 0.XX      | 0.XX   | 0.XX     | YYYY-MM-DD|
```

## 4. Progreso Total

Calcula el porcentaje de completitud:

```
Técnicas completadas: X/4 (XX%)
```

## 5. Checklist de Criterios de Éxito

Marca los siguientes items según corresponda:

- [ ] Zero-shot implementado y evaluado
- [ ] Few-shot implementado y evaluado
- [ ] Chain-of-Thought implementado y evaluado
- [ ] Self-Consistency implementado y evaluado
- [ ] Métricas calculadas para todas las técnicas
- [ ] Matrices de confusión generadas
- [ ] Comparativa entre técnicas realizada
- [ ] Código pasa linting (ruff)
- [ ] Código pasa type checking (mypy)
- [ ] Tests con cobertura > 80%
- [ ] Repositorio en GitHub
- [ ] Informe Markdown generado
- [ ] Informe PDF final listo

## 6. Siguiente Paso Recomendado

Basándose en el análisis anterior, sugiere cuál es el siguiente paso lógico:

- Si no hay resultados: "Ejecutar /setup para inicializar el proyecto"
- Si zero-shot no está evaluado: "Ejecutar /evaluate zero_shot"
- Si zero-shot está completo pero few-shot no: "Implementar y evaluar few-shot"
- Si todas las técnicas están completas: "Generar informe final con /report all"
- etc.

## 7. Advertencias y Pendientes

Revisa si hay problemas o tareas pendientes:

- Dataset descargado?
- Ollama funcionando?
- Archivos de resultados corruptos?
- Tests fallando?
- Código sin formatear?

Muestra advertencias si las hay.
