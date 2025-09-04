# CLAUDE.local.md

Este archivo contiene preferencias y configuraciones específicas del usuario para Claude Code. **Este archivo debe ser personalizado por cada usuario** y no debería ser incluido en el repositorio git.

## Preferencias del Usuario

### Información Personal
- **Usuario**: sgarc
- **Zona Horaria**: GMT-6 (Hora local de México/Centro América)
- **Idioma Preferido**: Español
- **Formato de Fecha**: DD/MM/YYYY

### Configuraciones del Proyecto

#### Base de Datos
- **Tipo Preferido**: PostgreSQL
- **Host Local**: localhost:5432
- **Base de Datos**: cronograma_db
- **Backup Automático**: Habilitado
- **Modo de Desarrollo**: Dual (DB + memoria como fallback)

#### Estilo de Código
- **Comentarios**: Mínimos (solo cuando sea absolutamente necesario)
- **Naming Convention**: snake_case para Python, camelCase para JavaScript
- **Documentación**: Preferir docstrings concisas
- **Logs**: Usar emojis para mejor visibilidad (✅ ❌ ⚠️)

#### PDF Export
- **Formato**: Profesional (sin referencias a herramientas de desarrollo)
- **Columnas**: Todas visibles con ajuste automático
- **Estilo**: Corporativo limpio
- **Idioma**: Español

### Comandos Frecuentes
```bash
# Desarrollo diario
reflex run                    # Modo desarrollo
reflex run --env prod        # Modo producción
python init_db.py            # Reinicializar DB si es necesario

# Base de datos
psql -d cronograma_db -U tu_usuario    # Conectar a PostgreSQL directamente
```

### Patrones de Trabajo Preferidos

#### Flujo de Desarrollo
1. **Planificación**: Usar TodoWrite para tareas complejas
2. **Implementación**: Cambios incrementales con pruebas
3. **Documentación**: Actualizar CLAUDE.md después de cambios importantes
4. **Testing**: Probar tanto en modo desarrollo como producción

#### Estructura de Commits (si se usa git)
- `feat:` - Nueva funcionalidad
- `fix:` - Corrección de bugs  
- `docs:` - Cambios en documentación
- `style:` - Formato, no cambios de lógica
- `refactor:` - Refactoring de código
- `db:` - Cambios relacionados con base de datos

### Herramientas y Extensiones
- **IDE**: Visual Studio Code (preferido)
- **Terminal**: Windows Terminal / PowerShell
- **DB Cliente**: pgAdmin 4 o terminal psql
- **Debugging**: Print statements con emojis para mejor visibilidad

### Configuraciones Específicas del Entorno

#### Variables de Entorno (.env)
```env
# Configuración personal (valores de ejemplo)
DATABASE_URL=postgresql://mi_usuario:mi_password@localhost:5432/cronograma_db
ENVIRONMENT=development
DEBUG_MODE=true
LOG_LEVEL=info
```

#### Configuraciones de IDE
- **Indentación**: 4 espacios para Python
- **Auto-format**: Activado para Python
- **Extensions**: Python, PostgreSQL, Reflex support

### Notas Personales

#### Problemas Conocidos del Usuario
- Al usar `reflex run --env prod`, asegurarse que PostgreSQL esté ejecutándose
- En caso de errores de dependencias, revisar requirements.txt
- PDF muy grandes pueden tardar en generar - normal

#### Shortcuts Personales
- `Ctrl+Shift+P` -> "Reflex: Run" para inicio rápido desde VSCode
- `F5` -> Debug mode en IDE
- `Ctrl+`` ` -> Terminal toggle

## Personalización

**Para personalizar este archivo:**

1. Cambia las configuraciones según tus preferencias
2. Ajusta las rutas y credenciales de base de datos
3. Modifica los comandos según tu entorno
4. Agrega tus propias notas y shortcuts

**Importante:** Nunca commitear este archivo con credenciales reales.

---

*Archivo creado: Septiembre 2025*
*Última actualización: [02/09/2025]*