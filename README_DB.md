# Configuración de Base de Datos PostgreSQL

## Instalación de dependencias

```bash
pip install -r requirements.txt
```

## Configuración

1. **Edita el archivo `.env`** con tus credenciales de PostgreSQL:

```env
DATABASE_URL=postgresql://tu_usuario:tu_password@localhost:5432/cronograma_db
DB_HOST=localhost
DB_PORT=5432
DB_NAME=cronograma_db
DB_USER=tu_usuario
DB_PASSWORD=tu_password
ENVIRONMENT=development
```

2. **Crea la base de datos** en PostgreSQL:

```sql
CREATE DATABASE cronograma_db;
```

## Inicialización

**Ejecuta el script de inicialización:**

```bash
python init_db.py
```

Este script:
- ✅ Prueba la conexión a PostgreSQL
- ✅ Crea las tablas necesarias
- ✅ Verifica que todo esté configurado correctamente

## Ejecutar la aplicación

```bash
reflex run
```

## Funcionalidades

- ✅ **Persistencia**: Los registros se guardan en PostgreSQL
- ✅ **Fallback**: Si la DB no está disponible, usa memoria local
- ✅ **Auto-carga**: Las actividades se cargan automáticamente al iniciar
- ✅ **CRUD completo**: Crear, leer y eliminar actividades
- ✅ **Export PDF**: Funciona con datos de la base de datos

## Estructura de la tabla

```sql
CREATE TABLE activities (
    id SERIAL PRIMARY KEY,
    fecha VARCHAR(10) NOT NULL,
    hora VARCHAR(5) NOT NULL,
    hora_fin VARCHAR(5) NOT NULL,
    planificadas TEXT NOT NULL,
    realizadas TEXT,
    resultados TEXT,
    observaciones TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Solución de problemas

### Error de conexión:
- Verifica que PostgreSQL esté ejecutándose
- Confirma las credenciales en `.env`
- Asegúrate de que la base de datos existe

### La aplicación funciona sin DB:
- Los registros se guardan temporalmente en memoria
- Al configurar la DB correctamente, se sincronizarán automáticamente