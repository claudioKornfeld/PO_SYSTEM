#!/usr/bin/env python3
"""
Lanzador Principal del Sistema PO — Lilis S.A.
Punto de entrada único para todos los operadores.

Funciones:
    1. Actualizar Datos   — corre main_proceso_po.py con log en tiempo real
    2. Emitir PO          — abre la ventana de emisión de Purchase Orders
    3. Historial de POs   — ver y reimprimir POs anteriores
"""

import os
import sys
import subprocess
import threading
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# Agregar el directorio de scripts al path
script_dir = Path(__file__).parent
sys.path.insert(0, str(script_dir))


# ============================================================================
# COLORES Y ESTILOS
# ============================================================================

COLOR_FONDO      = '#f0f2f5'
COLOR_HEADER     = '#1a1a6e'
COLOR_HEADER2    = '#2d2d8e'
COLOR_BLANCO     = '#ffffff'
COLOR_BTN_VERDE  = '#1b5e20'
COLOR_BTN_AZUL   = '#0d47a1'
COLOR_BTN_GRIS   = '#37474f'
COLOR_BTN_HOVER  = '#FF8F00'
COLOR_TEXTO      = '#212121'
COLOR_SUBTEXTO   = '#757575'
COLOR_OK         = '#2e7d32'
COLOR_ERROR      = '#c62828'
COLOR_WARN       = '#e65100'


# ============================================================================
# VENTANA PRINCIPAL
# ============================================================================

class LanzadorPO:

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Sistema PO — Lilis S.A.")
        self.root.geometry("520x420")
        self.root.resizable(False, False)
        self.root.configure(bg=COLOR_FONDO)

        # Centrar en pantalla
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth()  - 520) // 2
        y = (self.root.winfo_screenheight() - 420) // 2
        self.root.geometry(f"520x420+{x}+{y}")

        self._construir_ui()

    def _construir_ui(self):

        # ── Header ──
        frame_header = tk.Frame(self.root, bg=COLOR_HEADER, pady=18)
        frame_header.pack(fill='x')

        tk.Label(
            frame_header,
            text="LILIS S.A.",
            font=('Helvetica', 18, 'bold'),
            fg=COLOR_BLANCO, bg=COLOR_HEADER,
        ).pack()

        tk.Label(
            frame_header,
            text="Sistema de Purchase Orders",
            font=('Helvetica', 10),
            fg='#aab4d8', bg=COLOR_HEADER,
        ).pack()

        # ── Fecha y hora ──
        self.lbl_fecha = tk.Label(
            self.root,
            text='',
            font=('Helvetica', 8),
            fg=COLOR_SUBTEXTO, bg=COLOR_FONDO,
        )
        self.lbl_fecha.pack(anchor='e', padx=20, pady=(6, 0))
        self._actualizar_reloj()

        # ── Botones principales ──
        frame_botones = tk.Frame(self.root, bg=COLOR_FONDO)
        frame_botones.pack(fill='both', expand=True, padx=40, pady=10)

        self._crear_boton(
            frame_botones,
            icono      = '⟳',
            titulo     = 'ACTUALIZAR DATOS',
            subtitulo  = 'Procesa exportación Gecom y actualiza el maestro',
            color      = COLOR_BTN_GRIS,
            comando    = self._actualizar_datos,
            row        = 0,
        )

        self._crear_boton(
            frame_botones,
            icono      = '✦',
            titulo     = 'EMITIR PURCHASE ORDER',
            subtitulo  = 'Seleccionar proveedor, productos y generar PO',
            color      = COLOR_BTN_AZUL,
            comando    = self._emitir_po,
            row        = 1,
        )

        self._crear_boton(
            frame_botones,
            icono      = '☰',
            titulo     = 'HISTORIAL DE POs',
            subtitulo  = 'Consultar y reimprimir Purchase Orders anteriores',
            color      = COLOR_BTN_VERDE,
            comando    = self._ver_historial,
            row        = 2,
        )

        frame_botones.grid_columnconfigure(0, weight=1)

        # ── Footer con botón Cerrar ──
        frame_footer = tk.Frame(self.root, bg=COLOR_FONDO)
        frame_footer.pack(side='bottom', fill='x', padx=20, pady=6)

        tk.Label(
            frame_footer,
            text="v2.2  —  © Lilis S.A.",
            font=('Helvetica', 7),
            fg=COLOR_SUBTEXTO, bg=COLOR_FONDO,
        ).pack(side='left')

        tk.Button(
            frame_footer,
            text="✕  Cerrar",
            command=self.root.destroy,
            bg=COLOR_BTN_GRIS, fg=COLOR_BLANCO,
            font=('Helvetica', 8, 'bold'),
            relief='flat', cursor='hand2',
            padx=12, pady=3,
        ).pack(side='right')

    def _crear_boton(self, parent, icono, titulo, subtitulo, color, comando, row):
        """Crea un botón grande con ícono, título y subtítulo"""

        frame = tk.Frame(parent, bg=color, cursor='hand2')
        frame.grid(row=row, column=0, sticky='ew', pady=5, ipady=10)

        # Contenido interno
        frame_inner = tk.Frame(frame, bg=color)
        frame_inner.pack(fill='x', padx=20)

        tk.Label(
            frame_inner,
            text=icono,
            font=('Helvetica', 20),
            fg=COLOR_BLANCO, bg=color,
        ).pack(side='left', padx=(0, 12))

        frame_texto = tk.Frame(frame_inner, bg=color)
        frame_texto.pack(side='left', fill='x', expand=True)

        tk.Label(
            frame_texto,
            text=titulo,
            font=('Helvetica', 11, 'bold'),
            fg=COLOR_BLANCO, bg=color,
            anchor='w',
        ).pack(fill='x')

        tk.Label(
            frame_texto,
            text=subtitulo,
            font=('Helvetica', 8),
            fg='#c8d0e8', bg=color,
            anchor='w',
        ).pack(fill='x')

        # Bind clicks en todos los widgets del botón
        for widget in [frame, frame_inner, frame_texto] + frame_inner.winfo_children() + frame_texto.winfo_children():
            widget.bind('<Button-1>', lambda e, cmd=comando: cmd())
            widget.bind('<Enter>',    lambda e, f=frame, c=color: f.configure(bg=self._oscurecer(c)))
            widget.bind('<Leave>',    lambda e, f=frame, c=color: f.configure(bg=c))

    def _oscurecer(self, color_hex):
        """Oscurece un color hex para el efecto hover"""
        r = int(color_hex[1:3], 16)
        g = int(color_hex[3:5], 16)
        b = int(color_hex[5:7], 16)
        factor = 0.80
        return f"#{int(r*factor):02x}{int(g*factor):02x}{int(b*factor):02x}"

    def _actualizar_reloj(self):
        ahora = datetime.now().strftime('%A %d/%m/%Y  %H:%M:%S')
        self.lbl_fecha.config(text=ahora)
        self.root.after(1000, self._actualizar_reloj)

    # ------------------------------------------------------------------ #
    # ACCIÓN 1: ACTUALIZAR DATOS
    # ------------------------------------------------------------------ #

    def _actualizar_datos(self):
        """Abre ventana de progreso y corre main_proceso_po.py"""
        VentanaActualizacion(self.root)

    # ------------------------------------------------------------------ #
    # ACCIÓN 2: EMITIR PO
    # ------------------------------------------------------------------ #

    def _emitir_po(self):
        """Abre la ventana de emisión de PO como Toplevel (no mainloop anidado)"""
        try:
            from config import get_rutas
            from utils import get_logger
            from core.generador_po import GeneradorPO
            from core.ventana_po import VentanaPO

            rutas  = get_rutas()
            logger = get_logger('EmitirPO')

            # Verificar BD disponible
            from utils.access_connector import AccessConnector
            try:
                with AccessConnector(rutas, logger) as db:
                    db.leer_proveedores()
            except Exception as e:
                messagebox.showerror(
                    "Base de datos no disponible",
                    f"No se pudo conectar a la base de datos:\n{e}\n\n"
                    "Ejecute primero 'Actualizar Datos'."
                )
                return

            generador = GeneradorPO(rutas, logger)

            # Crear como Toplevel hijo del lanzador, NO como ventana independiente
            ventana_top = tk.Toplevel(self.root)
            ventana_top.grab_set()
            # Pasar la ventana Toplevel existente al constructor modificado
            VentanaPO(generador, ventana_existente=ventana_top)

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la ventana de emisión:\n{e}")

    # ------------------------------------------------------------------ #
    # ACCIÓN 3: HISTORIAL
    # ------------------------------------------------------------------ #

    def _ver_historial(self):
        """Abre la ventana de historial de POs"""
        try:
            from config import get_rutas
            from utils import get_logger

            rutas  = get_rutas()
            logger = get_logger('Historial')

            VentanaHistorial(self.root, rutas, logger)

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el historial:\n{e}")

    def ejecutar(self):
        self.root.mainloop()


# ============================================================================
# VENTANA DE ACTUALIZACIÓN CON LOG EN TIEMPO REAL
# ============================================================================

class VentanaActualizacion(tk.Toplevel):
    """
    Corre main_proceso_po.py en un subprocess y muestra
    el output en tiempo real en un área de texto.
    """

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Actualizando datos — Lilis S.A.")
        self.geometry("700x500")
        self.resizable(True, True)
        self.configure(bg=COLOR_FONDO)
        self.grab_set()

        self._proceso = None
        self._corriendo = False

        self._construir_ui()
        self._iniciar_proceso()

    def _construir_ui(self):

        # Header
        frame_h = tk.Frame(self, bg=COLOR_HEADER, pady=10)
        frame_h.pack(fill='x')
        tk.Label(frame_h, text="ACTUALIZANDO DATOS",
                 font=('Helvetica', 12, 'bold'),
                 fg=COLOR_BLANCO, bg=COLOR_HEADER).pack()

        # Estado
        self.lbl_estado = tk.Label(
            self,
            text="Iniciando proceso...",
            font=('Helvetica', 9, 'italic'),
            fg=COLOR_BTN_AZUL, bg=COLOR_FONDO,
        )
        self.lbl_estado.pack(pady=(8, 2))

        # Barra de progreso indeterminada
        self.progress = ttk.Progressbar(self, mode='indeterminate', length=660)
        self.progress.pack(padx=20, pady=4)
        self.progress.start(12)

        # Área de log
        frame_log = tk.Frame(self, bg=COLOR_FONDO)
        frame_log.pack(fill='both', expand=True, padx=20, pady=8)

        tk.Label(frame_log, text="Log del proceso:",
                 font=('Helvetica', 8, 'bold'),
                 fg=COLOR_TEXTO, bg=COLOR_FONDO).pack(anchor='w')

        self.txt_log = scrolledtext.ScrolledText(
            frame_log,
            font=('Courier', 8),
            bg='#1e1e1e', fg='#d4d4d4',
            height=18,
            state='disabled',
            wrap='word',
        )
        self.txt_log.pack(fill='both', expand=True)

        # Tags de color para el log
        self.txt_log.tag_configure('ok',    foreground='#4ec9b0')
        self.txt_log.tag_configure('error', foreground='#f44747')
        self.txt_log.tag_configure('warn',  foreground='#dcdcaa')
        self.txt_log.tag_configure('info',  foreground='#d4d4d4')

        # Botón cerrar (habilitado solo al terminar)
        self.btn_cerrar = tk.Button(
            self,
            text="Cerrar",
            command=self.destroy,
            state='disabled',
            bg=COLOR_BTN_GRIS, fg=COLOR_BLANCO,
            font=('Helvetica', 9, 'bold'),
            relief='flat', width=12,
        )
        self.btn_cerrar.pack(pady=8)

    def _iniciar_proceso(self):
        """Lanza main_proceso_po.py en un subprocess"""
        self._corriendo = True
        # Minimizar la ventana principal para ocultar la consola detrás
        self.master.iconify()

        def correr():
            try:
                main_script = script_dir / 'main_proceso_po.py'
                # CREATE_NO_WINDOW evita que aparezca consola negra en Windows
                flags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
                self._proceso = subprocess.Popen(
                    [sys.executable, str(main_script)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding='utf-8',
                    errors='replace',
                    cwd=str(script_dir),
                    creationflags=flags,
                )

                for linea in self._proceso.stdout:
                    linea = linea.rstrip()
                    self.after(0, lambda l=linea: self._agregar_log(l))

                self._proceso.wait()
                codigo = self._proceso.returncode
                self.after(0, lambda: self._proceso_terminado(codigo))

            except Exception as e:
                self.after(0, lambda: self._proceso_terminado(-1, str(e)))

        threading.Thread(target=correr, daemon=True).start()

    def _agregar_log(self, linea):
        """Agrega una línea al área de log con color según contenido"""
        self.txt_log.config(state='normal')

        if '✔' in linea or 'COMPLETADO' in linea or 'exitosamente' in linea.lower():
            tag = 'ok'
        elif '✘' in linea or 'ERROR' in linea or 'Error' in linea:
            tag = 'error'
        elif '⚠' in linea or 'WARNING' in linea or 'omitida' in linea:
            tag = 'warn'
        else:
            tag = 'info'

        self.txt_log.insert('end', linea + '\n', tag)
        self.txt_log.see('end')
        self.txt_log.config(state='disabled')

    def _proceso_terminado(self, codigo, error_msg=None):
        """Actualiza la UI cuando el proceso termina"""
        self._corriendo = False
        self.progress.stop()
        self.progress.config(mode='determinate', value=100)
        self.btn_cerrar.config(state='normal')
        # Restaurar la ventana principal
        self.master.deiconify()

        if error_msg:
            self.lbl_estado.config(
                text=f"Error inesperado: {error_msg}",
                fg=COLOR_ERROR,
            )
        elif codigo == 0:
            self.lbl_estado.config(
                text="✔ Proceso completado exitosamente",
                fg=COLOR_OK,
            )
            self.progress.config(style='green.Horizontal.TProgressbar')
        else:
            self.lbl_estado.config(
                text=f"⚠ El proceso terminó con errores (código {codigo})",
                fg=COLOR_WARN,
            )

    def destroy(self):
        if self._proceso and self._corriendo:
            try:
                self._proceso.terminate()
            except Exception:
                pass
        super().destroy()


# ============================================================================
# VENTANA DE HISTORIAL DE POs
# ============================================================================

class VentanaHistorial(tk.Toplevel):
    """
    Muestra el historial de POs emitidas con opción de reimprimir.
    """

    def __init__(self, parent, rutas, logger):
        super().__init__(parent)
        self.title("Historial de Purchase Orders — Lilis S.A.")
        self.geometry("900x550")
        self.resizable(True, True)
        self.configure(bg=COLOR_FONDO)
        self.grab_set()

        self.rutas  = rutas
        self.logger = logger
        self.df_pos = None

        self._construir_ui()
        self._cargar_historial()

    def _construir_ui(self):

        # Header
        frame_h = tk.Frame(self, bg=COLOR_HEADER, pady=10)
        frame_h.pack(fill='x')
        tk.Label(frame_h, text="HISTORIAL DE PURCHASE ORDERS",
                 font=('Helvetica', 12, 'bold'),
                 fg=COLOR_BLANCO, bg=COLOR_HEADER).pack()

        # Filtros
        frame_filtros = tk.Frame(self, bg=COLOR_FONDO, pady=6)
        frame_filtros.pack(fill='x', padx=20)

        tk.Label(frame_filtros, text="Buscar:", bg=COLOR_FONDO,
                 font=('Helvetica', 9)).pack(side='left')

        self.var_buscar = tk.StringVar()
        tk.Entry(frame_filtros, textvariable=self.var_buscar,
                 width=30, font=('Helvetica', 9)).pack(side='left', padx=5)
        self.var_buscar.trace('w', lambda *a: self._filtrar())

        tk.Label(frame_filtros, text="Estado:", bg=COLOR_FONDO,
                 font=('Helvetica', 9)).pack(side='left', padx=(15, 3))

        self.var_estado = tk.StringVar(value='TODOS')
        estados = ['TODOS', 'BORRADOR', 'EMITIDA', 'ENVIADA',
                   'RECIBIDA_PARCIAL', 'RECIBIDA_COMPLETA', 'CANCELADA']
        ttk.Combobox(frame_filtros, textvariable=self.var_estado,
                     values=estados, width=18,
                     font=('Helvetica', 9), state='readonly').pack(side='left')
        self.var_estado.trace('w', lambda *a: self._filtrar())

        tk.Button(frame_filtros, text="↺ Actualizar",
                  command=self._cargar_historial,
                  bg=COLOR_BTN_GRIS, fg=COLOR_BLANCO,
                  font=('Helvetica', 8), relief='flat',
                  cursor='hand2').pack(side='right')

        # Tabla
        frame_tabla = tk.Frame(self, bg=COLOR_FONDO)
        frame_tabla.pack(fill='both', expand=True, padx=20, pady=5)

        cols = ('numero', 'fecha', 'proveedor', 'estado', 'total', 'moneda', 'usuario')
        self.tree = ttk.Treeview(frame_tabla, columns=cols, show='headings', height=16)

        self.tree.heading('numero',    text='N° PO')
        self.tree.heading('fecha',     text='Fecha')
        self.tree.heading('proveedor', text='Proveedor')
        self.tree.heading('estado',    text='Estado')
        self.tree.heading('total',     text='Total')
        self.tree.heading('moneda',    text='Mon.')
        self.tree.heading('usuario',   text='Usuario')

        self.tree.column('numero',    width=120, anchor='center')
        self.tree.column('fecha',     width=90,  anchor='center')
        self.tree.column('proveedor', width=280, anchor='w')
        self.tree.column('estado',    width=130, anchor='center')
        self.tree.column('total',     width=90,  anchor='e')
        self.tree.column('moneda',    width=50,  anchor='center')
        self.tree.column('usuario',   width=80,  anchor='center')

        # Tags de color por estado
        self.tree.tag_configure('EMITIDA',           foreground=COLOR_BTN_AZUL)
        self.tree.tag_configure('RECIBIDA_COMPLETA', foreground=COLOR_OK)
        self.tree.tag_configure('CANCELADA',         foreground=COLOR_ERROR)
        self.tree.tag_configure('BORRADOR',          foreground=COLOR_SUBTEXTO)

        scroll_y = ttk.Scrollbar(frame_tabla, orient='vertical',   command=self.tree.yview)
        scroll_x = ttk.Scrollbar(frame_tabla, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tree.grid(row=0, column=0, sticky='nsew')
        scroll_y.grid(row=0, column=1, sticky='ns')
        scroll_x.grid(row=1, column=0, sticky='ew')
        frame_tabla.grid_rowconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(0, weight=1)

        self.tree.bind('<Double-1>', lambda e: self._reimprimir_seleccionada())

        # Botones inferiores
        frame_btns = tk.Frame(self, bg=COLOR_FONDO, pady=8)
        frame_btns.pack(fill='x', padx=20)

        tk.Button(
            frame_btns,
            text="🖨  REIMPRIMIR PO SELECCIONADA",
            command=self._reimprimir_seleccionada,
            bg=COLOR_BTN_AZUL, fg=COLOR_BLANCO,
            font=('Helvetica', 9, 'bold'),
            relief='flat', cursor='hand2', padx=12,
        ).pack(side='left')

        self.lbl_total_pos = tk.Label(
            frame_btns, text='',
            font=('Helvetica', 8, 'italic'),
            fg=COLOR_SUBTEXTO, bg=COLOR_FONDO,
        )
        self.lbl_total_pos.pack(side='right')

        tk.Button(
            frame_btns, text="Cerrar",
            command=self.destroy,
            bg=COLOR_BTN_GRIS, fg=COLOR_BLANCO,
            font=('Helvetica', 9), relief='flat',
            cursor='hand2', padx=10,
        ).pack(side='right', padx=8)

    def _cargar_historial(self):
        """Carga las POs desde Access"""
        def cargar():
            try:
                from utils.access_connector import AccessConnector
                with AccessConnector(self.rutas, self.logger) as db:
                    self.df_pos       = db.leer_tabla('tbl_PurchaseOrders')
                    self.df_prov      = db.leer_proveedores()
                self.after(0, self._poblar_tabla)
            except Exception as e:
                msg = str(e)
                self.after(0, lambda: messagebox.showerror(
                    "Error", f"No se pudo cargar el historial:\n{msg}", parent=self))

        threading.Thread(target=cargar, daemon=True).start()

    def _poblar_tabla(self, filtro='', estado='TODOS'):
        """Llena el Treeview con las POs"""
        if self.df_pos is None:
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        # Merge con proveedores para mostrar nombre
        df = self.df_pos.copy()
        if hasattr(self, 'df_prov') and not self.df_prov.empty:
            df = df.merge(
                self.df_prov[['id_proveedor', 'nombre']],
                on='id_proveedor', how='left'
            )
            df['nombre'] = df['nombre'].fillna(df['id_proveedor'].astype(str))
        else:
            df['nombre'] = df['id_proveedor'].astype(str)

        filtro = filtro.lower()
        n = 0
        for _, row in df.iterrows():
            numero   = str(row.get('numero_PO', ''))
            proveedor= str(row.get('nombre', ''))
            estado_r = str(row.get('estado', ''))
            total    = row.get('total_usd', 0) or 0
            moneda   = str(row.get('moneda', 'USD'))
            usuario  = str(row.get('usuario', ''))
            fecha    = row.get('fecha_emision', '')
            if hasattr(fecha, 'strftime'):
                fecha = fecha.strftime('%d/%m/%Y')
            else:
                fecha = str(fecha)[:10]

            # Filtro por estado
            if estado != 'TODOS' and estado_r != estado:
                continue

            # Filtro por texto
            if filtro and all(filtro not in v.lower()
                               for v in [numero, proveedor, usuario]):
                continue

            self.tree.insert('', 'end',
                iid=numero,
                values=(numero, fecha, proveedor, estado_r,
                        f"{float(total):,.2f}", moneda, usuario),
                tags=(estado_r,)
            )
            n += 1

        self.lbl_total_pos.config(text=f"{n} PO(s) encontrada(s)")

    def _filtrar(self):
        self._poblar_tabla(
            filtro=self.var_buscar.get(),
            estado=self.var_estado.get(),
        )

    def _reimprimir_seleccionada(self):
        """Regenera el PDF de la PO seleccionada"""
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Atención",
                                   "Seleccioná una PO de la lista primero", parent=self)
            return

        numero_po = sel[0]

        def reimprimir():
            try:
                from utils.access_connector import AccessConnector
                from core.generador_po import GeneradorPO

                generador = GeneradorPO(self.rutas, self.logger)

                with AccessConnector(self.rutas, self.logger) as db:
                    # Leer cabecera
                    df_cab = db.ejecutar_query(
                        "SELECT * FROM tbl_PurchaseOrders WHERE numero_PO = ?",
                        params=(numero_po,)
                    )
                    if df_cab.empty:
                        raise ValueError(f"PO {numero_po} no encontrada")

                    cab = df_cab.iloc[0].to_dict()

                    # Leer detalle
                    df_det = db.leer_detalle_po(numero_po)

                    # Leer proveedor
                    proveedor_info = generador._get_info_proveedor(cab['id_proveedor'])

                # Reconstruir items para el PDF
                items = []
                for _, row in df_det.iterrows():
                    items.append({
                        'id_ProductoProveedor': str(row.get('id_ProductoProveedor', '')),
                        'codigo_articulo':      str(row.get('codigo_articulo', '')),
                        'descripcion_articulo': str(row.get('descripcion_articulo', '')),
                        'descripcion_proveedor':'',
                        'sku':                  str(row.get('proveedor_nrocatalogo', '—')),
                        'cantidad':             float(row.get('cantidad', 0)),
                        'precio_unitario':      float(row.get('precio_unitario', 0)),
                        'moneda':               str(row.get('moneda', 'USD')),
                        'unidad':               'Unid.',
                    })

                fecha_cab = cab.get('fecha_emision')

                archivo_pdf = generador._generar_pdf(
                    numero_po     = numero_po,
                    proveedor     = proveedor_info,
                    items         = items,
                    total         = float(cab.get('total_usd', 0) or 0),
                    moneda        = str(cab.get('moneda', 'USD')),
                    payment_terms = str(cab.get('observaciones', '') or 'Anticipado'),
                    terms_of_sale = 'FOB',
                    fecha_po      = fecha_cab,
                )

                self.after(0, lambda: self._reimpresion_ok(archivo_pdf))

            except Exception as e:
                msg = str(e)
                self.after(0, lambda: messagebox.showerror(
                    "Error", f"No se pudo reimprimir:\n{msg}", parent=self))

        threading.Thread(target=reimprimir, daemon=True).start()

    def _reimpresion_ok(self, archivo_pdf):
        respuesta = messagebox.askyesno(
            "PDF Generado",
            f"PDF regenerado:\n{archivo_pdf.name}\n\n¿Abrir el archivo?",
            parent=self,
        )
        if respuesta:
            import os
            os.startfile(str(archivo_pdf))


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    app = LanzadorPO()
    app.ejecutar()
