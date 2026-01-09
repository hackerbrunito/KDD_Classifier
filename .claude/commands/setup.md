# Setup del Proyecto KDD Classifier

Ejecuta los siguientes pasos en orden para inicializar el proyecto:

## 1. Verificar Ollama

Comprueba que Ollama está corriendo y el modelo está disponible:

```bash
ollama list
```

Si `llama3.1:8b` no aparece, descárgalo:

```bash
ollama pull llama3.1:8b
```

Verifica que funciona:

```bash
ollama run llama3.1:8b "What is network intrusion detection?"
```

## 2. Inicializar Proyecto Python

Si no existe `uv.lock`, inicializa el proyecto:

```bash
cd kdd-classifier
uv sync
```

Esto instalará todas las dependencias declaradas en `pyproject.toml`.

## 3. Descargar Dataset KDD Cup 1999

El dataset debe descargarse desde UCI ML Repository. Implementa la función en `src/kdd_classifier/data/loader.py` que:

1. Descarga `kddcup.data_10_percent.gz` desde: https://kdd.ics.uci.edu/databases/kddcup99/kddcup.data_10_percent.gz
2. Extrae el archivo
3. Lee los datos en un DataFrame de pandas
4. Aplica nombres de columnas del dataset KDD
5. Mapea los ataques específicos a las 5 categorías principales (normal, dos, probe, r2l, u2r)

## 4. Crear Subconjunto Balanceado para Test

Genera un subconjunto estratificado de 100 muestras por clase (total 500):

- Usa SEED=42 para reproducibilidad
- Estratificación por clase para balancear
- Guarda en `data/test_balanced.csv`

Muestra estadísticas del dataset generado:
- Total de muestras
- Muestras por clase
- Distribución de características principales

## 5. Configurar Git y Pre-commit

Si el proyecto no está bajo control de versiones:

```bash
git init
git add .
git commit -m "chore: initial project setup"
```

Instala pre-commit hooks:

```bash
uv run pre-commit install
```

## 6. Verificación Final

Ejecuta los siguientes comandos para validar el setup:

```bash
# Type checking
uv run mypy src/

# Linting
uv run ruff check .

# Formatting check
uv run ruff format --check .

# Tests (pueden fallar si aún no hay implementación)
uv run pytest tests/ -v --tb=short || echo "Tests pendientes de implementación"
```

## 7. Mostrar Estado del Proyecto

Al finalizar, muestra:

- ✓ Ollama configurado y funcionando
- ✓ Dataset descargado y subconjunto creado
- ✓ Dependencias instaladas
- ✓ Pre-commit hooks configurados
- ✓ Estructura de directorios validada

Sugerencia de siguiente paso: Implementar la primera técnica (zero-shot) o ejecutar `/status` para ver el progreso.
