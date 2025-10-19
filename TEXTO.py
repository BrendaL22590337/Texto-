#!/usr/bin/env python3
"""
Editor de texto simple con funcionalidad de deshacer/rehacer (undo/redo).
Requisitos: Python 3 (Tkinter incluido en la mayoría de instalaciones).
Guardar como: editor_texto_con_deshacer.py
Ejecutar: python editor_texto_con_deshacer.py
"""
import tkinter as tk
from tkinter import filedialog, messagebox
import os

class TextEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Editor de texto — sin nombre")
        self.root.geometry("800x600")

        # Ruta del archivo actual
        self.filepath = None

        # Crear widget Text con soporte de undo
        self.text = tk.Text(root, wrap='word', undo=True, autoseparators=True, maxundo=-1)
        self.text.pack(fill='both', expand=True)

        # Barra de menú
        self._create_menu()

        # Barra de estado
        self.status = tk.StringVar()
        self.status.set("Listo")
        status_bar = tk.Label(root, textvariable=self.status, anchor='w')
        status_bar.pack(fill='x', side='bottom')

        # Atajos de teclado
        self._bind_shortcuts()

        # Detectar cambios para actualizar título
        self.text.edit_modified(False)
        self.text.bind('<<Modified>>', self._on_modified)

    def _create_menu(self):
        menubar = tk.Menu(self.root)

        # --- Archivo ---
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label='Nuevo', accelerator='Ctrl+N', command=self.new_file)
        file_menu.add_command(label='Abrir...', accelerator='Ctrl+O', command=self.open_file)
        file_menu.add_command(label='Guardar', accelerator='Ctrl+S', command=self.save_file)
        file_menu.add_command(label='Guardar como...', accelerator='Ctrl+Shift+S', command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label='Salir', command=self.exit_editor)
        menubar.add_cascade(label='Archivo', menu=file_menu)

        # --- Editar ---
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label='Deshacer', accelerator='Ctrl+Z', command=self.undo)
        edit_menu.add_command(label='Rehacer', accelerator='Ctrl+Y', command=self.redo)
        edit_menu.add_separator()
        edit_menu.add_command(label='Cortar', accelerator='Ctrl+X', command=lambda: self.text.event_generate('<<Cut>>'))
        edit_menu.add_command(label='Copiar', accelerator='Ctrl+C', command=lambda: self.text.event_generate('<<Copy>>'))
        edit_menu.add_command(label='Pegar', accelerator='Ctrl+V', command=lambda: self.text.event_generate('<<Paste>>'))
        edit_menu.add_separator()
        edit_menu.add_command(label='Seleccionar todo', accelerator='Ctrl+A', command=lambda: self.text.event_generate('<<SelectAll>>'))
        menubar.add_cascade(label='Editar', menu=edit_menu)

        # --- Ayuda ---
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label='Acerca de', command=self._about)
        menubar.add_cascade(label='Ayuda', menu=help_menu)

        self.root.config(menu=menubar)

    def _bind_shortcuts(self):
        self.text.bind('<Control-n>', lambda e: self.new_file())
        self.text.bind('<Control-o>', lambda e: self.open_file())
        self.text.bind('<Control-s>', lambda e: self.save_file())
        self.text.bind('<Control-S>', lambda e: self.save_as())  # Ctrl+Shift+S

        # Undo/Redo
        self.text.bind('<Control-z>', lambda e: self.undo())
        self.text.bind('<Control-y>', lambda e: self.redo())

        # Select all
        self.text.bind('<Control-a>', lambda e: self.select_all())

    def _on_modified(self, event=None):
        # Actualizar indicador de modificación y título
        if self.text.edit_modified():
            self._set_title(unsaved=True)
            self.status.set('Modificado')
        else:
            self.status.set('Listo')
        # Reset modified flag
        self.text.edit_modified(False)

    def _set_title(self, unsaved=False):
        name = self.filepath if self.filepath else 'sin nombre'
        base = os.path.basename(name)
        if unsaved:
            self.root.title(f"Editor de texto — {base} *")
        else:
            self.root.title(f"Editor de texto — {base}")

    # --- Operaciones de archivo ---
    def new_file(self):
        if self._prompt_save_if_needed():
            self.text.delete('1.0', tk.END)
            self.filepath = None
            self._set_title(False)
            self.status.set('Nuevo archivo')

    def open_file(self):
        if not self._prompt_save_if_needed():
            return
        path = filedialog.askopenfilename(filetypes=[('Texto', '*.txt'), ('Todos', '*.*')])
        if path:
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.text.delete('1.0', tk.END)
                self.text.insert(tk.END, content)
                self.filepath = path
                self._set_title(False)
                self.status.set(f'Abierto: {os.path.basename(path)}')
                # Reset undo stack
                self.text.edit_reset()
            except Exception as e:
                messagebox.showerror('Error', f'No se pudo abrir el archivo:\n{e}')

    def save_file(self):
        if self.filepath:
            try:
                with open(self.filepath, 'w', encoding='utf-8') as f:
                    f.write(self.text.get('1.0', tk.END))
                self._set_title(False)
                self.status.set(f'Guardado: {os.path.basename(self.filepath)}')
            except Exception as e:
                messagebox.showerror('Error', f'No se pudo guardar el archivo:\n{e}')
        else:
            self.save_as()

    def save_as(self):
        path = filedialog.asksaveasfilename(defaultextension='.txt', filetypes=[('Texto', '*.txt'), ('Todos', '*.*')])
        if path:
            try:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(self.text.get('1.0', tk.END))
                self.filepath = path
                self._set_title(False)
                self.status.set(f'Guardado: {os.path.basename(path)}')
            except Exception as e:
                messagebox.showerror('Error', f'No se pudo guardar el archivo:\n{e}')

    def exit_editor(self):
        if self._prompt_save_if_needed():
            self.root.quit()

    def _prompt_save_if_needed(self):
        # Si hay cambios, preguntar si desea guardar
        # Aquí usamos una heurística simple: comprobamos si el texto fue modificado
        # También podríamos comparar el contenido con el archivo en disco.
        # Para no perder la pista del estado, pedimos confirmación si el contenido no está vacío y no fue guardado recientemente.
        content = self.text.get('1.0', tk.END)
        if content.strip():
            # Si no hay filepath o el contenido parece modificado (título con *), preguntar
            title = self.root.title()
            if '*' in title or not self.filepath:
                resp = messagebox.askyesnocancel('Guardar cambios', '¿Deseas guardar los cambios antes de continuar?')
                if resp is None:  # Cancel
                    return False
                if resp:  # Yes
                    self.save_file()
        return True

    # --- Edit operations ---
    def undo(self):
        try:
            self.text.edit_undo()
            self.status.set('Deshacer')
        except tk.TclError:
            # Nada que deshacer
            self.status.set('Nada que deshacer')

    def redo(self):
        try:
            self.text.edit_redo()
            self.status.set('Rehacer')
        except tk.TclError:
            self.status.set('Nada que rehacer')

    def select_all(self):
        self.text.tag_add('sel', '1.0', 'end')
        return 'break'

    def _about(self):
        messagebox.showinfo('Acerca de', 'Editor de texto simple\nFuncionalidad: deshacer/rehacer, abrir/guardar, atajos de teclado')


if __name__ == '__main__':
    root = tk.Tk()
    app = TextEditor(root)
    root.mainloop()
