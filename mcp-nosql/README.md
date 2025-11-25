# MCP NoSQL Server

🚀 **Servidor MCP para consultas NoSQL con Fury CLI**

## 🏃‍♂️ Inicio Rápido (3 pasos)

```bash
# 1. Setup completo (instala dependencias y configura)
./setup.sh

# 2. Copia la configuración generada a tu IDE
cp claude_desktop_config.json ~/Library/Application\ Support/Claude/claude_desktop_config.json

# 3. Reinicia tu IDE
```

**¡Listo!** El servidor MCP estará disponible como "nosql" en tu IDE.

## 📋 Requisitos

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) instalado
- Fury CLI configurado

## Uso

### Opción 1: Ejecutar directamente con uv

```bash
uv run nosql_stdio_server.py
```

### Opción 2: Usando el script instalado

```bash
# Después de instalar con -e .
nosql-mcp
```

### Opción 3: Como punto de entrada en Python

```bash
python nosql_stdio_server.py
```

## 🔧 Configuración para tu IDE

### Claude Desktop

```bash
# El setup genera automáticamente claude_desktop_config.json
./setup.sh

# Copia la configuración generada
cp claude_desktop_config.json ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

### Otros IDEs

Copia el contenido de `claude_desktop_config.json` generado al archivo de configuración MCP de tu IDE.

## 🛠️ Herramientas Disponibles

### `execute_nosql_query`
Ejecuta consultas NoSQL en ambientes TEST/STAGE/PROD.

### `count_nosql_records`
Cuenta registros con filtros opcionales.

**Ejemplos de uso:**
- `execute_nosql_query("TEST", "EVENT", limit=10)` - Últimos 10 eventos
- `count_nosql_records("PROD", "SPR", query='{"type": "po_created"}')` - Contar POs creados

## 📊 Mapeos

- **Ambientes:** TEST → `3PL-INTEGRATOR-TEST`, STAGE → `3plintegratorstage`, PROD → `3PL-INTEGRATOR-PROD`
- **Colecciones:** PROCESS → `process`, SPR → `SALE-PROCESS-RECORD`, EVENT → `event`

## ⚠️ Requisitos Previos

1. **Fury CLI instalado y configurado:**
   ```bash
   which fury
   fury --version
   fury login
   ```

2. **Acceso a los ambientes NoSQL** y permisos de consulta

## 🧪 Desarrollo (opcional)

```bash
# Tests
make test

# Verificar setup
make check

# Actualizar docs
make docs
```

---

## Solución de Problemas

### Error: "fury command not found"

**Problema:** El CLI de Fury no está instalado o no se puede encontrar en el PATH.

**Solución:**

1. **Instalar Fury CLI:**
   ```bash
   # Descargar e instalar Fury CLI según las instrucciones de tu empresa
   # Generalmente es algo como:
   curl -fsSL https://url-de-fury/install.sh | bash
   ```

2. **Verificar instalación:**
   ```bash
   which fury
   fury --version
   ```

3. **Asegurar que esté en el PATH:**
   ```bash
   # Si fury está instalado pero no en PATH, puedes:
   export PATH="$PATH:/ruta/a/fury/bin"

   # O crear un enlace simbólico:
   sudo ln -s /ruta/a/fury/bin/fury /usr/local/bin/fury
   ```

4. **Configurar autenticación:**
   ```bash
   fury login
   # Sigue las instrucciones para autenticarte
   ```

5. **Verificar acceso a ambientes:**
   ```bash
   fury services list
   ```

**Nota:** El servidor MCP busca automáticamente el comando `fury` en:
- El PATH del sistema
- Ubicaciones comunes (`~/.fury/`, `/opt/homebrew/bin/`, etc.)
- Perfiles de shell (`.bashrc`, `.zshrc`, etc.)

Si tienes fury instalado en una ubicación no estándar, asegúrate de que esté en el PATH.

### Error: "Permission denied"

Asegúrate de que fury esté autenticado:

```bash
fury login
```

### El servidor no inicia

```bash
# Verificar que todas las dependencias estén instaladas
make check

# Verificar que Fury esté configurado
./setup_fury.sh

# Ejecutar con logs detallados
uv run python nosql_stdio_server.py 2>&1 | head -20
```

### Claude Desktop no detecta el servidor

1. **Verifica que el servidor esté corriendo:**
   ```bash
   make check
   ```

2. **Revisa la configuración:**
   Verifica que el path en `claude_desktop_config.json` sea correcto

3. **Revisa los logs de Claude:**
   - macOS: `~/Library/Logs/Claude/`
   - Windows: `%APPDATA%\Claude\logs\`

4. **Reinicia Claude Desktop** completamente (cierra y abre)

---

**⚽ Si puedes ver esta pelota de fútbol, significa que Claude está leyendo correctamente el README.md**
