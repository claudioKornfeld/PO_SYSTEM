#!/usr/bin/env python3
"""
Interfaz gráfica para emisión de Purchase Orders
3 pasos: Seleccionar proveedor → Cargar cantidades → Confirmar y generar

Cambios v2.1:
    - Precio editable en el popup de cantidad (se sugiere precio de lista)
    - El PDF se abre automáticamente al terminar de generar la PO
    - items_seleccionados ahora guarda {'qty': N, 'precio': P} por producto
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import threading
from datetime import datetime


class VentanaPO:
    """
    Interfaz tkinter de 3 pasos para emitir una PO.

    Paso 1: Seleccionar proveedor
    Paso 2: Cargar cantidades y precios (lista completa, marcando los que tienen existencia)
    Paso 3: Confirmar datos y generar PDF
    """

    COLOR_HEADER  = '#1a1a6e'
    COLOR_BLANCO  = '#ffffff'
    COLOR_GRIS    = '#f5f5f5'
    COLOR_AZUL    = '#e8eaf6'
    COLOR_VERDE   = '#e8f5e9'
    COLOR_TEXTO   = '#212121'
    COLOR_EXIS    = '#2e7d32'   # verde oscuro para productos con existencia
    COLOR_SIN     = '#757575'   # gris para productos sin existencia

    def __init__(self, generador_po, ventana_existente=None):
        """
        Args:
            generador_po:      Instancia de GeneradorPO
            ventana_existente: Tk.Toplevel existente (cuando se lanza desde el lanzador).
                               Si es None, crea su propia ventana Tk root.
        """
        self.gen = generador_po

        # Modo standalone (emitir_po.py) o embebido en lanzador
        if ventana_existente is not None:
            self.root = ventana_existente
            self._standalone = False
        else:
            self.root = tk.Tk()
            self._standalone = True

        self.root.title("Emisión de Purchase Order — Lilis S.A.")
        self.root.geometry("1000x700")
        self.root.configure(bg=self.COLOR_GRIS)
        self.root.resizable(True, True)

        # Estado interno
        self.paso_actual     = 1
        self.proveedor_sel   = None   # {'id': ..., 'nombre': ...}
        self.df_proveedores  = None
        self.df_productos    = None

        # items_seleccionados: {id_ProductoProveedor: {'qty': N, 'precio': P}}
        # El precio es editable por el operador (puede diferir del precio de lista)
        self.items_seleccionados = {}

        # Variables tkinter
        self.var_buscar_prov  = tk.StringVar()
        self.var_buscar_prod  = tk.StringVar()
        self.var_payment      = tk.StringVar(value='Anticipado')
        self.var_terms        = tk.StringVar(value='FOB')
        self.var_obs          = tk.StringVar()
        self.var_usuario      = tk.StringVar(value='sistema')

        # Listas de términos (se cargan desde Access)
        self.lista_terminos_pago  = ['Anticipado', 'A la recepción', '30 días', '60 días']
        self.lista_terminos_venta = ['FOB', 'FOB MIAMI', 'DAT BUENOS AIRES', 'CIF', 'CTP MIAMI', 'EXW']

        # Fecha de la PO (por defecto hoy, editable)
        self.fecha_po = datetime.now()

        self._construir_ui()
        self._cargar_proveedores()

    # ------------------------------------------------------------------ #
    # CONSTRUCCIÓN DE LA UI
    # ------------------------------------------------------------------ #

    def _construir_ui(self):
        """Construye el layout principal"""

        # ── Título ──
        frame_titulo = tk.Frame(self.root, bg=self.COLOR_HEADER, pady=8)
        frame_titulo.pack(fill='x')
        tk.Label(
            frame_titulo,
            text="EMISIÓN DE PURCHASE ORDER — LILIS S.A.",
            font=('Helvetica', 13, 'bold'),
            fg=self.COLOR_BLANCO,
            bg=self.COLOR_HEADER,
        ).pack()

        # ── Indicador de pasos ──
        self.frame_pasos = tk.Frame(self.root, bg=self.COLOR_GRIS, pady=6)
        self.frame_pasos.pack(fill='x', padx=20)
        self._actualizar_indicador_pasos()

        # ── Contenido (se reemplaza en cada paso) ──
        self.frame_contenido = tk.Frame(self.root, bg=self.COLOR_GRIS)
        self.frame_contenido.pack(fill='both', expand=True, padx=20, pady=5)

        # ── Botones de navegación ──
        frame_botones = tk.Frame(self.root, bg=self.COLOR_GRIS, pady=8)
        frame_botones.pack(fill='x', padx=20)

        self.btn_atras = tk.Button(
            frame_botones, text="◀  Atrás",
            command=self._paso_atras,
            width=12, state='disabled',
            bg='#90a4ae', fg='white',
            font=('Helvetica', 9, 'bold'),
            relief='flat', cursor='hand2',
        )
        self.btn_atras.pack(side='left')

        self.btn_siguiente = tk.Button(
            frame_botones, text="Siguiente  ▶",
            command=self._paso_siguiente,
            width=14,
            bg=self.COLOR_HEADER, fg='white',
            font=('Helvetica', 9, 'bold'),
            relief='flat', cursor='hand2',
        )
        self.btn_siguiente.pack(side='right')

        self.btn_generar = tk.Button(
            frame_botones, text="✔  GENERAR PO",
            command=self._generar_po,
            width=16,
            bg='#2e7d32', fg='white',
            font=('Helvetica', 10, 'bold'),
            relief='flat', cursor='hand2',
        )
        # El botón generar aparece solo en el paso 3

        self._mostrar_paso_1()

    def _actualizar_indicador_pasos(self):
        """Redibuja el indicador de pasos arriba"""
        for widget in self.frame_pasos.winfo_children():
            widget.destroy()

        pasos = [
            (1, "1. Proveedor"),
            (2, "2. Productos"),
            (3, "3. Confirmar"),
        ]
        for num, texto in pasos:
            activo   = (num == self.paso_actual)
            completo = (num < self.paso_actual)
            color_bg = self.COLOR_HEADER if activo else ('#4caf50' if completo else '#bdbdbd')

            tk.Label(
                self.frame_pasos,
                text=texto,
                font=('Helvetica', 9, 'bold' if activo else 'normal'),
                bg=color_bg, fg=self.COLOR_BLANCO,
                padx=14, pady=4,
                relief='flat',
            ).pack(side='left', padx=3)

    # ------------------------------------------------------------------ #
    # PASO 1: SELECCIONAR PROVEEDOR
    # ------------------------------------------------------------------ #

    def _mostrar_paso_1(self):
        """Muestra la pantalla de selección de proveedor"""
        self._limpiar_contenido()
        self.paso_actual = 1
        self._actualizar_indicador_pasos()
        self.btn_atras.config(state='disabled')
        self.btn_siguiente.pack(side='right')
        self.btn_generar.pack_forget()

        tk.Label(
            self.frame_contenido,
            text="Seleccioná el proveedor",
            font=('Helvetica', 11, 'bold'),
            bg=self.COLOR_GRIS, fg=self.COLOR_HEADER,
        ).pack(anchor='w', pady=(5, 3))

        # Buscador
        frame_buscar = tk.Frame(self.frame_contenido, bg=self.COLOR_GRIS)
        frame_buscar.pack(fill='x', pady=3)
        tk.Label(frame_buscar, text="Buscar:", bg=self.COLOR_GRIS,
                 font=('Helvetica', 9)).pack(side='left')
        entry_buscar = tk.Entry(frame_buscar, textvariable=self.var_buscar_prov,
                                width=40, font=('Helvetica', 9))
        entry_buscar.pack(side='left', padx=5)
        entry_buscar.bind('<KeyRelease>', lambda e: self._filtrar_proveedores())

        # Lista de proveedores
        frame_lista = tk.Frame(self.frame_contenido, bg=self.COLOR_GRIS)
        frame_lista.pack(fill='both', expand=True, pady=5)

        cols = ('id', 'nombre')
        self.tree_proveedores = ttk.Treeview(
            frame_lista, columns=cols, show='headings', height=18,
            selectmode='browse',
        )
        self.tree_proveedores.heading('id',     text='Código')
        self.tree_proveedores.heading('nombre', text='Nombre del Proveedor')
        self.tree_proveedores.column('id',      width=80,  anchor='center')
        self.tree_proveedores.column('nombre',  width=500, anchor='w')

        scroll = ttk.Scrollbar(frame_lista, orient='vertical',
                               command=self.tree_proveedores.yview)
        self.tree_proveedores.configure(yscrollcommand=scroll.set)
        self.tree_proveedores.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')

        self.tree_proveedores.bind('<<TreeviewSelect>>', self._on_select_proveedor)
        self.tree_proveedores.bind('<Double-1>', lambda e: self._paso_siguiente())

        self.lbl_prov_sel = tk.Label(
            self.frame_contenido,
            text="Ningún proveedor seleccionado",
            font=('Helvetica', 9, 'italic'),
            bg=self.COLOR_GRIS, fg='#757575',
        )
        self.lbl_prov_sel.pack(anchor='w', pady=3)

        self._poblar_lista_proveedores()

    def _cargar_proveedores(self):
        """Carga proveedores y términos desde Access en background"""
        self.df_proveedores = None
        def cargar():
            try:
                self.df_proveedores = self.gen.get_proveedores()
                terminos = self.gen.get_terminos()
                if terminos['pago']:
                    self.lista_terminos_pago = terminos['pago']
                if terminos['venta']:
                    self.lista_terminos_venta = terminos['venta']
                self.root.after(0, self._poblar_lista_proveedores)
            except Exception as e:
                msg = str(e)
                self.root.after(0, lambda: messagebox.showerror(
                    "Error", f"No se pudieron cargar los proveedores:\n{msg}"))
        threading.Thread(target=cargar, daemon=True).start()

    def _poblar_lista_proveedores(self, filtro=''):
        """Llena el Treeview de proveedores"""
        if not hasattr(self, 'tree_proveedores'):
            return
        if self.df_proveedores is None:
            return

        for item in self.tree_proveedores.get_children():
            self.tree_proveedores.delete(item)

        filtro = filtro.lower()
        for _, row in self.df_proveedores.iterrows():
            nombre = str(row['nombre'])
            if filtro and filtro not in nombre.lower() and filtro not in str(row['id_proveedor']):
                continue
            self.tree_proveedores.insert('', 'end', values=(
                row['id_proveedor'], nombre
            ))

    def _filtrar_proveedores(self):
        self._poblar_lista_proveedores(self.var_buscar_prov.get())

    def _on_select_proveedor(self, event):
        sel = self.tree_proveedores.selection()
        if sel:
            valores = self.tree_proveedores.item(sel[0])['values']
            self.proveedor_sel = {'id': valores[0], 'nombre': valores[1]}
            self.lbl_prov_sel.config(
                text=f"Seleccionado: [{valores[0]}] {valores[1]}",
                fg=self.COLOR_EXIS,
            )

    # ------------------------------------------------------------------ #
    # PASO 2: CARGAR PRODUCTOS Y CANTIDADES
    # ------------------------------------------------------------------ #

    def _mostrar_paso_2(self):
        """Muestra la pantalla de selección de productos"""
        self._limpiar_contenido()
        self.paso_actual = 2
        self._actualizar_indicador_pasos()
        self.btn_atras.config(state='normal')
        self.btn_siguiente.pack(side='right')
        self.btn_generar.pack_forget()

        tk.Label(
            self.frame_contenido,
            text=f"Productos de: {self.proveedor_sel['nombre']}",
            font=('Helvetica', 11, 'bold'),
            bg=self.COLOR_GRIS, fg=self.COLOR_HEADER,
        ).pack(anchor='w', pady=(5, 2))

        tk.Label(
            self.frame_contenido,
            text="Verde = tiene existencia en Lilis  |  Doble click para ingresar cantidad y precio  |  Dejá cantidad 0 para no incluir",
            font=('Helvetica', 8, 'italic'),
            bg=self.COLOR_GRIS, fg='#555555',
        ).pack(anchor='w', pady=(0, 4))

        # Buscador
        frame_buscar = tk.Frame(self.frame_contenido, bg=self.COLOR_GRIS)
        frame_buscar.pack(fill='x', pady=2)
        tk.Label(frame_buscar, text="Buscar:", bg=self.COLOR_GRIS,
                 font=('Helvetica', 9)).pack(side='left')
        entry_buscar = tk.Entry(frame_buscar, textvariable=self.var_buscar_prod,
                                width=40, font=('Helvetica', 9))
        entry_buscar.pack(side='left', padx=5)
        entry_buscar.bind('<KeyRelease>', lambda e: self._filtrar_productos())

        # Tabla de productos
        frame_tabla = tk.Frame(self.frame_contenido, bg=self.COLOR_GRIS)
        frame_tabla.pack(fill='both', expand=True)

        cols = ('codigo', 'desc_lilis', 'sku', 'desc_prov', 'precio', 'moneda', 'existencia', 'qty')
        self.tree_productos = ttk.Treeview(
            frame_tabla, columns=cols, show='headings', height=16,
        )

        self.tree_productos.heading('codigo',     text='Código')
        self.tree_productos.heading('desc_lilis', text='Descripción Lilis')
        self.tree_productos.heading('sku',        text='SKU Proveedor')
        self.tree_productos.heading('desc_prov',  text='Descripción Proveedor')
        self.tree_productos.heading('precio',     text='U. Price')
        self.tree_productos.heading('moneda',     text='Mon.')
        self.tree_productos.heading('existencia', text='Exist.')
        self.tree_productos.heading('qty',        text='QTY ✎')

        self.tree_productos.column('codigo',     width=60,  anchor='center')
        self.tree_productos.column('desc_lilis', width=180, anchor='w')
        self.tree_productos.column('sku',        width=90,  anchor='center')
        self.tree_productos.column('desc_prov',  width=200, anchor='w')
        self.tree_productos.column('precio',     width=70,  anchor='e')
        self.tree_productos.column('moneda',     width=45,  anchor='center')
        self.tree_productos.column('existencia', width=55,  anchor='center')
        self.tree_productos.column('qty',        width=55,  anchor='center')

        self.tree_productos.tag_configure('con_existencia', foreground=self.COLOR_EXIS)
        self.tree_productos.tag_configure('sin_existencia', foreground=self.COLOR_SIN)

        scroll_y = ttk.Scrollbar(frame_tabla, orient='vertical',
                                  command=self.tree_productos.yview)
        scroll_x = ttk.Scrollbar(frame_tabla, orient='horizontal',
                                  command=self.tree_productos.xview)
        self.tree_productos.configure(
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set,
        )
        self.tree_productos.grid(row=0, column=0, sticky='nsew')
        scroll_y.grid(row=0, column=1, sticky='ns')
        scroll_x.grid(row=1, column=0, sticky='ew')
        frame_tabla.grid_rowconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(0, weight=1)

        self.tree_productos.bind('<Double-1>', self._editar_qty)

        self._cargar_productos()

        self.lbl_resumen_prod = tk.Label(
            self.frame_contenido,
            text="Doble click en una fila para ingresar cantidad y precio",
            font=('Helvetica', 8, 'italic'),
            bg=self.COLOR_GRIS, fg='#555555',
        )
        self.lbl_resumen_prod.pack(anchor='w', pady=3)

    def _cargar_productos(self):
        """Carga productos del proveedor seleccionado"""
        def cargar():
            try:
                self.df_productos = self.gen.get_productos_proveedor(self.proveedor_sel['id'])
                self.root.after(0, self._poblar_lista_productos)
            except Exception as e:
                msg = str(e)
                self.root.after(0, lambda: messagebox.showerror(
                    "Error", f"No se pudieron cargar los productos:\n{msg}"))
        threading.Thread(target=cargar, daemon=True).start()

    def _poblar_lista_productos(self, filtro=''):
        """Llena el Treeview de productos"""
        if self.df_productos is None:
            return

        for item in self.tree_productos.get_children():
            self.tree_productos.delete(item)

        filtro = filtro.lower()
        for _, row in self.df_productos.iterrows():
            desc_lilis = str(row.get('descripcion_articulo', ''))
            sku        = str(row.get('sku', '—'))
            desc_prov  = str(row.get('proveedor_nombre_producto', ''))
            codigo     = str(row.get('codigo_articulo', ''))

            if filtro and all(filtro not in v.lower() for v in [desc_lilis, sku, desc_prov, codigo]):
                continue

            precio_lista = row.get('ultimo_Precio', 0) or 0
            moneda       = str(row.get('Moneda', 'USD'))
            existencia   = row.get('exist_Lilis', 0) or 0
            id_pp        = str(row.get('id_ProductoProveedor', ''))

            # Si ya tiene qty/precio ingresados, mostrar el precio editado
            sel = self.items_seleccionados.get(id_pp)
            qty_prev    = sel['qty']    if sel else 0
            precio_show = sel['precio'] if sel else precio_lista

            tag = 'con_existencia' if row.get('tiene_existencia') else 'sin_existencia'

            self.tree_productos.insert('', 'end',
                iid=id_pp,
                values=(
                    codigo,
                    desc_lilis,
                    sku,
                    desc_prov,
                    f"{precio_show:,.2f}",
                    moneda,
                    f"{existencia:,.0f}",
                    qty_prev if qty_prev > 0 else '',
                ),
                tags=(tag,)
            )

    def _filtrar_productos(self):
        self._poblar_lista_productos(self.var_buscar_prod.get())

    def _editar_qty(self, event):
        """
        Abre un diálogo para ingresar cantidad Y precio.
        El precio se pre-carga con el valor de lista y es editable
        (para casos de precio especial / promoción).
        """
        region = self.tree_productos.identify_region(event.x, event.y)
        if region != 'cell':
            return

        id_pp = self.tree_productos.identify_row(event.y)
        if not id_pp:
            return

        self.tree_productos.selection_set(id_pp)

        valores = self.tree_productos.item(id_pp)['values']
        desc    = valores[1]   # descripción Lilis
        sku     = valores[2]

        # Precio de lista desde el DataFrame
        row_df = self.df_productos[self.df_productos['id_ProductoProveedor'] == id_pp]
        precio_lista = float(row_df.iloc[0].get('ultimo_Precio', 0) or 0) if not row_df.empty else 0.0

        # Valores previos si ya editó esta fila
        sel_previa = self.items_seleccionados.get(id_pp)
        qty_previa    = sel_previa['qty']    if sel_previa else 0
        precio_previo = sel_previa['precio'] if sel_previa else precio_lista

        # ── Ventana emergente ──
        win = tk.Toplevel(self.root)
        win.title("Cantidad y precio")
        win.geometry("400x240")
        win.resizable(False, False)
        win.grab_set()
        win.configure(bg=self.COLOR_GRIS)

        # Descripción del producto
        tk.Label(win, text=desc, font=('Helvetica', 9, 'bold'),
                 bg=self.COLOR_GRIS, wraplength=360).pack(pady=(12, 2), padx=10)
        tk.Label(win, text=f"SKU: {sku}",
                 font=('Helvetica', 8), bg=self.COLOR_GRIS, fg='#555').pack()

        # Frame de campos
        frame_campos = tk.Frame(win, bg=self.COLOR_GRIS)
        frame_campos.pack(pady=12, padx=20, fill='x')

        # ── Campo Cantidad ──
        tk.Label(frame_campos, text="Cantidad a pedir:",
                 font=('Helvetica', 9), bg=self.COLOR_GRIS,
                 anchor='w').grid(row=0, column=0, sticky='w', pady=4)

        var_qty = tk.StringVar(value=str(int(qty_previa)) if qty_previa > 0 else '')
        entry_qty = tk.Entry(frame_campos, textvariable=var_qty,
                             font=('Helvetica', 11), width=10, justify='center')
        entry_qty.grid(row=0, column=1, sticky='w', padx=10)

        # ── Campo Precio ──
        tk.Label(frame_campos, text="Precio unitario (USD):",
                 font=('Helvetica', 9), bg=self.COLOR_GRIS,
                 anchor='w').grid(row=1, column=0, sticky='w', pady=4)

        var_precio = tk.StringVar(value=f"{precio_previo:.4f}")
        entry_precio = tk.Entry(frame_campos, textvariable=var_precio,
                                font=('Helvetica', 11), width=12, justify='center')
        entry_precio.grid(row=1, column=1, sticky='w', padx=10)

        # Indicador si el precio fue modificado respecto a lista
        lbl_precio_ref = tk.Label(
            frame_campos,
            text=f"  (lista: {precio_lista:,.4f})",
            font=('Helvetica', 8, 'italic'),
            bg=self.COLOR_GRIS, fg='#888',
        )
        lbl_precio_ref.grid(row=1, column=2, sticky='w')

        def _on_precio_change(*args):
            """Resalta si el precio difiere del de lista"""
            try:
                p = float(var_precio.get().replace(',', '.'))
                if abs(p - precio_lista) > 0.0001:
                    entry_precio.config(bg='#fff9c4')   # amarillo suave = precio especial
                    lbl_precio_ref.config(fg='#e65100', text=f"  ⚠ lista: {precio_lista:,.4f}")
                else:
                    entry_precio.config(bg='white')
                    lbl_precio_ref.config(fg='#888', text=f"  (lista: {precio_lista:,.4f})")
            except ValueError:
                pass

        var_precio.trace_add('write', _on_precio_change)

        def confirmar():
            try:
                qty = float(var_qty.get().replace(',', '.'))
                if qty < 0:
                    raise ValueError("qty negativa")
            except ValueError:
                messagebox.showwarning("Error", "Ingresá una cantidad válida (≥ 0)", parent=win)
                return

            try:
                precio = float(var_precio.get().replace(',', '.'))
                if precio < 0:
                    raise ValueError("precio negativo")
            except ValueError:
                messagebox.showwarning("Error", "Ingresá un precio válido (≥ 0)", parent=win)
                return

            if qty == 0:
                # Quitar del pedido
                self.items_seleccionados.pop(id_pp, None)
                self.tree_productos.set(id_pp, 'qty',    '')
                self.tree_productos.set(id_pp, 'precio', f"{precio_lista:,.2f}")
            else:
                self.items_seleccionados[id_pp] = {'qty': qty, 'precio': precio}
                self.tree_productos.set(id_pp, 'qty',    int(qty) if qty == int(qty) else qty)
                self.tree_productos.set(id_pp, 'precio', f"{precio:,.2f}")

            self._actualizar_resumen_productos()
            win.destroy()

        tk.Button(win, text="Confirmar", command=confirmar,
                  bg=self.COLOR_HEADER, fg='white',
                  font=('Helvetica', 9, 'bold'), relief='flat',
                  width=14).pack(pady=8)

        entry_qty.select_range(0, 'end')
        entry_qty.focus_set()
        entry_qty.bind('<Return>', lambda e: entry_precio.focus_set())
        entry_precio.bind('<Return>', lambda e: confirmar())
        win.bind('<Escape>', lambda e: win.destroy())

    def _actualizar_resumen_productos(self):
        n = len(self.items_seleccionados)
        if hasattr(self, 'lbl_resumen_prod'):
            self.lbl_resumen_prod.config(
                text=f"{n} producto(s) con cantidad ingresada",
                fg=self.COLOR_EXIS if n > 0 else '#555555',
            )

    # ------------------------------------------------------------------ #
    # PASO 3: CONFIRMAR Y GENERAR
    # ------------------------------------------------------------------ #

    def _mostrar_paso_3(self):
        """Muestra la pantalla de confirmación"""
        self._limpiar_contenido()
        self.paso_actual = 3
        self._actualizar_indicador_pasos()
        self.btn_atras.config(state='normal')
        self.btn_siguiente.pack_forget()
        self.btn_generar.pack(side='right')

        tk.Label(
            self.frame_contenido,
            text="Confirmá los datos de la PO",
            font=('Helvetica', 11, 'bold'),
            bg=self.COLOR_GRIS, fg=self.COLOR_HEADER,
        ).pack(anchor='w', pady=(5, 8))

        # ── Términos y fecha ──
        frame_terminos = tk.LabelFrame(
            self.frame_contenido, text="Condiciones",
            bg=self.COLOR_GRIS, font=('Helvetica', 9, 'bold'), padx=10, pady=8,
        )
        frame_terminos.pack(fill='x', pady=4)

        tk.Label(frame_terminos, text="Payment Terms:", bg=self.COLOR_GRIS,
                 font=('Helvetica', 9)).grid(row=0, column=0, sticky='w', padx=5, pady=4)
        ttk.Combobox(
            frame_terminos, textvariable=self.var_payment,
            values=self.lista_terminos_pago, width=22, font=('Helvetica', 9),
        ).grid(row=0, column=1, sticky='w', padx=5)

        tk.Label(frame_terminos, text="Terms of Sale:", bg=self.COLOR_GRIS,
                 font=('Helvetica', 9)).grid(row=0, column=2, sticky='w', padx=15, pady=4)
        ttk.Combobox(
            frame_terminos, textvariable=self.var_terms,
            values=self.lista_terminos_venta, width=22, font=('Helvetica', 9),
        ).grid(row=0, column=3, sticky='w', padx=5)

        tk.Label(frame_terminos, text="Fecha de la PO:", bg=self.COLOR_GRIS,
                 font=('Helvetica', 9)).grid(row=1, column=0, sticky='w', padx=5, pady=4)
        self.date_entry = DateEntry(
            frame_terminos,
            width=15, font=('Helvetica', 9),
            background=self.COLOR_HEADER, foreground='white',
            borderwidth=2, date_pattern='dd/mm/yyyy', locale='es_AR',
        )
        self.date_entry.set_date(self.fecha_po)
        self.date_entry.grid(row=1, column=1, sticky='w', padx=5)

        tk.Label(frame_terminos, text="(abre calendario para cambiar)",
                 bg=self.COLOR_GRIS, font=('Helvetica', 8, 'italic'),
                 fg='#757575').grid(row=1, column=2, sticky='w', padx=5)

        tk.Label(frame_terminos, text="Observaciones:", bg=self.COLOR_GRIS,
                 font=('Helvetica', 9)).grid(row=2, column=0, sticky='w', padx=5, pady=4)
        tk.Entry(frame_terminos, textvariable=self.var_obs,
                 width=60, font=('Helvetica', 9)).grid(row=2, column=1, columnspan=3,
                                                        sticky='w', padx=5)

        tk.Label(frame_terminos, text="Usuario:", bg=self.COLOR_GRIS,
                 font=('Helvetica', 9)).grid(row=3, column=0, sticky='w', padx=5, pady=4)
        tk.Entry(frame_terminos, textvariable=self.var_usuario,
                 width=22, font=('Helvetica', 9)).grid(row=3, column=1, sticky='w', padx=5)

        # ── Resumen de items ──
        frame_items = tk.LabelFrame(
            self.frame_contenido, text="Items de la PO",
            bg=self.COLOR_GRIS, font=('Helvetica', 9, 'bold'), padx=5, pady=5,
        )
        frame_items.pack(fill='both', expand=True, pady=4)

        cols = ('codigo', 'descripcion', 'sku', 'qty', 'precio', 'subtotal')
        tree_confirm = ttk.Treeview(frame_items, columns=cols, show='headings', height=10)
        tree_confirm.heading('codigo',      text='Código')
        tree_confirm.heading('descripcion', text='Descripción')
        tree_confirm.heading('sku',         text='SKU')
        tree_confirm.heading('qty',         text='QTY')
        tree_confirm.heading('precio',      text='U. Price')
        tree_confirm.heading('subtotal',    text='Subtotal')

        tree_confirm.column('codigo',      width=60,  anchor='center')
        tree_confirm.column('descripcion', width=320, anchor='w')
        tree_confirm.column('sku',         width=90,  anchor='center')
        tree_confirm.column('qty',         width=55,  anchor='center')
        tree_confirm.column('precio',      width=80,  anchor='e')
        tree_confirm.column('subtotal',    width=90,  anchor='e')

        scroll = ttk.Scrollbar(frame_items, orient='vertical', command=tree_confirm.yview)
        tree_confirm.configure(yscrollcommand=scroll.set)
        tree_confirm.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')

        # Poblar con los items seleccionados (usando precio editado por el operador)
        total_calculado = 0.0
        for id_pp, sel in self.items_seleccionados.items():
            row = self.df_productos[self.df_productos['id_ProductoProveedor'] == id_pp]
            if row.empty:
                continue
            row     = row.iloc[0]
            qty     = sel['qty']
            precio  = sel['precio']
            subtotal = qty * precio
            total_calculado += subtotal

            tree_confirm.insert('', 'end', values=(
                row.get('codigo_articulo', ''),
                row.get('descripcion_articulo', ''),
                row.get('sku', '—'),
                int(qty) if qty == int(qty) else qty,
                f"{precio:,.2f}",
                f"{subtotal:,.2f}",
            ))

        tk.Label(
            self.frame_contenido,
            text=f"TOTAL ESTIMADO:  U$S {total_calculado:,.2f}",
            font=('Helvetica', 11, 'bold'),
            bg=self.COLOR_GRIS, fg=self.COLOR_HEADER,
        ).pack(anchor='e', pady=5)

    # ------------------------------------------------------------------ #
    # NAVEGACIÓN
    # ------------------------------------------------------------------ #

    def _paso_siguiente(self):
        if self.paso_actual == 1:
            if not self.proveedor_sel:
                messagebox.showwarning("Atención", "Seleccioná un proveedor primero")
                return
            self._mostrar_paso_2()
        elif self.paso_actual == 2:
            if not self.items_seleccionados:
                messagebox.showwarning("Atención", "Ingresá la cantidad de al menos un producto")
                return
            self._mostrar_paso_3()

    def _paso_atras(self):
        if self.paso_actual == 2:
            self._mostrar_paso_1()
        elif self.paso_actual == 3:
            self._mostrar_paso_2()

    # ------------------------------------------------------------------ #
    # GENERACIÓN DE LA PO
    # ------------------------------------------------------------------ #

    def _generar_po(self):
        """Recopila los datos y llama al generador"""
        if not self.items_seleccionados:
            messagebox.showwarning("Atención", "No hay items para generar la PO")
            return

        self.fecha_po = self.date_entry.get_date()

        # Construir lista de items usando el precio editado por el operador
        items = []
        for id_pp, sel in self.items_seleccionados.items():
            row = self.df_productos[self.df_productos['id_ProductoProveedor'] == id_pp]
            if row.empty:
                continue
            row = row.iloc[0]
            items.append({
                'id_ProductoProveedor': id_pp,
                'codigo_articulo':       str(row.get('codigo_articulo', '')),
                'descripcion_articulo':  str(row.get('descripcion_articulo', '')),
                'descripcion_proveedor': str(row.get('proveedor_nombre_producto', '')),
                'sku':                   str(row.get('sku', '—')),
                'cantidad':              sel['qty'],
                'precio_unitario':       sel['precio'],   # ← precio editado por operador
                'moneda':                str(row.get('Moneda', 'USD')),
                'unidad':                str(row.get('unidad_compra', 'Unid.')),
                'proveedor_nrocatalogo': str(row.get('proveedor_nrocatalogo', '')),
            })

        self.btn_generar.config(state='disabled', text="Generando...")
        self.root.update()

        fecha_seleccionada = self.fecha_po

        def generar():
            try:
                resultado = self.gen.crear_po_completa(
                    id_proveedor  = self.proveedor_sel['id'],
                    items         = items,
                    payment_terms = self.var_payment.get(),
                    terms_of_sale = self.var_terms.get(),
                    observaciones = self.var_obs.get(),
                    usuario       = self.var_usuario.get(),
                    fecha         = fecha_seleccionada,
                )
                self.root.after(0, lambda: self._po_generada(resultado))
            except Exception as e:
                msg = str(e)
                self.root.after(0, lambda: self._error_generacion(msg))

        threading.Thread(target=generar, daemon=True).start()

    def _po_generada(self, resultado):
        """Muestra confirmación y abre el PDF automáticamente"""
        self.btn_generar.config(state='normal', text="✔  GENERAR PO")

        # Abrir el PDF automáticamente con el visor del sistema
        try:
            os.startfile(str(resultado['archivo_pdf']))
        except Exception:
            pass   # Si falla la apertura del PDF no interrumpimos el flujo

        msg = (
            f"PO generada exitosamente:\n\n"
            f"  Número:  {resultado['numero_po']}\n"
            f"  Total:   U$S {resultado['total']:,.2f}\n"
            f"  PDF:     {resultado['archivo_pdf'].name}\n\n"
            f"¿Desea emitir otra PO?"
        )
        respuesta = messagebox.askyesno("PO Generada", msg)

        if respuesta:
            self.proveedor_sel = None
            self.df_productos  = None
            self.items_seleccionados = {}
            self.var_payment.set('Anticipado')
            self.var_terms.set('FOB')
            self.var_obs.set('')
            self._mostrar_paso_1()
        else:
            self.root.destroy()

    def _error_generacion(self, mensaje):
        self.btn_generar.config(state='normal', text="✔  GENERAR PO")
        messagebox.showerror("Error al generar PO", mensaje)

    # ------------------------------------------------------------------ #
    # HELPERS UI
    # ------------------------------------------------------------------ #

    def _limpiar_contenido(self):
        for widget in self.frame_contenido.winfo_children():
            widget.destroy()

    def ejecutar(self):
        """Lanza el loop de tkinter (solo en modo standalone)"""
        if self._standalone:
            self.root.mainloop()
