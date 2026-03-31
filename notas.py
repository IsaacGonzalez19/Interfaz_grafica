import tkinter as tk

from tkinter import filedialog, font, messagebox, simpledialog

 

class EditorNotas(tk.Tk):

    def __init__(self):

        super().__init__()

        self.title("Editor de Notas")

        self.geometry("800x500")
        self.current_file = None
        self.has_unsaved_changes = False

        # Crear área de texto

        self.main_frame = tk.Frame(self)
        self.main_frame.pack(expand=True, fill=tk.BOTH)

        self.line_numbers = tk.Text(
            self.main_frame,
            width=4,
            padx=4,
            takefocus=0,
            border=0,
            state=tk.DISABLED,
            bg="#f2f2f2",
            fg="#666666",
        )
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)

        self.text_area = tk.Text(self.main_frame, undo=True, wrap="none")
        self.text_area.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)

        self.scrollbar = tk.Scrollbar(self.main_frame, orient=tk.VERTICAL, command=self.on_scrollbar)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_area.config(yscrollcommand=self.on_textscroll)
        self.line_numbers.config(yscrollcommand=self.scrollbar.set)

        # Crear menú

        self.crear_menu()
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.text_area.bind("<<Modified>>", self.on_text_modified)
        self.text_area.bind("<KeyRelease>", lambda event: self.update_line_numbers())
        self.text_area.bind("<MouseWheel>", lambda event: self.sync_line_numbers())
        self.text_area.bind("<ButtonRelease-1>", lambda event: self.sync_line_numbers())

        self.update_title()
        self.update_line_numbers()

   

    def crear_menu(self):

        self.menubar = tk.Menu(self)

        self.filemenu = tk.Menu(self.menubar, tearoff=0)

        self.filemenu.add_command(label="Abrir", command=self.abrir_archivo)

        self.filemenu.add_command(label="Guardar", command=self.guardar_archivo)
        self.filemenu.add_command(label="Guardar como...", command=self.guardar_como)

        self.filemenu.add_separator()

        self.filemenu.add_command(label="Salir", command=self.on_close)

        self.menubar.add_cascade(label="Archivo", menu=self.filemenu)

        self.editmenu = tk.Menu(self.menubar, tearoff=0)
        self.editmenu.add_command(label="Cortar", command=lambda: self.text_area.event_generate("<<Cut>>"))
        self.editmenu.add_command(label="Copiar", command=lambda: self.text_area.event_generate("<<Copy>>"))
        self.editmenu.add_command(label="Pegar", command=lambda: self.text_area.event_generate("<<Paste>>"))
        self.editmenu.add_separator()
        self.editmenu.add_command(label="Cambiar fuente...", command=self.cambiar_fuente)
        self.menubar.add_cascade(label="Editar", menu=self.editmenu)

        self.config(menu=self.menubar)

    def on_textscroll(self, first, last):
        self.scrollbar.set(first, last)
        self.line_numbers.yview_moveto(first)

    def on_scrollbar(self, *args):
        self.text_area.yview(*args)
        self.line_numbers.yview(*args)

    def sync_line_numbers(self):
        first, _ = self.text_area.yview()
        self.line_numbers.yview_moveto(first)

    def update_line_numbers(self):
        line_count = int(self.text_area.index("end-1c").split(".")[0])
        numbers_text = "\n".join(str(i) for i in range(1, line_count + 1))
        self.line_numbers.config(state=tk.NORMAL)
        self.line_numbers.delete("1.0", tk.END)
        self.line_numbers.insert("1.0", numbers_text)
        self.line_numbers.config(state=tk.DISABLED)
        self.sync_line_numbers()

    def update_title(self):
        file_name = self.current_file if self.current_file else "Sin título"
        prefix = "* " if self.has_unsaved_changes else ""
        self.title(f"{prefix}{file_name} - Editor de Notas")

    def on_text_modified(self, event=None):
        if self.text_area.edit_modified():
            self.has_unsaved_changes = True
            self.update_title()
            self.update_line_numbers()
            self.text_area.edit_modified(False)

    def abrir_archivo(self):

        if not self.confirm_discard_changes():
            return

        filepath = filedialog.askopenfilename(

            filetypes=[("Archivos de texto","*.txt"), ("Todos los archivos","*.*")]

        )

        if not filepath:

            return

        try:

            with open(filepath, "r", encoding="utf-8") as file:

                contenido = file.read()

            self.text_area.delete(1.0, tk.END)

            self.text_area.insert(tk.END, contenido)
            self.current_file = filepath
            self.has_unsaved_changes = False
            self.text_area.edit_modified(False)
            self.update_title()
            self.update_line_numbers()

        except UnicodeDecodeError:

            messagebox.showerror(
                "Error de decodificación",
                "El archivo seleccionado no es texto UTF-8 válido."
            )

        except Exception as e:

            messagebox.showerror("Error", f"No se pudo abrir el archivo:\n{e}")

   

    def guardar_archivo(self):
        if self.current_file:
            return self._guardar_en_ruta(self.current_file)

        return self.guardar_como()

    def guardar_como(self):

        filepath = filedialog.asksaveasfilename(

            defaultextension=".txt",

            filetypes=[("Archivos de texto","*.txt"), ("Todos los archivos","*.*")]

        )

        if not filepath:

            return False

        return self._guardar_en_ruta(filepath)

    def _guardar_en_ruta(self, filepath):
        try:

            contenido = self.text_area.get(1.0, tk.END)

            with open(filepath, "w", encoding="utf-8") as file:

                file.write(contenido)
            self.current_file = filepath
            self.has_unsaved_changes = False
            self.text_area.edit_modified(False)
            self.update_title()
            return True

        except Exception as e:

            messagebox.showerror("Error", f"No se pudo guardar el archivo:\n{e}")
            return False

    def confirm_discard_changes(self):
        if not self.has_unsaved_changes:
            return True

        response = messagebox.askyesnocancel(
            "Guardar cambios",
            "Hay cambios sin guardar. ¿Desea guardarlos antes de continuar?"
        )

        if response is None:
            return False
        if response:
            return self.guardar_archivo()
        return True

    def on_close(self):
        if self.confirm_discard_changes():
            self.destroy()

    def cambiar_fuente(self):
        available_fonts = list(font.families())
        current_font = font.Font(font=self.text_area["font"])
        current_family = current_font.actual("family")
        current_size = current_font.actual("size")

        family = simpledialog.askstring(
            "Cambiar fuente",
            "Nombre de la fuente (ej: Arial, Courier, Helvetica):",
            initialvalue=current_family,
        )
        if not family:
            return

        if family not in available_fonts:
            messagebox.showerror("Fuente no disponible", "La fuente indicada no está instalada.")
            return

        size = simpledialog.askinteger(
            "Tamaño de fuente",
            "Ingrese el tamaño (8-72):",
            initialvalue=current_size,
            minvalue=8,
            maxvalue=72,
        )
        if not size:
            return

        new_font = (family, size)
        self.text_area.config(font=new_font)
        self.line_numbers.config(font=new_font)
        self.update_line_numbers()

 

if __name__ == "__main__":

    app = EditorNotas()

    app.mainloop()