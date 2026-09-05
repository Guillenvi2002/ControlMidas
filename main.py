import sqlite3
from datetime import datetime
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta

# Configuración visual de la interfaz
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class AppVencimientoComida(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("ControlMidas - Gestión de Inventario")
        """ 
        width = self.winfo_screenwidth()
        height = self.winfo_screenheight()
        geometry = str(width) + "x" + str(height)
        self.geometry(geometry) 
        """
        self.geometry("1920x1080")
        self.minsize(900,650)
        self.after(10, lambda: self.state("zoomed"))
        ctk.set_default_color_theme("green")  # Themes: "blue" (standard), "green", "dark-blue"

        # Configuración del icono (Opción .ico en Windows)
        try:
            self.iconbitmap('Imagenes\icons\ControlMidas_Icono.ico') # type: ignore
        except Exception:
            pass  # Evita que la app falle si aún no se ha colocado el archivo de icono

        # Variable para controlar si se está editando un registro existente
        self.id_edicion = None

        # Conectar a la base de datos
        self.conectar_db()

        # Capturar el evento de cierre para cerrar la BD de forma segura
        self.protocol("WM_DELETE_WINDOW", self.al_cerrar)

        # Configuración del grid principal
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # --- CONTENEDOR DE PESTAÑAS ---
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        self.tab_form = self.tabview.add("➕ Registrar / Editar")
        self.tab_lista = self.tabview.add("📋 Inventario de Alimentos")

        # Construir cada pantalla
        self.crear_pestana_formulario()
        self.crear_pestana_lista()

        # Cargar datos iniciales
        self.actualizar_lista_pantalla()

    # --- BASE DE DATOS ---

    def conectar_db(self):
        """Crea la conexión y la tabla con formato de fecha ISO si no existe."""
        self.conn = sqlite3.connect("inventario.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS alimentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                categoria TEXT,
                ubicacion TEXT,
                cantidad TEXT,
                fecha_vencimiento TEXT NOT NULL, -- Guardado como YYYY-MM-DD
                notas TEXT
            )
        """)
        self.conn.commit()

    def obtener_conteo_urgentes(self):
        """Devuelve la cantidad de alimentos que vencen en los próximos 3 días (rango naranja)."""
        hoy = datetime.now().date()
        fecha_limite = hoy + timedelta(days=3)

        hoy_str = hoy.strftime("%Y-%m-%d")
        limite_str = fecha_limite.strftime("%Y-%m-%d")

        # Selecciona alimentos cuya fecha esté entre hoy y dentro de 3 días
        self.cursor.execute("""
            SELECT COUNT(*) FROM alimentos 
            WHERE fecha_vencimiento >= ? AND fecha_vencimiento <= ?
        """, (hoy_str, limite_str))
        
        total_urgentes = self.cursor.fetchone()[0]
        return total_urgentes

    def al_cerrar(self):
        """Cierra la conexión a la BD adecuadamente al salir de la app."""
        self.conn.close()
        self.destroy()

    # --- DISEÑO: PESTAÑA FORMULARIO ---
    

    def crear_pestana_formulario(self):

        # Permitir que ambas columnas crezcan de forma equilibrada
        self.tab_form.grid_columnconfigure(0, weight=1)
        self.tab_form.grid_columnconfigure(1, weight=1)
        self.tab_form.grid_rowconfigure(0, weight=1)

        # --- COLUMNA IZQUIERDA: FORMULARIO ---
        frame_form = ctk.CTkFrame(self.tab_form)
        frame_form.grid(row=0, column=0, pady=20, padx=20, sticky="nsew")

      

        # --- COLUMNA DERECHA: DASHBOARD & WIDGETS ---
        frame_dashboard = ctk.CTkFrame(self.tab_form)
        frame_dashboard.grid(row=0, column=1, pady=20, padx=20, sticky="nsew")
        frame_dashboard.grid_columnconfigure(0, weight=1)

        # Título del panel secundario
        lbl_dash_title = ctk.CTkLabel(
            frame_dashboard, 
            text="Resumen de tu Despensa", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        lbl_dash_title.pack(pady=15, padx=10)

        # Widget 1: Alertas críticas
        self.card_alertas = ctk.CTkFrame(frame_dashboard, fg_color="#2B2B2B")
        self.card_alertas.pack(fill="x", padx=15, pady=10)
        
        self.lbl_urgentes = ctk.CTkLabel(
            self.card_alertas, 
            text="⚠️ Alimentos por vencer pronto: " + str(self.obtener_conteo_urgentes()), 
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#FFA500"
        )
        self.lbl_urgentes.pack(pady=10)

        # Widget 2: Consejo de Conservación
        card_tips = ctk.CTkFrame(frame_dashboard)
        card_tips.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(
            card_tips, 
            text="Consejo ControlMidas", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="center", padx=10, pady=(10, 2))

        ctk.CTkLabel(
            card_tips, 
            text="Agrupa los productos lácteos en los estantes centrales de la nevera donde la temperatura es más estable.",
            wraplength=300, 
            justify="left",
            text_color="gray"
        ).pack(anchor="w", padx=10, pady=(0, 10))

        frame_form = ctk.CTkFrame(self.tab_form, width=520)
        frame_form.grid(row=0, column=0, pady=20, padx=20)

        self.lbl_titulo_form = ctk.CTkLabel(
            frame_form, 
            text="Registrar Nuevo Alimento", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.lbl_titulo_form.grid(row=0, column=0, columnspan=2, pady=10)

        # Nombre
        ctk.CTkLabel(frame_form, text="Nombre del Alimento:").grid(row=1, column=0, padx=20, pady=8, sticky="e")
        self.txt_nombre = ctk.CTkEntry(frame_form, placeholder_text="Ej. Leche, Pechuga de pollo...", width=240)
        self.txt_nombre.grid(row=1, column=1, padx=20, pady=8, sticky="w")

        # Categoría
        ctk.CTkLabel(frame_form, text="Categoría:").grid(row=2, column=0, padx=20, pady=8, sticky="e")
        self.cbo_categoria = ctk.CTkComboBox(
            frame_form, 
            values=["General", "Lácteos / Huevos", "Carnes / Pescados", "Frutas / Verduras", "Congelados", "Despensa / Bebidas"],
            width=240
        )
        self.cbo_categoria.grid(row=2, column=1, padx=20, pady=8, sticky="w")

        # Ubicación
        ctk.CTkLabel(frame_form, text="Ubicación:").grid(row=3, column=0, padx=20, pady=8, sticky="e")
        self.cbo_ubicacion = ctk.CTkComboBox(
            frame_form, 
            values=["Nevera", "Congelador", "Despensa"],
            width=240
        )
        self.cbo_ubicacion.grid(row=3, column=1, padx=20, pady=8, sticky="w")

        # Cantidad
        ctk.CTkLabel(frame_form, text="Cantidad / Unidades:").grid(row=4, column=0, padx=20, pady=8, sticky="e")
        self.txt_cantidad = ctk.CTkEntry(frame_form, placeholder_text="Ej. 2 bricks, 500g...", width=240)
        self.txt_cantidad.grid(row=4, column=1, padx=20, pady=8, sticky="w")

        # Fecha Vencimiento
        ctk.CTkLabel(frame_form, text="Fecha Vencimiento (DD-MM-YYYY):").grid(row=5, column=0, padx=20, pady=8, sticky="e")
        self.txt_fecha = ctk.CTkEntry(frame_form, placeholder_text="DD-MM-YYYY", width=240)
        self.txt_fecha.grid(row=5, column=1, padx=20, pady=8, sticky="w")

        # Notas
        ctk.CTkLabel(frame_form, text="Notas (Opcional):").grid(row=6, column=0, padx=20, pady=8, sticky="e")
        self.txt_notas = ctk.CTkEntry(frame_form, placeholder_text="Ej. Abierto el lunes...", width=240)
        self.txt_notas.grid(row=6, column=1, padx=20, pady=8, sticky="w")

        # Botones Acción
        frame_botones = ctk.CTkFrame(frame_form, fg_color="transparent")
        frame_botones.grid(row=7, column=0, columnspan=2, pady=20)

        self.btn_guardar = ctk.CTkButton(
            frame_botones, 
            text="Guardar Alimento", 
            font=ctk.CTkFont(weight="bold"),
            command=self.guardar_alimento
        )
        self.btn_guardar.pack(side="left", padx=5)

        self.btn_cancelar = ctk.CTkButton(
            frame_botones, 
            text="Cancelar Edición", 
            fg_color="gray", 
            hover_color="#555555",
            command=self.limpiar_formulario
        )

    # --- DISEÑO: PESTAÑA LISTA ---

    def crear_pestana_lista(self):
        self.tab_lista.grid_rowconfigure(1, weight=1)
        self.tab_lista.grid_columnconfigure(0, weight=1)

        # Panel de Búsqueda y Filtros
        frame_filtros = ctk.CTkFrame(self.tab_lista)
        frame_filtros.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")

        # Búsqueda por texto
        self.txt_buscar = ctk.CTkEntry(frame_filtros, placeholder_text="🔍 Buscar por nombre...", width=200)
        self.txt_buscar.pack(side="left", padx=10, pady=10)
        self.txt_buscar.bind("<KeyRelease>", lambda e: self.actualizar_lista_pantalla())

        # Filtro por Categoría
        self.cbo_filtro_cat = ctk.CTkComboBox(
            frame_filtros, 
            values=["Todas las Categorías", "General", "Lácteos / Huevos", "Carnes / Pescados", "Frutas / Verduras", "Congelados", "Despensa / Bebidas"],
            command=lambda e: self.actualizar_lista_pantalla(),
            width=170
        )
        self.cbo_filtro_cat.pack(side="left", padx=5, pady=10)

        # Filtro por Ubicación
        self.cbo_filtro_ubic = ctk.CTkComboBox(
            frame_filtros, 
            values=["Todas las Ubicaciones", "Nevera", "Congelador", "Despensa"],
            command=lambda e: self.actualizar_lista_pantalla(),
            width=160
        )
        self.cbo_filtro_ubic.pack(side="left", padx=5, pady=10)

        # Scrollable Frame para la lista
        self.frame_lista = ctk.CTkScrollableFrame(self.tab_lista)
        self.frame_lista.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

    # --- LÓGICA DE APLICACIÓN ---

    def guardar_alimento(self):
        nombre = self.txt_nombre.get().strip()
        categoria = self.cbo_categoria.get()
        ubicacion = self.cbo_ubicacion.get()
        cantidad = self.txt_cantidad.get().strip() or "1 unidad"
        fecha_str = self.txt_fecha.get().strip()
        notas = self.txt_notas.get().strip()

        if not nombre or not fecha_str:
            messagebox.showwarning("Campos vacíos", "Por favor, rellena al menos el Nombre y la Fecha.")
            return

        # Validar y convertir DD-MM-YYYY a ISO YYYY-MM-DD para SQLite
        try:
            fecha_dt = datetime.strptime(fecha_str, "%d-%m-%Y")
            fecha_iso = fecha_dt.strftime("%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Fecha Incorrecta", "Usa el formato DD-MM-YYYY (Ej: 15-08-2026).")
            return

        if self.id_edicion is None:
            # Insertar nuevo alimento
            self.cursor.execute("""
                INSERT INTO alimentos (nombre, categoria, ubicacion, cantidad, fecha_vencimiento, notas) 
                VALUES (?, ?, ?, ?, ?, ?)
            """, (nombre, categoria, ubicacion, cantidad, fecha_iso, notas))
            msg = f"'{nombre}' añadido al inventario."
        else:
            # Actualizar alimento existente
            self.cursor.execute("""
                UPDATE alimentos 
                SET nombre=?, categoria=?, ubicacion=?, cantidad=?, fecha_vencimiento=?, notas=?
                WHERE id=?
            """, (nombre, categoria, ubicacion, cantidad, fecha_iso, notas, self.id_edicion))
            msg = f"'{nombre}' actualizado correctamente."

        self.conn.commit()
        self.limpiar_formulario()
        self.actualizar_lista_pantalla()
        self.tabview.set("📋 Inventario de Alimentos")
        messagebox.showinfo("Éxito", msg)

    def preparar_edicion(self, id_alimento):
        self.cursor.execute("""
            SELECT nombre, categoria, ubicacion, cantidad, fecha_vencimiento, notas 
            FROM alimentos WHERE id = ?
        """, (id_alimento,))
        prod = self.cursor.fetchone()

        if prod:
            nombre, cat, ubic, cant, fecha_iso, notas = prod

            # Convertir fecha ISO (YYYY-MM-DD) a DD-MM-YYYY para mostrar en el form
            fecha_dt = datetime.strptime(fecha_iso, "%Y-%m-%d")
            fecha_str = fecha_dt.strftime("%d-%m-%Y")

            self.id_edicion = id_alimento
            self.lbl_titulo_form.configure(text="✏️ Editar Alimento")

            self.txt_nombre.delete(0, "end")
            self.txt_nombre.insert(0, nombre)
            self.cbo_categoria.set(cat)
            self.cbo_ubicacion.set(ubic)
            self.txt_cantidad.delete(0, "end")
            self.txt_cantidad.insert(0, cant)
            self.txt_fecha.delete(0, "end")
            self.txt_fecha.insert(0, fecha_str)
            self.txt_notas.delete(0, "end")
            self.txt_notas.insert(0, notas if notas else "")

            self.btn_guardar.configure(text="Actualizar Alimento")
            self.btn_cancelar.pack(side="left", padx=5)

            self.tabview.set("➕ Registrar / Editar")

    def limpiar_formulario(self):
        self.id_edicion = None
        self.lbl_titulo_form.configure(text="Registrar Nuevo Alimento")
        self.txt_nombre.delete(0, "end")
        self.txt_cantidad.delete(0, "end")
        self.txt_fecha.delete(0, "end")
        self.txt_notas.delete(0, "end")
        self.btn_guardar.configure(text="Guardar Alimento")
        self.btn_cancelar.pack_forget()

    def eliminar_alimento(self, id_alimento):
        # 1. Recuperamos el nombre del alimento para personalizar el mensaje
        self.cursor.execute("SELECT nombre FROM alimentos WHERE id = ?", (id_alimento,))
        resultado = self.cursor.fetchone()
        
        # Si por algún motivo no lo encuentra, usamos un texto genérico
        nombre_alimento = resultado[0] if resultado else "este alimento"

        # 2. Mostramos el cuadro de diálogo de confirmación
        respuesta = messagebox.askyesno(
            "Confirmar consumo", 
            f"¿Estás seguro de que deseas marcar '{nombre_alimento}' como consumido?\n\nEsta acción lo eliminará de tu inventario."
        )

        # 3. Si el usuario hace clic en "Sí", respuesta será True y lo borramos
        if respuesta:
            self.cursor.execute("DELETE FROM alimentos WHERE id = ?", (id_alimento,))
            self.conn.commit()
            self.actualizar_lista_pantalla()
            
            # Opcional: un pequeño aviso de que se ha borrado con éxito
            messagebox.showinfo("Consumido", f"'{nombre_alimento}' eliminado del inventario.")

    def actualizar_lista_pantalla(self):
        for widget in self.frame_lista.winfo_children():
            widget.destroy()

        # Construir consulta SQL dinámica según filtros
        query = "SELECT id, nombre, categoria, ubicacion, cantidad, fecha_vencimiento, notas FROM alimentos WHERE 1=1"
        params = []

        # Filtro texto
        busqueda = self.txt_buscar.get().strip()
        if busqueda:
            query += " AND nombre LIKE ?"
            params.append(f"%{busqueda}%")

        # Filtro categoría
        cat_filtro = self.cbo_filtro_cat.get()
        if cat_filtro and cat_filtro != "Todas las Categorías":
            query += " AND categoria = ?"
            params.append(cat_filtro)

        # Filtro ubicación
        ubic_filtro = self.cbo_filtro_ubic.get()
        if ubic_filtro and ubic_filtro != "Todas las Ubicaciones":
            query += " AND ubicacion = ?"
            params.append(ubic_filtro)

        # Ordenar por fecha cronológica (YYYY-MM-DD ASC)
        query += " ORDER BY fecha_vencimiento ASC"

        self.cursor.execute(query, params)
        productos = self.cursor.fetchall()

        hoy = datetime.now().date()

        for fila, (id_prod, nombre, cat, ubic, cant, fecha_iso, notas) in enumerate(productos):
            fecha_venc_dt = datetime.strptime(fecha_iso, "%Y-%m-%d").date()
            fecha_venc_user = fecha_venc_dt.strftime("%d-%m-%Y")
            dias_restantes = (fecha_venc_dt - hoy).days

            if dias_restantes < 0:
                texto_dias = "¡VENCIDO!"
                color_alerta = "#FF4D4D"
            elif dias_restantes <= 3:
                texto_dias = f"¡Urgente! ({dias_restantes} d)"
                color_alerta = "#FFA500"
            else:
                texto_dias = f"{dias_restantes} días"
                color_alerta = "#2ECC71"

            # Tarjeta de producto
            card = ctk.CTkFrame(self.frame_lista)
            card.grid(row=fila, column=0, pady=5, padx=5, sticky="ew")
            card.grid_columnconfigure(0, weight=2)
            card.grid_columnconfigure(1, weight=1)
            card.grid_columnconfigure(2, weight=1)

            # Información principal
            info_texto = f"• {nombre} ({cant})"
            lbl_nombre = ctk.CTkLabel(card, text=info_texto, font=ctk.CTkFont(size=14, weight="bold"), anchor="w")
            lbl_nombre.grid(row=0, column=0, padx=10, pady=(5,0), sticky="w")

            detalles_sub = f"   📍 {ubic}  |  🏷️ {cat}"
            lbl_sub = ctk.CTkLabel(card, text=detalles_sub, font=ctk.CTkFont(size=11), text_color="gray", anchor="w")
            lbl_sub.grid(row=1, column=0, padx=10, pady=(0, 2 if notas else 5), sticky="w")

            if notas:
                lbl_notas = ctk.CTkLabel(
                    card, 
                    text=f"   📝 {notas}", 
                    font=ctk.CTkFont(size=11, slant="italic"), 
                    text_color="#A9A9A9", 
                    anchor="w"
                )
                lbl_notas.grid(row=2, column=0, padx=10, pady=(0, 5), sticky="w")

            # Fecha e Indicador de Días
            lbl_fecha = ctk.CTkLabel(card, text=f"Vence: {fecha_venc_user}", font=ctk.CTkFont(size=12))
            lbl_fecha.grid(row=0, column=1, rowspan=3, padx=10, sticky="w")

            lbl_status = ctk.CTkLabel(card, text=texto_dias, text_color=color_alerta, font=ctk.CTkFont(size=12, weight="bold"))
            lbl_status.grid(row=0, column=2, rowspan=3, padx=10, sticky="w")

            # Botones de Acción (Editar y Consumido)
            frame_acciones = ctk.CTkFrame(card, fg_color="transparent")
            frame_acciones.grid(row=0, column=3, rowspan=3, padx=10, pady=5, sticky="e")

            btn_editar = ctk.CTkButton(
                frame_acciones, 
                text="✏️", 
                width=35, 
                height=28,
                fg_color="#3B8ED0",
                hover_color="#1F6AA5",
                command=lambda id_p=id_prod: self.preparar_edicion(id_p)
            )
            btn_editar.pack(side="left", padx=2)

            btn_comer = ctk.CTkButton(
                frame_acciones, 
                text="Consumido ✓", 
                width=90, 
                height=28,
                fg_color="#4A4A4A", 
                hover_color="#333333",
                command=lambda id_p=id_prod: self.eliminar_alimento(id_p)
            )
            btn_comer.pack(side="left", padx=2)

if __name__ == "__main__":
    app = AppVencimientoComida()
    app.mainloop()