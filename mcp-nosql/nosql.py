AR000H3JGV9XJJQ:~ esanz$ cat nosql_cli.py
#!/usr/bin/env python3
import argparse
import os
import sys
import subprocess

def get_app_name(env):
    if env == "TEST":
        return "3PL-INTEGRATOR-TEST"
    elif env == "STAGE":
        return "3plintegratorstage"
    elif env == "PROD":
        return "3PL-INTEGRATOR-PROD"
    else:
        return "3PL-INTEGRATOR-TEST"

def get_collection_name(env, col):
    """Retorna el nombre correcto de colección según el ambiente"""
    if env == "PROD":
        # En PROD SPR se llama SALE-PROCESS-RECORD
        return {
            "PROCESS": "process",
            "SPR": "SALE-PROCESS-RECORD",
            "EVENT": "event"
        }.get(col, "process")
    else:
        # En TEST y STAGE SPR también se llama SALE-PROCESS-RECORD
        return {
            "PROCESS": "process",
            "SPR": "SALE-PROCESS-RECORD",
            "EVENT": "event"
        }.get(col, "process")

def main():
    parser = argparse.ArgumentParser(
        description="Ejecutar consultas NoSQL en 3PL",
        epilog="""
Ejemplos de uso:
  python3 nosql_cli.py test event                    # Consulta básica
  python3 nosql_cli.py stage process                 # Ambiente stage
  python3 nosql_cli.py prod spr                      # Ambiente prod
  python3 nosql_cli.py test event query.json result.json  # Archivos personalizados

Colecciones disponibles:
  PROCESS → process
  SPR → SALE-PROCESS-RECORD (en todos los ambientes)
  EVENT → event

Ambientes disponibles:
  test → 3PL-INTEGRATOR-TEST
  stage → 3plintegratorstage
  prod → 3PL-INTEGRATOR-PROD

Archivos por defecto:
  Payload: payload.json
  Output: out.json
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("environment", help="Ambiente: test, stage o prod")
    parser.add_argument("collection", help="Colección: PROCESS, SPR, o EVENT")
    parser.add_argument("payload_file", nargs="?", default="payload.json", help="Archivo payload (default: payload.json)")
    parser.add_argument("output_file", nargs="?", default="out.json", help="Archivo salida (default: out.json)")

    args = parser.parse_args()

    # Normalizar a mayúsculas
    args.environment = args.environment.upper()
    args.collection = args.collection.upper()

    # Validar
    if args.environment not in ["TEST", "STAGE", "PROD"]:
        print(f"❌ Error: Ambiente '{args.environment}' no válido")
        print("   Ambientes disponibles: test, stage, prod")
        sys.exit(1)

    # Solo aceptar EVENT (no EVENTS)
    if args.collection not in ["PROCESS", "SPR", "EVENT"]:
        print(f"❌ Error: Colección '{args.collection}' no válida")
        print("   Colecciones disponibles: PROCESS, SPR, EVENT")
        print("   (se mapean automáticamente a los nombres correctos)")
        sys.exit(1)

    # Verificar archivo payload existe
    if not os.path.exists(args.payload_file):
        print(f"❌ Error: Archivo de payload '{args.payload_file}' no encontrado")
        sys.exit(1)

    # Crear archivo de salida si no existe
    if not os.path.exists(args.output_file):
        print(f"🆕 Archivo de salida '{args.output_file}' no existe. Creándolo...")
        try:
            with open(args.output_file, 'w') as f:
                f.write('')  # crea archivo vacío
        except Exception as e:
            print(f"❌ No se pudo crear '{args.output_file}': {e}")
            sys.exit(1)

    # Obtener nombres y ejecutar
    app_name = get_app_name(args.environment)
    collection_name = get_collection_name(args.environment, args.collection)

    # Leer y mostrar contenido del payload
    try:
        with open(args.payload_file, 'r') as f:
            payload_content = f.read()
            print(f"🐛 DEBUG - Contenido del payload:")
            print(f"   {payload_content.strip()}")
    except Exception as e:
        print(f"🐛 DEBUG - Error leyendo payload: {e}")

    # Ejecutar fury primero con confirmación automática
    fury_cmd = f"fury services nosql find {app_name} {collection_name} {args.payload_file} {args.output_file}"

    print(f"🔍 Ejecutando consulta en {args.environment}")
    print(f"📊 Base de datos: {app_name}")
    print(f"📋 Colección: {args.collection} → {collection_name}")
    print(f"📄 Payload: {args.payload_file}")
    print(f"📤 Output: {args.output_file}")
    print(f"🐛 DEBUG - Comando completo: {fury_cmd}")
    print(f"🐛 DEBUG - Collection name: {collection_name}")
    print(f"🐛 DEBUG - Environment: {args.environment}")
    print(f"🐛 DEBUG - App name: {app_name}")
    print(f"🐛 DEBUG - Ruta absoluta payload: {os.path.abspath(args.payload_file)}")
    print(f"🐛 DEBUG - Ruta absoluta output: {os.path.abspath(args.output_file)}")
    print("-" * 50)

    try:
        # Ejecutar fury con confirmación automática
        result = subprocess.run(f'echo "y" | {fury_cmd}', shell=True, capture_output=True, text=True)

        # Verificar si el comando se ejecutó
        if result.returncode == 0:
            print("✅ Comando ejecutado correctamente")
            # Si fury se ejecutó correctamente, mostrar el contenido del output
            if os.path.exists(args.output_file):
                print("\n📄 Resultados:")
                print("-" * 30)
                with open(args.output_file, 'r') as f:
                    content = f.read()
                    print(content)
                    if not content.strip():
                        print("⚠️  El archivo de salida está vacío")
            else:
                print("❌ No se generó el archivo de salida")
        else:
            print(f"❌ Error ejecutando fury (código {result.returncode})")
            if result.stderr:
                print(f"Error details: {result.stderr}")
            # Revisar logs de fury si existen
            log_file = os.path.expanduser("~/.fury/logs/fury-client.log")
            if os.path.exists(log_file):
                print(f"\n📋 Revisando logs de Fury para {app_name}...")
                try:
                    with open(log_file, 'r') as f:
                        lines = f.readlines()
                        # Buscar las últimas líneas que contengan el nombre de la BD
                        relevant_lines = []
                        for line in reversed(lines):
                            if app_name.lower() in line.lower():
                                relevant_lines.append(line.strip())
                                if len(relevant_lines) >= 3:  # Máximo 3 líneas relevantes
                                    break

                        if relevant_lines:
                            for line in relevant_lines:
                                if "ERROR" in line or "404" in line or "500" in line:
                                    print(f"🔍 {line}")
                                elif "Request made" in line or "Request sent" in line:
                                    print(f"📡 {line}")
                        else:
                            print("ℹ️  No se encontraron logs recientes para esta consulta")

                except Exception:
                    pass

    except Exception as e:
        print(f"❌ Error inesperado: {e}")

if __name__ == "__main__":
    main()