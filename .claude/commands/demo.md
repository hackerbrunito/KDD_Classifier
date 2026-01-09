# Demostración Interactiva del Clasificador

Este comando permite probar las técnicas de clasificación de forma interactiva.

**Uso**: `/demo [technique]`

**Argumento opcional**: Técnica específica a probar, o todas si se omite

**Argumento recibido**: $ARGUMENTS

---

## Proceso de Demostración

### 1. Modo de Selección de Muestra

Pregunta al usuario:

```
¿Cómo quieres seleccionar la muestra a clasificar?

A) Seleccionar aleatoriamente del dataset de test
B) Introducir registro personalizado manualmente
C) Usar caso predefinido de ejemplo

Opción (A/B/C):
```

**Opción A**: Selección Aleatoria
```python
import pandas as pd
import random

random.seed(None)  # No usar seed fijo para demostración
df = pd.read_csv("data/test_balanced.csv")
sample = df.sample(n=1).iloc[0]
```

**Opción B**: Entrada Manual
```
Introduce los valores del registro de red (formato CSV):
duration,protocol_type,service,flag,src_bytes,dst_bytes,...

[Usuario introduce valores]
```

**Opción C**: Casos Predefinidos

Ofrecer 5 casos representativos (uno por clase):

```
Selecciona un caso de ejemplo:

1. [normal] Conexión HTTP estándar
2. [dos] Ataque SYN flood
3. [probe] Escaneo de puertos
4. [r2l] Intento de acceso remoto no autorizado
5. [u2r] Escalada de privilegios

Opción (1-5):
```

### 2. Mostrar Información del Registro

Formatea y muestra el registro seleccionado:

```
═══════════════════════════════════════════════════════════════
REGISTRO DE RED SELECCIONADO
═══════════════════════════════════════════════════════════════

Ground Truth: {attack_type}

Características principales:
  • Duration: {duration} segundos
  • Protocol: {protocol_type}
  • Service: {service}
  • Flag: {flag}
  • Src bytes: {src_bytes}
  • Dst bytes: {dst_bytes}
  • Land: {land}
  • Wrong fragment: {wrong_fragment}
  • Urgent: {urgent}
  • Hot: {hot}
  • Failed logins: {num_failed_logins}
  • Logged in: {logged_in}
  • Compromised: {num_compromised}
  • Root shell: {root_shell}
  • Su attempted: {su_attempted}
  • Num root: {num_root}
  • [... otras características relevantes]

═══════════════════════════════════════════════════════════════
```

### 3. Determinar Técnicas a Ejecutar

Si `$ARGUMENTS` especifica una técnica: usar solo esa
Si `$ARGUMENTS` está vacío: usar todas las técnicas implementadas

### 4. Ejecutar Clasificaciones

Para cada técnica:

```
───────────────────────────────────────────────────────────────
TÉCNICA: {TECHNIQUE_NAME}
───────────────────────────────────────────────────────────────

[Instanciar clasificador]

Ejecutando predicción...

[Mostrar tiempo de ejecución]

PREDICCIÓN: {predicted_class}

[Si CoT o Self-Consistency: mostrar detalles adicionales]
```

#### Detalles específicos por técnica:

**Zero-shot**:
```
Predicción directa sin ejemplos: {predicted_class}
Tiempo: {elapsed_time}ms
```

**Few-shot**:
```
Ejemplos utilizados: {num_demos} demos
Predicción: {predicted_class}
Tiempo: {elapsed_time}ms
```

**Chain-of-Thought**:
```
Razonamiento paso a paso:
┌─────────────────────────────────────────────────────────────┐
│ {reasoning_text}                                            │
└─────────────────────────────────────────────────────────────┘

Conclusión: {predicted_class}
Tiempo: {elapsed_time}ms
```

**Self-Consistency**:
```
Ejecutando {n_samples} inferencias independientes...

Resultados individuales:
  1. {pred_1} - {reasoning_1[:50]}...
  2. {pred_2} - {reasoning_2[:50]}...
  3. {pred_3} - {reasoning_3[:50]}...
  4. {pred_4} - {reasoning_4[:50]}...
  5. {pred_5} - {reasoning_5[:50]}...

Distribución de votos:
  • {class_1}: {count_1} votos ({percent_1}%)
  • {class_2}: {count_2} votos ({percent_2}%)
  ...

Predicción final (mayoría): {predicted_class}
Confianza: {confidence}%
Tiempo total: {elapsed_time}ms
```

### 5. Comparar con Ground Truth

Para cada técnica, mostrar si acertó:

```
Ground Truth: {true_class}
Predicción:   {predicted_class}  {✓ o ✗}
```

### 6. Resumen Comparativo

Tabla resumen de todas las técnicas ejecutadas:

```
═══════════════════════════════════════════════════════════════
RESUMEN COMPARATIVO
═══════════════════════════════════════════════════════════════

Ground Truth: {true_class}

Técnica           | Predicción  | Correcto | Tiempo
------------------|-------------|----------|--------
Zero-shot         | {pred}      | {✓/✗}    | {time}ms
Few-shot          | {pred}      | {✓/✗}    | {time}ms
Chain-of-Thought  | {pred}      | {✓/✗}    | {time}ms
Self-Consistency  | {pred}      | {✓/✗}    | {time}ms

Técnicas correctas: {n_correct}/4
```

### 7. Análisis Explicativo

Analiza los resultados y explica:

```
ANÁLISIS:

¿Por qué algunas técnicas acertaron y otras no?

{Explicación contextual basada en:}
- Características del registro
- Tipo de ataque
- Qué información aprovechó cada técnica
- Dónde se equivocaron y por qué

Insight clave: {Lección aplicable}
```

### 8. Opción de Continuar

```
¿Quieres probar con otra muestra? (S/N):
```

Si "S": repetir proceso desde paso 1
Si "N": finalizar demo

---

## Casos Predefinidos de Ejemplo

### Caso 1: Normal

```csv
0,tcp,http,SF,215,45076,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,1,1,0.00,0.00,0.00,0.00,1.00,0.00,0.00,0,0,0.00,0.00,0.00,0.00,0.00,0.00,0.00,0.00
```

Descripción: Conexión HTTP normal completada (SF flag), tráfico legítimo.

### Caso 2: DoS (neptune)

```csv
0,tcp,private,REJ,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,124,124,1.00,1.00,0.00,0.00,0.01,0.00,0.00,255,254,1.00,0.01,0.00,0.00,0.00,0.00,0.00,0.00
```

Descripción: SYN flood - múltiples conexiones rechazadas, indicadores de DoS.

### Caso 3: Probe (portsweep)

```csv
1,tcp,private,S0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10,10,1.00,1.00,0.00,0.00,1.00,0.00,0.00,255,10,0.04,0.06,0.00,0.00,0.00,0.00,1.00,1.00
```

Descripción: Escaneo de puertos - múltiples conexiones a diferentes servicios.

### Caso 4: R2L (guess_passwd)

```csv
0,tcp,ftp,SF,5,464,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,1,1,0.00,0.00,1.00,1.00,1.00,0.00,0.00,0,0,0.00,0.00,0.00,0.00,0.00,0.00,0.00,0.00
```

Descripción: Intento de adivinar contraseña FTP - múltiples intentos fallidos de login.

### Caso 5: U2R (buffer_overflow)

```csv
0,tcp,telnet,SF,1196,1184,0,0,0,0,0,1,0,3,2,1,0,0,0,0,0,0,1,1,0.00,0.00,0.00,0.00,1.00,0.00,0.00,0,0,0.00,0.00,0.00,0.00,0.00,0.00,0.00,0.00
```

Descripción: Buffer overflow en telnet - indicadores de compromiso y root shell.

---

## Notas Importantes

- **Reproducibilidad**: Para demos aleatorias, NO usar seed fijo
- **Performance**: Advertir que self-consistency puede tardar ~30 segundos
- **Educación**: Explicar claramente el razonamiento de cada técnica
- **Interactividad**: Hacer la experiencia pedagógica y entretenida
- **Errores**: Manejar gracefully si Ollama no responde
