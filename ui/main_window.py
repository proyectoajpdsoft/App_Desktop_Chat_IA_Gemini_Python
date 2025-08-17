import customtkinter as ctk
from datetime import datetime

from config import FICHERO_LOG
from .chat_tab import ChatTab
from .prompts_tab import PromptsTab
from .config_tab import ConfigTab

"""
Clase principal de la aplicación. Gestiona la ventana, las pestañas y la
comunicación entre los componentes de la UI y la lógica de negocio
"""
class AppGemini(ctk.CTk):
    def __init__(self, config_manager, security_manager, gemini_client, pregunta_inicial=None):
        super().__init__()

        self.config_manager = config_manager
        self.security_manager = security_manager
        self.gemini_client = gemini_client
        self.pregunta_inicial = pregunta_inicial

        # Configuración de la ventana principal
        self.title("ProyectoA - Cliente IA Google Gemini")
        self.ancho_inicial, self.alto_inicial = 950, 700
        self.geometry(f"{self.ancho_inicial}x{self.alto_inicial}")
        self.centrar_ventana()
        
        # Creación de las pestañas
        self.vista_pestanas = ctk.CTkTabview(self, anchor="w")
        self.vista_pestanas.pack(expand=True, fill="both", padx=10, pady=5)

        # Instanciar cada pestaña, pasándole los gestores y callbacks necesarios
        self.chat_tab = ChatTab(
            master=self.vista_pestanas.add("Chat"),
            gemini_client=self.gemini_client,
            config_manager=self.config_manager,
            status_update_callback=self.actualizar_barra_estado,
            pregunta_inicial=self.pregunta_inicial
        )
        self.prompts_tab = PromptsTab(
            master=self.vista_pestanas.add("Gestionar prompts"),
            prompts_updated_callback=self._on_prompts_updated
        )
        self.config_tab = ConfigTab(
            master=self.vista_pestanas.add("Configuración"),
            config_manager=self.config_manager,
            security_manager=self.security_manager,
            config_applied_callback=self._on_config_applied
        )
        
        # Barra de estado
        self.barra_estado = ctk.CTkLabel(self, text="", anchor="w")
        self.barra_estado.pack(side="bottom", fill="x", padx=10, pady=(0, 5))
        
        # Inicialización Final
        
        # CORRECCIÓN: Se añade esta línea.
        # Indicamos a la pestaña de Chat que cargue la lista de prompst del fichero JSON
        self.chat_tab.refrescar_prompts(self.prompts_tab.prompts_predefinidos)

        self.chat_tab.aplicar_colores_tema()
        self.actualizar_barra_estado()
        self.registrar_log("Aplicación iniciada")

    # Centra la ventana principal en la pantalla
    def centrar_ventana(self):
        self.update_idletasks()
        ancho_pantalla, alto_pantalla = self.winfo_screenwidth(), self.winfo_screenheight()
        x = (ancho_pantalla / 2) - (self.ancho_inicial / 2)
        y = (alto_pantalla / 2) - (self.alto_inicial / 2)
        self.geometry(f'{self.ancho_inicial}x{self.alto_inicial}+{int(x)}+{int(y)}')

    # Actualiza el texto de la barra de estado inferior
    def actualizar_barra_estado(self, texto_estado=None):
        if texto_estado is None:
            texto_estado = "Iniciada OK" if self.gemini_client.is_initialized else "API Key no configurada"
        
        modelo_nombre = self.gemini_client.modelo_actual_nombre or "N/A"
        texto_completo = f"Modelo: {modelo_nombre} | IA: Gemini | Estado: {texto_estado}"
        self.barra_estado.configure(text=texto_completo)
        self.update_idletasks()

    # Registra un mensaje en el fichero de log con marca de tiempo
    def registrar_log(self, texto):
        with open(FICHERO_LOG, 'a', encoding='utf-8') as archivo:
            marca_tiempo = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            archivo.write(f"[{marca_tiempo}] {texto}\n")

    # --- Callbacks para la comunicación entre componentes ---
    
    """
    Callback que se ejecuta cuando los prompts son modificados en la pestaña PromptsTab
    Refresca la lista de prompts en la petaña ChatTab
    """
    def _on_prompts_updated(self):
        self.chat_tab.refrescar_prompts(self.prompts_tab.prompts_predefinidos)

    """
    Callback que se ejecuta cuando se guarda una nueva configuración en ConfigTab
    Re-inicializa el cliente de Gemini y aplica los cambios visuales
    """
    def _on_config_applied(self):
        self.gemini_client.initialize()
        self.chat_tab.aplicar_colores_tema()
        self.actualizar_barra_estado()