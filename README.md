# Gestión de Inventario — Proyecto Django Integrador

CRUD de productos con Class-Based Views, búsqueda dinámica, panel de
administración personalizado, autenticación y control de acceso basado
en grupos y permisos.

## Estructura

```
gestion_inventario/
├── gestion_inventario/
│   ├── settings.py
│   └── urls.py
├── inventario/
│   ├── models.py                # modelo Producto + permiso personalizado
│   ├── forms.py                  # ProductoForm (ModelForm) y ProductoBusquedaForm
│   ├── views.py                  # CRUD con CBV + búsqueda dinámica + permisos
│   ├── urls.py
│   ├── admin.py                  # ModelAdmin con fieldsets
│   ├── tests.py
│   ├── management/commands/cargar_datos_ejemplo.py
│   ├── migrations/
│   └── templates/inventario/
├── usuarios/
│   ├── views.py                  # registro, login, logout
│   ├── urls.py
│   └── templates/usuarios/
├── templates/base.html
├── manage.py
├── requirements.txt
└── .gitignore
```

## Instalación

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Migraciones

```bash
python manage.py migrate
```

## Superusuario

```bash
python manage.py createsuperuser
```

Para credenciales fijas de prueba (no usar en producción):

```bash
DJANGO_SUPERUSER_USERNAME=admin \
DJANGO_SUPERUSER_EMAIL=admin@example.com \
DJANGO_SUPERUSER_PASSWORD=admin12345 \
python manage.py createsuperuser --noinput
```

## Datos de ejemplo y grupo de permisos

```bash
python manage.py cargar_datos_ejemplo
```

Este comando:
- Crea 5 productos de ejemplo (algunos activos, algunos inactivos) para
  poder probar la búsqueda y los filtros sin cargar datos a mano.
- Crea el grupo **Supervisores** y le asigna el permiso personalizado
  `puede_eliminar_producto`.

## Ejecutar

```bash
python manage.py runserver
```

## URLs principales

| Ruta                          | Descripción                              | Acceso                          |
|--------------------------------|---------------------------------------------|------------------------------------|
| `/usuarios/registro/`          | Crear cuenta                                 | Público                            |
| `/usuarios/login/`             | Iniciar sesión                               | Público                            |
| `/usuarios/logout/`            | Cerrar sesión                                | Autenticado                        |
| `/productos/`                  | Listado + búsqueda dinámica                  | Autenticado                        |
| `/productos/<id>/`             | Detalle                                       | Autenticado                        |
| `/productos/nuevo/`            | Crear producto                                | Autenticado                        |
| `/productos/<id>/editar/`      | Editar producto                               | Autenticado                        |
| `/productos/<id>/eliminar/`    | Eliminar producto                             | Autenticado + permiso `puede_eliminar_producto` |
| `/admin/`                      | Panel de administración                       | Superusuario / staff               |

## Búsqueda dinámica

El listado de productos (`/productos/`) incluye un formulario GET con
tres campos opcionales que se combinan con AND:

- `nombre`: `icontains` sobre el nombre del producto.
- `sku`: `icontains` sobre el SKU.
- `estado`: filtra por `activo=True` o `activo=False`.

Ejemplos:

```
/productos/?nombre=teclado
/productos/?estado=inactivo
/productos/?nombre=mouse&estado=activo
```

## Control de acceso (grupos y permisos)

- Todas las vistas del CRUD requieren login (`LoginRequiredMixin`).
- Eliminar un producto requiere además el permiso
  `inventario.puede_eliminar_producto` (`PermissionRequiredMixin`).
  Sin este permiso, la vista responde `403 Forbidden`.
- El permiso se puede otorgar de dos formas:
  1. Agregando el usuario al grupo **Supervisores** (creado por
     `cargar_datos_ejemplo`), desde `/admin/auth/user/<id>/change/`.
  2. Asignando el permiso directamente al usuario desde el admin.
- El template del listado y el detalle ocultan el link "Eliminar" si
  el usuario no tiene el permiso (`{% if perms.inventario.puede_eliminar_producto %}`),
  aunque la protección real está en la vista, no en el template.

## Panel de administración

`Producto` está registrado con:
- `list_display`, `list_filter`, `search_fields` para navegación rápida.
- `fieldsets` que agrupan los campos en "Información general",
  "Inventario y precio" y "Auditoría".
- `readonly_fields` para las fechas de creación/actualización.

Los modelos `User` y `Group` de Django ya están disponibles en el
admin por defecto (`django.contrib.auth`), permitiendo gestionar
usuarios y asignar grupos/permisos sin código adicional.

## Pruebas

```bash
python manage.py test inventario
```

Cubren:
- Modelo (`__str__`).
- Validación del `ModelForm` (caso válido e inválido).
- Acceso a la lista sin/con autenticación.
- Búsqueda dinámica por nombre y por estado.
- Permisos en la eliminación (sin permiso → 403, con permiso → eliminado).
- Creación y edición de productos vía POST.

## Decisiones de diseño

- **Permiso personalizado en `Meta.permissions`** en lugar de reusar
  el `delete_producto` que Django genera automáticamente: así el
  permiso de borrado queda desacoplado del permiso genérico de Django,
  permitiendo otorgarlo a roles que no necesariamente tienen otros
  permisos de modelo.
- **Form de búsqueda separado del `ModelForm` de edición**
  (`ProductoBusquedaForm` vs `ProductoForm`): son formularios con
  propósitos distintos (filtrar vs persistir), y todos los campos de
  búsqueda son opcionales (`required=False`), algo que no tendría
  sentido en el formulario de creación/edición.
- **Filtros encadenados sobre el queryset** en `get_queryset()` en
  lugar de una vista basada en función: mantiene el listado como
  `ListView` estándar (con paginación incluida) mientras agrega
  filtrado dinámico vía `request.GET`.
- **Comando de management para datos de ejemplo** en lugar de un
  fixture JSON cargado con `loaddata`: permite además crear el grupo
  y asignar el permiso en el mismo paso, algo que un fixture de datos
  puro no resuelve igual de simple.

## Reproducir en otra máquina

```bash
git clone <url-del-repo>
cd gestion_inventario
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py cargar_datos_ejemplo
python manage.py runserver
```

Abrir `http://127.0.0.1:8000/productos/`, iniciar sesión con el
superusuario, y probar la búsqueda, el CRUD y el control de permisos
agregando un usuario nuevo al grupo Supervisores desde `/admin/`.
