# =====================================================
# main.py
# Interfaz Flet — CRUD de productos con 3 llaves foráneas
# =====================================================

import flet as ft

from excepciones_repositorio import ErrorRepositorio
from modelos import Producto
from repositorio import (
    RepositorioCategoriaMySQL,
    RepositorioProductoMySQL,
    RepositorioProveedorMySQL,
    RepositorioUsuarioMySQL,
)


def main(page: ft.Page):
    page.title = "📦 Inventario U4 — 3 Llaves Foráneas"
    page.bgcolor = ft.colors.BLUE_GREY_50
    page.padding = 20
    page.window.width = 1100
    page.window.height = 750
    page.scroll = ft.ScrollMode.AUTO

    lbl_estado = ft.Text("", size=14, color=ft.colors.GREEN_700)

    try:
        repo_cat = RepositorioCategoriaMySQL()
        repo_prov = RepositorioProveedorMySQL()
        repo_usr = RepositorioUsuarioMySQL()
        repo_prod = RepositorioProductoMySQL()
    except ErrorRepositorio as error:
        page.add(
            ft.Text("❌ No fue posible iniciar la aplicación", size=22, weight=ft.FontWeight.BOLD),
            ft.Text(str(error), color=ft.colors.RED_700),
            ft.Text("Revisa que MySQL esté encendido y que el puerto de configuracion.py sea correcto."),
        )
        return

    producto_editando = [None]

    campo_nombre = ft.TextField(label="Nombre del producto", expand=True)
    campo_precio = ft.TextField(
        label="Precio ($)",
        expand=True,
        keyboard_type=ft.KeyboardType.NUMBER,
    )
    dd_categoria = ft.Dropdown(label="Categoría", expand=True)
    dd_proveedor = ft.Dropdown(label="Proveedor", expand=True)
    dd_usuario = ft.Dropdown(label="Usuario", expand=True)

    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("ID")),
            ft.DataColumn(ft.Text("Nombre")),
            ft.DataColumn(ft.Text("Precio")),
            ft.DataColumn(ft.Text("Categoría")),
            ft.DataColumn(ft.Text("Proveedor")),
            ft.DataColumn(ft.Text("Usuario")),
            ft.DataColumn(ft.Text("Acciones")),
        ],
        rows=[],
    )

    def mostrar_error(error):
        lbl_estado.value = f"❌ {error}"
        lbl_estado.color = ft.colors.RED_700
        page.update()

    def cargar_dropdowns():
        try:
            dd_categoria.options = [
                ft.dropdown.Option(key=str(c.id_categoria), text=c.nombre)
                for c in repo_cat.leer_todos()
            ]
            dd_proveedor.options = [
                ft.dropdown.Option(key=str(p.id_proveedor), text=p.nombre)
                for p in repo_prov.leer_todos()
            ]
            dd_usuario.options = [
                ft.dropdown.Option(key=str(u.id_usuario), text=u.nombre)
                for u in repo_usr.leer_todos()
            ]
            page.update()
        except Exception as error:
            mostrar_error(error)

    def limpiar_formulario(mantener_mensaje=False):
        campo_nombre.value = ""
        campo_precio.value = ""
        dd_categoria.value = None
        dd_proveedor.value = None
        dd_usuario.value = None
        producto_editando[0] = None
        if not mantener_mensaje:
            lbl_estado.value = ""
        page.update()

    def cargar_para_editar(producto: Producto):
        producto_editando[0] = producto
        campo_nombre.value = producto.nombre
        campo_precio.value = str(producto.precio)
        dd_categoria.value = str(producto.id_categoria)
        dd_proveedor.value = str(producto.id_proveedor)
        dd_usuario.value = str(producto.id_usuario)
        lbl_estado.value = f"✏️ Editando: {producto.nombre}"
        lbl_estado.color = ft.colors.BLUE_700
        page.update()

    def actualizar_tabla():
        try:
            tabla.rows = []
            for producto in repo_prod.leer_todos():
                def editar(e, prod=producto):
                    cargar_para_editar(prod)

                def borrar(e, prod=producto):
                    try:
                        repo_prod.eliminar(prod.id_producto)
                        lbl_estado.value = f"🗑️ '{prod.nombre}' eliminado."
                        lbl_estado.color = ft.colors.ORANGE_700
                        actualizar_tabla()
                    except Exception as error:
                        mostrar_error(error)

                tabla.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(str(producto.id_producto))),
                            ft.DataCell(ft.Text(producto.nombre)),
                            ft.DataCell(ft.Text(f"${producto.precio:,.2f}")),
                            ft.DataCell(ft.Text(producto.nombre_categoria)),
                            ft.DataCell(ft.Text(producto.nombre_proveedor)),
                            ft.DataCell(ft.Text(producto.nombre_usuario)),
                            ft.DataCell(
                                ft.Row(
                                    [
                                        ft.IconButton(
                                            icon=ft.icons.EDIT,
                                            icon_color=ft.colors.BLUE,
                                            tooltip="Editar",
                                            on_click=editar,
                                        ),
                                        ft.IconButton(
                                            icon=ft.icons.DELETE,
                                            icon_color=ft.colors.RED,
                                            tooltip="Eliminar",
                                            on_click=borrar,
                                        ),
                                    ]
                                )
                            ),
                        ]
                    )
                )
            page.update()
        except Exception as error:
            mostrar_error(error)

    def guardar(e):
        nombre = (campo_nombre.value or "").strip()
        texto_precio = (campo_precio.value or "").strip().replace(",", ".")

        if not all([
            nombre,
            texto_precio,
            dd_categoria.value,
            dd_proveedor.value,
            dd_usuario.value,
        ]):
            mostrar_error("Todos los campos son obligatorios.")
            return

        try:
            precio = float(texto_precio)
            if precio <= 0:
                raise ValueError
        except ValueError:
            mostrar_error("El precio debe ser un número mayor que cero.")
            return

        try:
            if producto_editando[0] is None:
                producto = Producto(
                    nombre=nombre,
                    precio=precio,
                    id_categoria=int(dd_categoria.value),
                    id_proveedor=int(dd_proveedor.value),
                    id_usuario=int(dd_usuario.value),
                )
                repo_prod.crear(producto)
                mensaje = f"✅ '{producto.nombre}' guardado."
            else:
                producto = producto_editando[0]
                producto.nombre = nombre
                producto.precio = precio
                producto.id_categoria = int(dd_categoria.value)
                producto.id_proveedor = int(dd_proveedor.value)
                producto.id_usuario = int(dd_usuario.value)
                repo_prod.actualizar(producto)
                mensaje = f"✅ '{producto.nombre}' actualizado."

            lbl_estado.value = mensaje
            lbl_estado.color = ft.colors.GREEN_700
            limpiar_formulario(mantener_mensaje=True)
            actualizar_tabla()
        except Exception as error:
            mostrar_error(error)

    page.add(
        ft.Text(
            "📦 Inventario — 3 Llaves Foráneas",
            size=24,
            weight=ft.FontWeight.BOLD,
        ),
        ft.Container(
            content=ft.Column(
                [
                    ft.Row([campo_nombre, campo_precio]),
                    ft.Row([dd_categoria, dd_proveedor, dd_usuario]),
                    ft.Row(
                        [
                            ft.ElevatedButton("💾 Guardar", on_click=guardar),
                            ft.OutlinedButton(
                                "🔄 Limpiar",
                                on_click=lambda e: limpiar_formulario(),
                            ),
                        ]
                    ),
                    lbl_estado,
                ]
            ),
            padding=20,
            bgcolor=ft.colors.WHITE,
            border_radius=12,
            margin=ft.margin.only(bottom=16),
        ),
        ft.Container(
            content=ft.Row([tabla], scroll=ft.ScrollMode.AUTO),
            bgcolor=ft.colors.WHITE,
            border_radius=12,
            padding=10,
        ),
    )

    cargar_dropdowns()
    actualizar_tabla()


if __name__ == "__main__":
    ft.app(target=main)
