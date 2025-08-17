import customtkinter as ctk
import argparse
import sys
from pathlib import Path

# Añadir el directorio raíz al path para permitir importaciones absolutas
# Esto hace que el script se pueda ejecutar desde cualquier lugar
file = Path(__file__).resolve()
parent, root = file.parent, file.parents[1]
sys.path.append(str(root))

from config import ConfigManager
from security import SecurityManager
from gemini_client import GeminiClient
from ui.main_window import AppGemini


"""
Punto de entrada principal de la aplicación.

1. Parsea los argumentos de la línea de comandos.
2. Configura la apariencia visual de la aplicación.
3. Inicializa los componentes de la lógica de negocio (configuración, seguridad, cliente API).
4. Crea la ventana principal de la interfaz de usuario.
5. Inyecta los componentes de lógica en la UI.
6. Inicia el bucle de eventos de la aplicación.
"""
def main():  
    # Parsear argumentos de la línea de comandos
    parser = argparse.ArgumentParser(
        description="ProyectoA - App para interacturar con API de IA de Google Gemini.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        "--prompt",
        type=str,
        help="Enviar el prompt a mostrar por argumento. Admite cargar el contenido de un fichero.\n"
            "Puede ser una cadena de texto o una ruta a un fichero usando el prefijo [FICHERO].\n"
            "Ejemplo 1: --prompt \"Resume este texto: esto es una prueba de prompt de IA\" \n"
            "Ejemplo 2: --prompt \"[FICHERO]C:\\IA\\prompts\\prompt1_desarrollo.txt\""
    )
    parser.add_argument(
        "--modelo",
        type=str,
        help="Establece este modelo para uso de la conversación actual."
    )
    args = parser.parse_args()

    # Procesar el argumento --pregunta si se ha proporcionado
    pregunta_cargada = None
    if args.prompt:
        prompt_arg = args.prompt
        if prompt_arg.startswith("[FICHERO]"):
            # Se ha proporcionado una ruta de fichero
            ruta_fichero = prompt_arg.replace("[FICHERO]", "").strip()
            try:
                with open(ruta_fichero, 'r', encoding='utf-8') as f:
                    pregunta_cargada = f.read()
                print(f"Prompt cargado correctamente desde '{ruta_fichero}'.")
            except FileNotFoundError:
                print(f"Error: no se pudo encontrar el fichero de prompt en '{ruta_fichero}'. La aplicación continuará sin el prompt inicial.")
            except Exception as e:
                print(f"Error al leer el fichero de promptpregunta: {e}. La aplicación continuará sin el prompt inicial.")
        else:
            # Es una cadena de texto directa
            pregunta_cargada = prompt_arg

    # 2. Configuración de la apariencia global de la aplicación
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")

    # Inicialización de los componentes de lógica de negocio
    #print("Inicializando gestor de configuración y seguridad...")
    config_manager = ConfigManager()
    security_manager = SecurityManager()
    
    #print("Inicializando cliente de la API de Gemini...")
    gemini_client = GeminiClient(config_manager, security_manager)
    gemini_client.initialize(modelo_override=args.modelo)

    # Creación y ejecución de la aplicación de la interfaz gráfica
    #print("Lanzando la interfaz de usuario...")
    app = AppGemini(
        config_manager=config_manager,
        security_manager=security_manager,
        gemini_client=gemini_client,
        pregunta_inicial=pregunta_cargada
    )
    
    # Iniciar el bucle principal de la aplicación
    app.mainloop()

if __name__ == "__main__":
    main()