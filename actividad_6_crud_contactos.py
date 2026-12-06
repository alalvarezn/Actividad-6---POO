import os
import tkinter as tk
from tkinter import messagebox, ttk


class Contacto:
    def __init__(self, nombre: str, numero: int):
        self.__nombre = nombre
        self.__numero = numero

    def get_nombre(self) -> str:
        return self.__nombre

    def get_numero(self) -> int:
        return self.__numero

    def set_numero(self, numero: int) -> None:
        self.__numero = numero


class AgendaContactos:
    NOMBRE_ARCHIVO = "friendsContact.txt"
    SEPARADOR = "!"

    def __init__(self, ruta: str = None):
        if ruta is None:
            carpeta = os.path.dirname(os.path.abspath(__file__))
            ruta = os.path.join(carpeta, AgendaContactos.NOMBRE_ARCHIVO)
        self.__ruta = ruta

    def get_ruta(self) -> str:
        return self.__ruta

    @staticmethod
    def validar_nombre(texto: str) -> str:
        nombre = texto.strip()
        if nombre == "":
            raise ValueError("Campo nulo: ingrese el nombre del contacto.")
        if AgendaContactos.SEPARADOR in nombre:
            raise ValueError(f"El nombre no puede contener el carácter «{AgendaContactos.SEPARADOR}».")
        return nombre

    @staticmethod
    def validar_numero(texto: str) -> int:
        numero = texto.strip()
        if numero == "":
            raise ValueError("Campo nulo: ingrese el número del contacto.")
        if not numero.isdigit():
            raise ValueError("Error en formato de número: use solo dígitos.")
        return int(numero)

    def __cargar(self) -> list:
        contactos = []
        if not os.path.exists(self.__ruta):
            return contactos
        with open(self.__ruta, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea = linea.strip()
                if linea == "":
                    continue
                nombre, _, numero = linea.rpartition(AgendaContactos.SEPARADOR)
                contactos.append(Contacto(nombre, int(numero)))
        return contactos

    def __guardar(self, contactos: list) -> None:
        with open(self.__ruta, "w", encoding="utf-8") as archivo:
            for contacto in contactos:
                archivo.write(f"{contacto.get_nombre()}{AgendaContactos.SEPARADOR}"
                              f"{contacto.get_numero()}\n")

    def crear(self, contacto: Contacto) -> None:
        for existente in self.__cargar():
            if existente.get_nombre().lower() == contacto.get_nombre().lower():
                raise ValueError("Ya existe un contacto con ese nombre.")
            if existente.get_numero() == contacto.get_numero():
                raise ValueError("Ya existe un contacto con ese número.")
        with open(self.__ruta, "a", encoding="utf-8") as archivo:
            archivo.write(f"{contacto.get_nombre()}{AgendaContactos.SEPARADOR}"
                          f"{contacto.get_numero()}\n")

    def leer(self) -> list:
        return self.__cargar()

    def actualizar(self, nombre: str, nuevo_numero: int) -> None:
        contactos = self.__cargar()
        encontrado = None
        for contacto in contactos:
            if contacto.get_nombre().lower() == nombre.lower():
                encontrado = contacto
            elif contacto.get_numero() == nuevo_numero:
                raise ValueError("Ya existe otro contacto con ese número.")
        if encontrado is None:
            raise ValueError("No existe un contacto con ese nombre.")
        encontrado.set_numero(nuevo_numero)
        self.__guardar(contactos)

    def eliminar(self, nombre: str) -> None:
        contactos = self.__cargar()
        restantes = [c for c in contactos if c.get_nombre().lower() != nombre.lower()]
        if len(restantes) == len(contactos):
            raise ValueError("No existe un contacto con ese nombre.")
        self.__guardar(restantes)


def aplicar_estilo(ventana: tk.Misc) -> None:
    estilo = ttk.Style(ventana)
    if estilo.theme_use() == "default":
        estilo.theme_use("clam")


class VentanaPrincipal(tk.Tk):
    def __init__(self, agenda: AgendaContactos):
        super().__init__()
        self.__agenda = agenda
        self.__campo_nombre = None
        self.__campo_numero = None
        self.__tabla = None
        self.__etiqueta_total = None
        self.__inicio()
        self.title("Agenda de contactos - CRUD")
        self.resizable(False, False)
        self.__centrar_en_pantalla()
        self.__al_leer(mostrar_mensaje=False)

    def __inicio(self) -> None:
        aplicar_estilo(self)
        contenedor = ttk.Frame(self, padding=16)
        contenedor.grid()
        ttk.Label(contenedor, text="Contactos (friendsContact.txt)",
                  font=("TkDefaultFont", 11, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        ttk.Label(contenedor, text="Nombre:").grid(row=1, column=0, sticky="w", pady=4)
        self.__campo_nombre = ttk.Entry(contenedor, width=28)
        self.__campo_nombre.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=4)
        ttk.Label(contenedor, text="Número:").grid(row=2, column=0, sticky="w", pady=4)
        self.__campo_numero = ttk.Entry(contenedor, width=28)
        self.__campo_numero.grid(row=2, column=1, sticky="w", padx=(10, 0), pady=4)
        botones = ttk.Frame(contenedor)
        botones.grid(row=3, column=0, columnspan=2, pady=(10, 10))
        ttk.Button(botones, text="Create", width=10, command=self.__al_crear).grid(
            row=0, column=0, padx=4)
        ttk.Button(botones, text="Read", width=10, command=self.__al_leer).grid(
            row=0, column=1, padx=4)
        ttk.Button(botones, text="Update", width=10, command=self.__al_actualizar).grid(
            row=0, column=2, padx=4)
        ttk.Button(botones, text="Delete", width=10, command=self.__al_eliminar).grid(
            row=0, column=3, padx=4)
        columnas = (("nombre", "NOMBRE", 200, "w"), ("numero", "NÚMERO", 130, "e"))
        self.__tabla = ttk.Treeview(contenedor, columns=[c[0] for c in columnas],
                                    show="headings", height=8, selectmode="browse")
        for clave, titulo, ancho, alineacion in columnas:
            self.__tabla.heading(clave, text=titulo)
            self.__tabla.column(clave, width=ancho, anchor=alineacion)
        self.__tabla.grid(row=4, column=0, columnspan=2, sticky="ew")
        self.__tabla.bind("<<TreeviewSelect>>", self.__al_seleccionar)
        barra = ttk.Scrollbar(contenedor, orient="vertical", command=self.__tabla.yview)
        self.__tabla.configure(yscrollcommand=barra.set)
        barra.grid(row=4, column=2, sticky="ns")
        self.__etiqueta_total = ttk.Label(contenedor)
        self.__etiqueta_total.grid(row=5, column=0, columnspan=2, sticky="w", pady=(8, 0))

    def __centrar_en_pantalla(self) -> None:
        self.update_idletasks()
        x = (self.winfo_screenwidth() - self.winfo_reqwidth()) // 2
        y = (self.winfo_screenheight() - self.winfo_reqheight()) // 3
        self.geometry(f"+{x}+{y}")

    def __limpiar_campos(self) -> None:
        self.__campo_nombre.delete(0, tk.END)
        self.__campo_numero.delete(0, tk.END)
        self.__campo_nombre.focus_set()

    def __refrescar_tabla(self) -> int:
        for fila in self.__tabla.get_children():
            self.__tabla.delete(fila)
        contactos = self.__agenda.leer()
        for contacto in contactos:
            self.__tabla.insert("", tk.END,
                                values=(contacto.get_nombre(), contacto.get_numero()))
        self.__etiqueta_total.config(text=f"Contactos registrados: {len(contactos)}")
        return len(contactos)

    def __al_seleccionar(self, evento=None) -> None:
        seleccion = self.__tabla.selection()
        if not seleccion:
            return
        nombre, numero = self.__tabla.item(seleccion[0], "values")
        self.__campo_nombre.delete(0, tk.END)
        self.__campo_nombre.insert(0, nombre)
        self.__campo_numero.delete(0, tk.END)
        self.__campo_numero.insert(0, numero)

    def __al_crear(self) -> None:
        try:
            nombre = AgendaContactos.validar_nombre(self.__campo_nombre.get())
            numero = AgendaContactos.validar_numero(self.__campo_numero.get())
            self.__agenda.crear(Contacto(nombre, numero))
        except ValueError as error:
            messagebox.showerror("Error", str(error), parent=self)
            return
        except OSError:
            messagebox.showerror("Error", "No se pudo escribir el archivo.", parent=self)
            return
        self.__refrescar_tabla()
        messagebox.showinfo("Mensaje", "El contacto ha sido creado.", parent=self)
        self.__limpiar_campos()

    def __al_leer(self, mostrar_mensaje: bool = True) -> None:
        try:
            cantidad = self.__refrescar_tabla()
        except (OSError, ValueError):
            messagebox.showerror("Error", "No se pudo leer el archivo.", parent=self)
            return
        if mostrar_mensaje:
            messagebox.showinfo("Mensaje", f"Se leyeron {cantidad} contacto(s) del archivo.",
                                parent=self)

    def __al_actualizar(self) -> None:
        try:
            nombre = AgendaContactos.validar_nombre(self.__campo_nombre.get())
            numero = AgendaContactos.validar_numero(self.__campo_numero.get())
            self.__agenda.actualizar(nombre, numero)
        except ValueError as error:
            messagebox.showerror("Error", str(error), parent=self)
            return
        except OSError:
            messagebox.showerror("Error", "No se pudo escribir el archivo.", parent=self)
            return
        self.__refrescar_tabla()
        messagebox.showinfo("Mensaje", "El contacto ha sido actualizado.", parent=self)
        self.__limpiar_campos()

    def __al_eliminar(self) -> None:
        try:
            nombre = AgendaContactos.validar_nombre(self.__campo_nombre.get())
        except ValueError as error:
            messagebox.showerror("Error", str(error), parent=self)
            return
        if not messagebox.askyesno("Confirmar", f"¿Eliminar el contacto «{nombre}»?",
                                   parent=self):
            return
        try:
            self.__agenda.eliminar(nombre)
        except ValueError as error:
            messagebox.showerror("Error", str(error), parent=self)
            return
        except OSError:
            messagebox.showerror("Error", "No se pudo escribir el archivo.", parent=self)
            return
        self.__refrescar_tabla()
        messagebox.showinfo("Mensaje", "El contacto ha sido eliminado.", parent=self)
        self.__limpiar_campos()


class Principal:
    @staticmethod
    def main() -> None:
        agenda = AgendaContactos()
        mi_ventana_principal = VentanaPrincipal(agenda)
        mi_ventana_principal.mainloop()


if __name__ == "__main__":
    Principal.main()
