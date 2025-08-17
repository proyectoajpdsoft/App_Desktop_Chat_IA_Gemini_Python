import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import json
import os
from config import FICHERO_PROMPTS

# Frame que contiene todos los widgets y la lógica para gestionar los prompts
class PromptsTab(ctk.CTkFrame):
    def __init__(self, master, prompts_updated_callback):
        super().__init__(master, fg_color="transparent")
        self.prompts_updated_callback = prompts_updated_callback
        
        # Indicamos al frame que se dibuje y ocupe todo el espacio disponible dentro de la pestaña que lo contiene
        self.pack(expand=True, fill="both")

        self.prompts_predefinidos = self._cargar_prompts()
        self._build_ui()
        self._actualizar_estado_widgets('inicio')
        self.refrescar_desplegables()

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(5, weight=1)

        ctk.CTkLabel(self, text="Selecciona un prompt para editarlo o eliminarlo:").grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="w")
        self.desplegable_gestion = ctk.CTkComboBox(self, values=[], command=self._on_prompt_select, state="readonly")
        self.desplegable_gestion.grid(row=1, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        
        ctk.CTkLabel(self, text="Título del prompt:").grid(row=2, column=0, padx=10, pady=(10,0), sticky="w")
        self.entrada_titulo_prompt = ctk.CTkEntry(self, state="disabled")
        self.entrada_titulo_prompt.grid(row=3, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        
        ctk.CTkLabel(self, text="Contenido del prompt:").grid(row=4, column=0, padx=10, pady=(10,0), sticky="w")
        self.texto_cuerpo_prompt = ctk.CTkTextbox(self, wrap=tk.WORD, height=200, state="disabled")
        self.texto_cuerpo_prompt.grid(row=5, column=0, columnspan=2, padx=10, pady=5, sticky="nsew")

        # --- Botones de Acción ---
        marco_botones = ctk.CTkFrame(self)
        marco_botones.grid(row=6, column=0, columnspan=2, pady=10)
        
        self.boton_guardar = ctk.CTkButton(marco_botones, text="Guardar cambios", command=self.guardar_cambios_prompt)
        self.boton_guardar.pack(side="left", padx=5)
        self.boton_nuevo = ctk.CTkButton(marco_botones, text="Añadir nuevo", command=self._preparar_nuevo_prompt)
        self.boton_nuevo.pack(side="left", padx=5)
        self.boton_eliminar = ctk.CTkButton(marco_botones, text="Eliminar", command=self.eliminar_prompt, fg_color="#D32F2F", hover_color="#B71C1C")
        self.boton_eliminar.pack(side="left", padx=5)
        # El botón cancelar se mostrará/ocultará dinámicamente
        self.boton_cancelar = ctk.CTkButton(marco_botones, text="Cancelar", command=self._cancelar_edicion, fg_color="gray40", hover_color="gray25")        

    def _cargar_prompts(self):
        if not os.path.exists(FICHERO_PROMPTS):
            return {"Ejemplo": "Este es un prompt de ejemplo que puedes editar o eliminar."}
        try:
            with open(FICHERO_PROMPTS, 'r', encoding='utf-8') as archivo:
                return json.load(archivo)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    def _guardar_prompts(self):
        with open(FICHERO_PROMPTS, 'w', encoding='utf-8') as archivo:
            json.dump(self.prompts_predefinidos, archivo, indent=2, ensure_ascii=False)
        self.refrescar_desplegables()
        self.prompts_updated_callback()

    def _on_prompt_select(self, opcion_elegida):
        self._actualizar_estado_widgets('seleccionado')
        titulo = opcion_elegida
        cuerpo = self.prompts_predefinidos.get(titulo, "")
        
        self.entrada_titulo_prompt.delete(0, tk.END)
        self.entrada_titulo_prompt.insert(0, titulo)
        self.texto_cuerpo_prompt.delete("1.0", tk.END)
        self.texto_cuerpo_prompt.insert("1.0", cuerpo)

    def guardar_cambios_prompt(self):
        nuevo_titulo = self.entrada_titulo_prompt.get().strip()
        cuerpo = self.texto_cuerpo_prompt.get("1.0", tk.END).strip()
        titulo_original = self.desplegable_gestion.get()

        if not nuevo_titulo or not cuerpo:
            messagebox.showwarning("Campos vacíos", "El título y el contenido del prompt no pueden estar vacíos.")
            return

        if titulo_original and titulo_original != nuevo_titulo and titulo_original in self.prompts_predefinidos:
            del self.prompts_predefinidos[titulo_original]
            
        self.prompts_predefinidos[nuevo_titulo] = cuerpo
        self._guardar_prompts()
        messagebox.showinfo("Prompt guardado...", f"Prompt '{nuevo_titulo}' guardado correctamente.")

    def eliminar_prompt(self):
        titulo_a_eliminar = self.desplegable_gestion.get()
        if not titulo_a_eliminar or titulo_a_eliminar not in self.prompts_predefinidos:
            messagebox.showwarning("Sin selección...", "Seleccione un prompt para eliminar.")
            return
        
        if messagebox.askyesno("Confirmar...", f"¿Desea eliminar el prompt '{titulo_a_eliminar}'?"):
            del self.prompts_predefinidos[titulo_a_eliminar]
            self._guardar_prompts()
            messagebox.showinfo("Prompt eliminado...", "Prompt eliminado correctamente.")
    
    def refrescar_desplegables(self):
        titulos = sorted(list(self.prompts_predefinidos.keys()))
        self.desplegable_gestion.configure(values=titulos)
        self._limpiar_campos_edicion()
        self._actualizar_estado_widgets('inicio')

    def _limpiar_campos_edicion(self):
        self.desplegable_gestion.set("")
        self.entrada_titulo_prompt.delete(0, tk.END)
        self.texto_cuerpo_prompt.delete("1.0", tk.END)
        
    def _preparar_nuevo_prompt(self):
        self._limpiar_campos_edicion()
        self.entrada_titulo_prompt.focus()
        self._actualizar_estado_widgets('nuevo')

    def _cancelar_edicion(self):
        self._limpiar_campos_edicion()
        self._actualizar_estado_widgets('inicio')

    def _actualizar_estado_widgets(self, estado):
        if estado == 'inicio':
            self.desplegable_gestion.configure(state="readonly")
            self.entrada_titulo_prompt.configure(state="disabled")
            self.texto_cuerpo_prompt.configure(state="disabled")
            self.boton_guardar.configure(state="disabled")
            self.boton_nuevo.configure(state="normal")
            self.boton_eliminar.configure(state="disabled")
            self.boton_cancelar.pack_forget()
        elif estado == 'seleccionado':
            self.entrada_titulo_prompt.configure(state="normal")
            self.texto_cuerpo_prompt.configure(state="normal")
            self.boton_guardar.configure(state="normal")
            self.boton_nuevo.configure(state="normal")
            self.boton_eliminar.configure(state="normal")
            self.boton_cancelar.pack_forget()
        elif estado == 'nuevo':
            self.desplegable_gestion.configure(state="disabled")
            self.entrada_titulo_prompt.configure(state="normal")
            self.texto_cuerpo_prompt.configure(state="normal")
            self.boton_guardar.configure(state="normal")
            self.boton_nuevo.configure(state="disabled")
            self.boton_eliminar.configure(state="disabled")
            self.boton_cancelar.pack(side="left", padx=5)