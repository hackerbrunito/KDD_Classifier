# PLAN DE EJECUCIÓN - KDD Classifier Project

## Resumen Ejecutivo

Implementación iterativa de 4 técnicas de prompting (zero-shot → few-shot → CoT → self-consistency) para clasificación de intrusiones de red usando DSPy framework.

**Timeline estimado**: 4-6 sesiones de trabajo
**Criterio de éxito**: Memoria PDF con métricas, prompts, comparativas y análisis

---

## Fase 1: Setup Inicial ✓

**Objetivos**:
- Configurar entorno de desarrollo
- Descargar y preparar dataset KDD Cup 1999
- Validar infraestructura básica

**Tareas**:
- [x] Crear estructura de directorios (src-layout)
- [x] Configurar pyproject.toml con uv + PEP 621/735
- [ ] Ejecutar `/setup` para inicializar proyecto
- [ ] Verificar Ollama funcionando con llama3.1:8b
- [ ] Descargar KDD dataset y crear subset balanceado (500 muestras)
- [ ] Configurar pre-commit hooks
- [ ] Ejecutar tests básicos: `uv run pytest`

**Checkpoint**: Dataset preparado, tests pasan, Ollama responde correctamente

**Output esperado**: `data/test_balanced.csv` con 100 muestras por clase (5 clases)

---

## Fase 2: Técnica 1 - Zero-shot

**Objetivos**:
- Implementar baseline sin ejemplos
- Establecer métricas de referencia

**Tareas**:
- [ ] Implementar `KDDClassificationSignature` en `signatures.py`
- [ ] Implementar `ZeroShotClassifier` en `zero_shot.py`
- [ ] Ejecutar `/evaluate zero_shot`
- [ ] Analizar resultados (¿qué clases predice mejor/peor?)
- [ ] Ejecutar `/report zero_shot`

**Checkpoint**: Accuracy baseline obtenida

**Output esperado**:
- `results/zero_shot_results.json`
- `reports/zero_shot_section.md`
- Métricas: accuracy, precision, recall, F1, confusion matrix

**Preguntas a responder**:
- ¿Qué accuracy logra el modelo sin ejemplos?
- ¿Hay clases que confunde sistemáticamente?
- ¿El modelo entiende el dominio de seguridad de redes?

---

## Fase 3: Técnica 2 - Few-shot

**Objetivos**:
- Mejorar baseline añadiendo ejemplos demostrativos
- Cuantificar impacto de los ejemplos

**Tareas**:
- [ ] Seleccionar ejemplos representativos (2-4 por clase)
- [ ] Implementar `FewShotClassifier` en `few_shot.py`
- [ ] Experimentar con diferentes conjuntos de demos
- [ ] Ejecutar `/evaluate few_shot`
- [ ] Comparar con zero-shot: ¿mejora? ¿en qué clases?
- [ ] Ejecutar `/report few_shot`

**Checkpoint**: Mejora cuantificable vs zero-shot

**Output esperado**:
- `results/few_shot_results.json`
- `reports/few_shot_section.md`
- Delta de métricas vs zero-shot

**Preguntas a responder**:
- ¿Cuántos ejemplos son óptimos?
- ¿Qué características de los ejemplos ayudan más?
- ¿Las clases minoritarias (u2r, r2l) mejoran?

---

## Fase 4: Técnica 3 - Chain-of-Thought

**Objetivos**:
- Añadir razonamiento explícito antes de clasificar
- Entender si CoT ayuda en este dominio

**Tareas**:
- [ ] Implementar `ChainOfThoughtClassifier` en `chain_of_thought.py`
- [ ] Ejecutar `/evaluate cot`
- [ ] Analizar razonamientos generados (¿son lógicos?)
- [ ] Comparar con few-shot: ¿el razonamiento mejora accuracy?
- [ ] Ejecutar `/report cot`

**Checkpoint**: Razonamiento coherente + métricas mejoradas (o no)

**Output esperado**:
- `results/cot_results.json`
- `reports/cot_section.md`
- Ejemplos de razonamientos paso a paso

**Preguntas a responder**:
- ¿El razonamiento explícito mejora la clasificación?
- ¿Qué patrones de razonamiento emergen?
- ¿CoT es útil para todas las clases o solo algunas?

---

## Fase 5: Técnica 4 - Self-Consistency

**Objetivos**:
- Maximizar robustez con votación mayoritaria
- Evaluar trade-off accuracy vs costo computacional

**Tareas**:
- [ ] Implementar `SelfConsistencyClassifier` en `self_consistency.py`
- [ ] Configurar n_samples (probar 3, 5, 7)
- [ ] Ejecutar `/evaluate self_consistency`
- [ ] Analizar distribución de votos
- [ ] Comparar con todas las técnicas anteriores
- [ ] Ejecutar `/report self_consistency`

**Checkpoint**: Máxima accuracy alcanzada

**Output esperado**:
- `results/self_consistency_results.json`
- `reports/self_consistency_section.md`
- Análisis de consenso entre predicciones

**Preguntas a responder**:
- ¿La auto-consistencia mejora sobre CoT?
- ¿Cuál es el n_samples óptimo?
- ¿El costo computacional justifica la mejora?

---

## Fase 6: Generación de Informe Final

**Objetivos**:
- Consolidar todos los resultados
- Generar memoria PDF para entrega

**Tareas**:
- [ ] Ejecutar `/report all` para consolidar secciones
- [ ] Generar gráficos comparativos (accuracy, F1, confusion matrices)
- [ ] Escribir secciones de introducción y conclusiones
- [ ] Documentar elementos clave de cada mejora
- [ ] Convertir Markdown a PDF (pandoc o similar)
- [ ] Revisar checklist de entregables

**Checkpoint**: Memoria PDF completa y revisada

**Output esperado**:
- `reports/INFORME_COMPLETO.md`
- `reports/INFORME_COMPLETO.pdf`

**Checklist de entregables**:
- [ ] Tamaño y composición del conjunto de evaluación
- [ ] Para cada técnica: prompt, cambios, métricas, elementos clave
- [ ] Matrices de confusión (4 técnicas)
- [ ] Gráficos comparativos
- [ ] Tabla resumen de métricas
- [ ] Análisis de resultados y conclusiones

---

## (Opcional) Fase 7: Optimización Avanzada

**Si hay tiempo y quieres puntos extra**:

**Tareas opcionales**:
- [ ] Implementar optimizador MIPROv2
- [ ] Comparar prompts optimizados vs manuales
- [ ] Integrar Weights & Biases para tracking
- [ ] Análisis de errores en profundidad

---

## Comandos de Referencia Rápida

```bash
# Verificar estado actual
/status

# Ejecutar evaluación
/evaluate <zero_shot|few_shot|cot|self_consistency>

# Generar reporte
/report <técnica|all>

# Demo interactivo
/demo

# Tests
uv run pytest tests/ -v --cov

# Linting
uv run ruff check . && uv run ruff format .

# Git
git add . && git commit -m "feat(classifiers): add <técnica>" && git push
```

---

## Notas Importantes

1. **Reproducibilidad**: SEED=42 en todos lados
2. **Logging**: Registrar TODAS las predicciones para análisis posterior
3. **Iteración**: Cada técnica debe mejorar la anterior (o entender por qué no)
4. **Supervisión**: Revisar resultados antes de pasar a siguiente fase
5. **Documentación**: Registrar insights y decisiones en tiempo real
