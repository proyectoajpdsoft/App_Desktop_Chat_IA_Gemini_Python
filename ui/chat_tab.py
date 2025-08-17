import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox

"""
Frame que encapsula todos los widgets y la lógica de negocio para la pestaña de Chat

Este componente:
- Muestra la conversación entre el usuario y la IA.
- Provee un campo de entrada para las preguntas del usuario.
- Envia las preguntas al GeminiClient y muestra las respuestas.
- Gestiona el inicio de nuevas conversaciones.
- Ofrece un menú contextual para copiar, seleccionar, etc.
- Aplica los temas de color definidos en la configuración.
"""
class ChatTab(ctk.CTkFrame):
    """
    Inicializa la pestaña de Chat.
    Argumentos:
        master: el widget padre (la pestaña creada por CTkTabview).
        gemini_client: una instancia del cliente de Gemini para la comunicación con la API.
        config_manager: una instancia del gestor de configuración para acceder a los ajustes.
        status_update_callback: una función para llamar cuando se necesita actualizar la barra de estado.
        pregunta_inicial (str, optional): texto para precargar en la caja de preguntas.
    """    
    def __init__(self, master, gemini_client, config_manager, status_update_callback, pregunta_inicial=None):
        super().__init__(master, fg_color="transparent")        
        self.gemini_client = gemini_client
        self.config_manager = config_manager
        self.status_update_callback = status_update_callback
        # Se accede a la instancia principal de AppGemini para usar su método de logging
        self.parent_app = master.master.master 
        self.prompts = {} # Se llenará con el callback desde la pestaña de prompts
        
        self._build_ui()
        
        if pregunta_inicial:
            self.memo_pregunta.insert("1.0", pregunta_inicial)

    # Construye la interfaz de usuario de la pestaña, creando y posicionando los widgets
    def _build_ui(self):
        self.pack(expand=True, fill="both") # El frame ocupa todo el espacio de la pestaña
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Área de conversación
        self.memo_conversacion = ctk.CTkTextbox(self, state='disabled', wrap=tk.WORD)
        self.memo_conversacion.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        self.memo_conversacion.bind("<Button-3>", self._mostrar_menu_contextual)
        
        # Marco inferior (agrupa prompts y entrada de texto)
        marco_inferior = ctk.CTkFrame(self, fg_color="transparent")
        marco_inferior.grid(row=1, column=0, sticky="ew", padx=5, pady=(0, 5))
        marco_inferior.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(marco_inferior, text="Prompts rápidos", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", padx=10, pady=(5,0))
        self.desplegable_prompts_rapidos = ctk.CTkComboBox(marco_inferior, values=[], command=self._al_seleccionar_prompt, state="readonly")
        self.desplegable_prompts_rapidos.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.desplegable_prompts_rapidos.set("Gestiona los prompts en su pestaña")
        
        # Marco de entrada de texto y botones
        marco_entrada = ctk.CTkFrame(marco_inferior)
        marco_entrada.grid(row=2, column=0, sticky="ew")
        marco_entrada.grid_columnconfigure(0, weight=1)
        
        self.memo_pregunta = ctk.CTkTextbox(marco_entrada, height=120, wrap=tk.WORD)
        self.memo_pregunta.grid(row=0, column=0, rowspan=2, padx=10, pady=10, sticky="nsew")
        self.memo_pregunta.bind("<Control-Return>", self.enviar_pregunta)
        
        self.boton_nuevo_chat = ctk.CTkButton(marco_entrada, text="Nuevo Chat", command=self.iniciar_nuevo_chat, width=100, fg_color="gray40", hover_color="gray25")
        self.boton_nuevo_chat.grid(row=0, column=1, padx=(0,10), pady=(10,5), sticky="n")
        
        self.boton_enviar = ctk.CTkButton(marco_entrada, text="Enviar\n(Ctrl+Intro)", command=self.enviar_pregunta, width=100, height=50)
        self.boton_enviar.grid(row=1, column=1, padx=(0,10), pady=(5,10), sticky="s")

    # Recoge el texto del usuario, lo envía a la API y muestra la respuesta
    def enviar_pregunta(self, evento=None):
        if not self.gemini_client.is_initialized:
            self.mostrar_error("La API de Gemini no está configurada. Acceda a la pestaña 'Configuración'.")
            return
        
        pregunta = self.memo_pregunta.get("1.0", tk.END).strip()
        if not pregunta:
            return
            
        self.memo_pregunta.delete("1.0", tk.END)
        texto_a_mostrar = f"Tú: {pregunta}"
        self.mostrar_mensaje(f"{texto_a_mostrar}\n\n", "pregunta")
        self.parent_app.registrar_log(texto_a_mostrar)
        
        try:
            self.boton_enviar.configure(state="disabled")
            self.boton_nuevo_chat.configure(state="disabled")
            self.status_update_callback("Esperando respuesta de la IA...")
            
            respuesta = self.gemini_client.send_message(pregunta)
            
            texto_respuesta = f"IA: {respuesta.text}"
            self.mostrar_mensaje(f"{texto_respuesta}\n\n", "respuesta")
            self.parent_app.registrar_log(texto_respuesta)
            
        except Exception as e:
            mensaje_error = f"Error al contactar con la API de Gemini: {e}"
            self.mostrar_error(mensaje_error)
            self.parent_app.registrar_log(mensaje_error)
            self.status_update_callback("Error")
        finally:
            # Re-habilita los botones y actualiza el estado si no hubo un error persistente
            self.boton_enviar.configure(state="normal")
            self.boton_nuevo_chat.configure(state="normal")
            if "Error" not in self.parent_app.barra_estado.cget("text"):
                self.status_update_callback("Listo")

    # Limpia la conversación y reinicia el historial en el cliente de Gemini
    def iniciar_nuevo_chat(self):
        if not self.gemini_client.is_initialized:
            self.mostrar_error("La API de Gemini no está configurada.")
            return
        
        if not messagebox.askyesno("Iniciar un nuevo chat...", "¿Desea iniciar un nuevo chat? La conversación actual se borrará de la pantalla."):
            return
            
        self._limpiar_memo_conversacion()
        self.gemini_client.start_new_chat()
        mensaje = "Nuevo chat iniciado."
        self.status_update_callback(mensaje)
        self.parent_app.registrar_log(f"--- {mensaje.upper()} ---")

    # Aplica los colores de la configuración a los widgets del chat
    def aplicar_colores_tema(self):
        colores = self.config_manager.get('colores', {})
        self.memo_conversacion.configure(fg_color=colores.get('fondo_memo', '#2B2B2B'))
        self.memo_conversacion.tag_config("pregunta", foreground=colores.get('texto_usuario', '#33AFFF'))
        self.memo_conversacion.tag_config("respuesta", foreground=colores.get('texto_ia', '#40E0D0'))
        # Nos aseguramos de que el color de selección también se aplique
        try:
            self.memo_conversacion._textbox.tag_config("sel", background=colores.get('fondo_seleccion', '#005A9E'))
        except Exception as e:
            print(f"No se pudo aplicar el color de selección: {e}")


    """
    Callback para actualizar la lista de prompts rápidos en el ComboBox
    Es llamado desde la ventana principal cuando los prompts cambian
    """
    def refrescar_prompts(self, prompts_dict):
        self.prompts = prompts_dict
        titulos_prompts = sorted(list(self.prompts.keys()))
        self.desplegable_prompts_rapidos.configure(values=titulos_prompts)
        if titulos_prompts:
            self.desplegable_prompts_rapidos.set("Elija un prompt...")
        else:
            self.desplegable_prompts_rapidos.set("No hay prompts disponibles")
    
    # Helper para añadir texto a la caja de conversación de forma segura
    def mostrar_mensaje(self, mensaje, etiqueta):
        self.memo_conversacion.configure(state='normal')
        self.memo_conversacion.insert(tk.END, mensaje, etiqueta)
        self.memo_conversacion.configure(state='disabled')
        self.memo_conversacion.see(tk.END) # Auto-scroll al final

    # Helper para mostrar un mensaje de error con formato especial
    def mostrar_error(self, mensaje):
        self.memo_conversacion.configure(state='normal')
        self.memo_conversacion.insert(tk.END, f"Error: {mensaje}\n\n", ("error",))
        self.memo_conversacion.tag_config("error", foreground="red")
        self.memo_conversacion.configure(state='disabled')
        self.memo_conversacion.see(tk.END)

    # Maneja la selección de un prompt del ComboBox
    def _al_seleccionar_prompt(self, opcion_elegida):
        cuerpo_prompt = self.prompts.get(opcion_elegida, "")
        self.memo_pregunta.delete("1.0", tk.END)
        self.memo_pregunta.insert("1.0", cuerpo_prompt)

    # Crea y muestra el menú contextual en la posición del cursor
    def _mostrar_menu_contextual(self, evento):
        menu = tk.Menu(self.memo_conversacion, tearoff=0, bg="#2B2B2B", fg="white", activebackground="#005A9E")
        menu.add_command(label="Copiar", command=self._copiar_texto)
        menu.add_command(label="Seleccionar todo", command=self._seleccionar_todo)
        menu.add_separator()
        menu.add_command(label="Limpiar pantalla", command=self._limpiar_memo_conversacion)
        try:
            menu.tk_popup(evento.x_root, evento.y_root)
        finally:
            menu.grab_release()

    # Copia el texto seleccionado al portapapeles
    def _copiar_texto(self):
        try:
            texto_seleccionado = self.memo_conversacion.get(tk.SEL_FIRST, tk.SEL_LAST)
            self.clipboard_clear()
            self.clipboard_append(texto_seleccionado)
        except tk.TclError:
            pass  # Si no hay nada seleccionado, se ignora

    # Selecciona todo el texto en la caja de conversación
    def _seleccionar_todo(self):
        self.memo_conversacion.tag_add(tk.SEL, "1.0", tk.END)
        return "break" # Evita que otros bindings se activen
        
    # Borra todo el contenido de la caja de conversación
    def _limpiar_memo_conversacion(self):
        self.memo_conversacion.configure(state='normal')
        self.memo_conversacion.delete("1.0", tk.END)
        self.memo_conversacion.configure(state='disabled')