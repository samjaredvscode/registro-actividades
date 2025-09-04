#!/usr/bin/env python3
"""
Script para inicializar la base de datos PostgreSQL.
Ejecutar este script antes de usar la aplicación por primera vez.
"""

import sys
import os

# Agregar el directorio actual al path para imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from cronograma_actividades.database import test_connection, init_database, SessionLocal

def main():
    """Función principal para inicializar la base de datos."""
    print("🚀 Iniciando configuración de base de datos PostgreSQL...")
    print("-" * 50)
    
    # 1. Probar conexión
    print("1️⃣  Probando conexión a PostgreSQL...")
    if not test_connection():
        print("❌ No se pudo conectar a PostgreSQL.")
        print("   Verifica las credenciales en el archivo .env")
        return False
    
    # 2. Crear tablas
    print("2️⃣  Creando tablas...")
    if not init_database():
        print("❌ Error creando tablas.")
        return False
    
    # 3. Verificar tablas creadas
    print("3️⃣  Verificando tablas creadas...")
    try:
        db = SessionLocal()
        result = db.execute("SELECT COUNT(*) FROM activities")
        count = result.scalar()
        db.close()
        print(f"✅ Tabla 'activities' creada correctamente (registros: {count})")
    except Exception as e:
        print(f"❌ Error verificando tablas: {e}")
        return False
    
    print("-" * 50)
    print("✅ ¡Base de datos configurada correctamente!")
    print("📝 Ahora puedes ejecutar: reflex run")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)