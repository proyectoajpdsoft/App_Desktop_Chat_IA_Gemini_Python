import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, colorchooser
from config import MODELOS_COMUNES, GENERATION_CONFIG_DEFECTO, COLORES_POR_DEFECTO

"""
Frame que gestiona la pestaña de configuración, conteniendo un área de scroll
para las opciones y un área fija para el botón de aplicar
"""
class ConfigTab(ctk.CTkFrame):
    def __init__(self, master, config_manager, security_manager, config_applied_callback):
        super().__init__(master, fg_color="transparent")
        
        # El frame principal se empaqueta para llenar la pestaña
        self.pack(expand=True, fill="both")

        # Se define un layout de grid para posicionar el área de scroll y el botón
        self.grid_rowconfigure(0, weight=1)    # El área de scroll se expandirá verticalmente
        self.grid_columnconfigure(0, weight=1) # El área de scroll se expandirá horizontalmente

        self.config_manager = config_manager
        self.security_manager = security_manager
        self.config_applied_callback = config_applied_callback
        self.widgets_color = {}

        # Se crea un CTkScrollableFrame dentro de la clase
        self.scrollable_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scrollable_frame.grid(row=0, column=0, sticky="nsew")
        self.scrollable_frame.grid_columnconfigure(0, weight=1)

        self._build_ui()
        self._cargar_valores_a_ui()

    # Todos los widgets de opciones se añaden al 'self.scrollable_frame'            
    def _build_ui(self):
        # Frame para API Key
        api_frame = ctk.CTkFrame(self.scrollable_frame)
        api_frame.pack(fill="x", padx=10, pady=10)
        api_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(api_frame, text="API Key de Gemini:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=10, pady=10)
        self.entrada_clave_api = ctk.CTkEntry(api_frame, placeholder_text="Introduce la clave (API Key) aquí", show="*")
        self.entrada_clave_api.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        # Frame para parámetros del modelo
        model_params_frame = ctk.CTkFrame(self.scrollable_frame)
        model_params_frame.pack(fill="x", padx=10, pady=10)
        model_params_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(model_params_frame, text="Configuración del modelo", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="w")
        
        self._crear_entrada_param(model_params_frame, 1, "Modelo a usar:", "entrada_modelo")
        self._crear_entrada_param(model_params_frame, 2, "Temperatura:", "entrada_temperatura")
        self._crear_entrada_param(model_params_frame, 3, "Top-P:", "entrada_topp")
        self._crear_entrada_param(model_params_frame, 4, "Top-K:", "entrada_topk")
        self._crear_entrada_param(model_params_frame, 5, "Max. Tokens:", "entrada_maxtokens")
        
        self.entrada_modelo.configure(values=MODELOS_COMUNES)
        ctk.CTkButton(model_params_frame, text="Restaurar parámetros de IA por defecto", command=self._restaurar_parametros_ia).grid(row=6, column=0, columnspan=2, pady=10)

        # Frame para personalización de colores
        colors_frame = ctk.CTkFrame(self.scrollable_frame)
        colors_frame.pack(fill="x", padx=10, pady=10, expand=True)
        colors_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(colors_frame, text="Personalización de colores", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=3, padx=10, pady=10, sticky="w")
        self._crear_fila_selector_color(colors_frame, 1, "Fondo del chat:", "fondo_memo")
        self._crear_fila_selector_color(colors_frame, 2, "Texto de usuario (Tú):", "texto_usuario")
        self._crear_fila_selector_color(colors_frame, 3, "Texto de la IA:", "texto_ia")
        self._crear_fila_selector_color(colors_frame, 4, "Fondo de selección:", "fondo_seleccion")
        ctk.CTkButton(colors_frame, text="Restaurar colores por defecto", command=self._restaurar_colores_defecto).grid(row=5, column=0, columnspan=2, pady=10)

        # Frame de acciones
        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        # El botón se añade a 'self' (el frame principal), en la fila 1 de la grid
        action_frame.grid(row=1, column=0, pady=(5,10), sticky="s")
        apply_button = ctk.CTkButton(action_frame, text="Guardar y aplicar configuración", command=self.aplicar_configuracion, height=40)
        apply_button.pack()

    def _crear_entrada_param(self, parent, row, label_text, widget_name):
        ctk.CTkLabel(parent, text=label_text).grid(row=row, column=0, padx=10, pady=5, sticky="w")
        if "modelo" in widget_name:
            widget = ctk.CTkComboBox(parent, values=MODELOS_COMUNES)
        else:
            widget = ctk.CTkEntry(parent)
        widget.grid(row=row, column=1, padx=10, pady=5, sticky="ew")
        setattr(self, widget_name, widget)

    def _cargar_valores_a_ui(self):
        clave_cifrada = self.config_manager.get("clave_api_cifrada", "")
        clave_descifrada = self.security_manager.descifrar_datos(clave_cifrada)
        if clave_descifrada:
            self.entrada_clave_api.insert(0, clave_descifrada)
        
        self.entrada_modelo.set(self.config_manager.get("modelo_seleccionado"))
        gen_cfg = self.config_manager.get("generation_config")
        self.entrada_temperatura.insert(0, str(gen_cfg.get("temperature")))
        self.entrada_topp.insert(0, str(gen_cfg.get("top_p")))
        self.entrada_topk.insert(0, str(gen_cfg.get("top_k")))
        self.entrada_maxtokens.insert(0, str(gen_cfg.get("max_output_tokens")))

    def aplicar_configuracion(self):
        try:
            clave_api = self.entrada_clave_api.get()
            self.config_manager.set("clave_api_cifrada", self.security_manager.cifrar_datos(clave_api))
            self.config_manager.set("modelo_seleccionado", self.entrada_modelo.get())
            gen_config = self.config_manager.get("generation_config")
            gen_config["temperature"] = float(self.entrada_temperatura.get())
            gen_config["top_p"] = float(self.entrada_topp.get())
            gen_config["top_k"] = int(self.entrada_topk.get())
            gen_config["max_output_tokens"] = int(self.entrada_maxtokens.get())

            for clave_cfg, widget in self.widgets_color.items():
                self.config_manager.get("colores")[clave_cfg] = widget.cget("fg_color")
        except ValueError as e:
            messagebox.showerror("Error de dormato...", f"Valor no válido en los parámetros de IA.\n\nDetalle: {e}")
            return
        
        self.config_manager.guardar_configuracion()
        messagebox.showinfo("Configuración guardada...", "La configuración se ha guardado correctamente. Aplicados los cambios.")
        self.config_applied_callback()

    def _restaurar_parametros_ia(self):
        self.entrada_modelo.set(MODELOS_COMUNES[0])
        def_cfg = GENERATION_CONFIG_DEFECTO
        self.entrada_temperatura.delete(0, tk.END); self.entrada_temperatura.insert(0, str(def_cfg["temperature"]))
        self.entrada_topp.delete(0, tk.END); self.entrada_topp.insert(0, str(def_cfg["top_p"]))
        self.entrada_topk.delete(0, tk.END); self.entrada_topk.insert(0, str(def_cfg["top_k"]))
        self.entrada_maxtokens.delete(0, tk.END); self.entrada_maxtokens.insert(0, str(def_cfg["max_output_tokens"]))

    def _restaurar_colores_defecto(self):
        for clave, valor in COLORES_POR_DEFECTO.items():
            self.widgets_color[clave].configure(fg_color=valor)
        messagebox.showinfo("Colores restaurados...", "Pulse en 'Guardar y aplicar' para hacer los cambios permanentes.")

    def _crear_fila_selector_color(self, padre, fila, texto_etiqueta, clave_config):
        ctk.CTkLabel(padre, text=texto_etiqueta).grid(row=fila, column=0, padx=10, pady=5, sticky="w")
        color_actual = self.config_manager.get("colores")[clave_config]
        vista_previa = ctk.CTkFrame(padre, height=20, width=50, fg_color=color_actual, border_width=1, border_color="gray50")
        vista_previa.grid(row=fila, column=1, padx=10, pady=5, sticky="w")
        ctk.CTkButton(padre, text="Elegir...", width=80, command=lambda: self._elegir_color(clave_config)).grid(row=fila, column=2, padx=10, pady=5)
        self.widgets_color[clave_config] = vista_previa

    def _elegir_color(self, clave_config):
        color_inicial = self.widgets_color[clave_config].cget("fg_color")
        color_elegido = colorchooser.askcolor(title=f"Elija un color para {clave_config}", initialcolor=color_inicial)
        if color_elegido and color_elegido[1]:
            self.widgets_color[clave_config].configure(fg_color=color_elegido[1])