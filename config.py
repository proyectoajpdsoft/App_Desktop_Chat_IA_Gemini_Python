import json
import os

# Constantes de ficheros y Logs
FICHERO_PROMPTS = 'prompts.json'
FICHERO_LOG = 'chat_log.txt'
FICHERO_CONFIG = 'config.json'
FICHERO_CLAVE_SECRETA = 'secret.key'

# Constantes del modelo de IA para Gemini (modelo y valores de configuración)
MODELOS_COMUNES = ["gemini-1.5-pro-latest", "gemini-1.5-flash-latest", "gemini-1.0-pro", "gemini-pro-vision"]
GENERATION_CONFIG_DEFECTO = {
    "temperature": 0.2,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 8192
}

# Constantes de la interfaz (colores)
COLORES_POR_DEFECTO = {
    "fondo_memo": "#2B2B2B",
    "texto_usuario": "#33AFFF",
    "texto_ia": "#40E0D0",
    "fondo_seleccion": "#005A9E"
}

# Gestiona la carga y guardado de la configuración de la aplicación
class ConfigManager:
    def __init__(self):
        self.config = {}
        self.cargar_configuracion()

    def get(self, key, default=None):
        return self.config.get(key, default)

    def set(self, key, value):
        self.config[key] = value

    # Carga el fichero de configuración o crea uno nuevo con valores por defecto
    def cargar_configuracion(self):
        config_defecto = {
            "clave_api_cifrada": "",
            "modelo_seleccionado": MODELOS_COMUNES[0],
            "generation_config": GENERATION_CONFIG_DEFECTO.copy(),
            "colores": COLORES_POR_DEFECTO.copy()
        }
        if os.path.exists(FICHERO_CONFIG):
            try:
                with open(FICHERO_CONFIG, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                # Asegura que todas las claves existan
                for clave, valor_defecto in config_defecto.items():
                    if clave not in self.config:
                        self.config[clave] = valor_defecto
                    elif isinstance(valor_defecto, dict):
                        for sub_clave, sub_valor_defecto in valor_defecto.items():
                            if sub_clave not in self.config.get(clave, {}):
                                self.config[clave][sub_clave] = sub_valor_defecto
            except json.JSONDecodeError:
                self.config = config_defecto
        else:
            self.config = config_defecto
        self.guardar_configuracion()

    # Guarda la configuración actual en el fichero JSON
    def guardar_configuracion(self):
        with open(FICHERO_CONFIG, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=4, ensure_ascii=False)