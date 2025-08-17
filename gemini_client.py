import google.generativeai as genai

# Cliente para interactuar con la API de Google Gemini
class GeminiClient:
    def __init__(self, config_manager, security_manager):
        self.config = config_manager
        self.security = security_manager
        self.modelo_ia = None
        self.chat = None
        self.modelo_actual_nombre = ""
        self.is_initialized = False
    
    # Inicializa la conexión con la API usando la configuración del JSON
    def initialize(self, modelo_override=None):
        clave_api_cifrada = self.config.get("clave_api_cifrada", "")
        clave_api = self.security.descifrar_datos(clave_api_cifrada)
        
        self.modelo_actual_nombre = modelo_override if modelo_override else self.config.get("modelo_seleccionado")

        if clave_api:
            try:
                genai.configure(api_key=clave_api)
                self.modelo_ia = genai.GenerativeModel(self.modelo_actual_nombre)
                self.chat = self.modelo_ia.start_chat(history=[])
                self.is_initialized = True
                print(f"IA de Google Gemini inicializada con el modelo '{self.modelo_actual_nombre}'.")
                return True
            except Exception as e:
                print(f"Error al inicializar IA de Google Gemini con el modelo '{self.modelo_actual_nombre}': {e}")
                self.is_initialized = False
                return False
        else:
            print("API Key no encontrada o no válida.")
            self.is_initialized = False
            return False

    # Envía un mensaje al chat actual y devuelve la respuesta
    def send_message(self, pregunta: str):
        if not self.is_initialized or not self.chat:
            raise ConnectionError("El cliente de IA de Gemini no está inicializado.")
        
        gen_config = self.config.get("generation_config")
        return self.chat.send_message(pregunta, generation_config=gen_config)
    
    # Inicia una nueva sesión de chat, inicia una nueva conversación
    def start_new_chat(self):
        if self.modelo_ia:
            self.chat = self.modelo_ia.start_chat(history=[])
            return True
        return False