# Calculadora Web

Una calculadora web completa en un solo archivo HTML, sin dependencias externas.

## Características

- **Operaciones básicas:** suma, resta, multiplicación, división y módulo (%), con operaciones encadenadas (ej: `5 + 3 × 2` se resuelve paso a paso).
- **Funciones extra:** borrar (⌫), limpiar todo (C), cambio de signo (±), decimales y porcentaje.
- **Soporte de teclado físico:** números, operadores, `Enter` para el resultado, `Backspace` para borrar y `Escape` para limpiar.
- **Historial de operaciones:** cada cálculo queda guardado en un panel lateral; al hacer clic en un resultado se puede reutilizar como número actual. Incluye botón para limpiar el historial.
- **Manejo de errores:** la división por cero o los resultados inválidos muestran "Error" en lugar de romperse.
- **Precisión numérica:** corrige los típicos errores de punto flotante (ej: `0.1 + 0.2` da `0.3`, no `0.30000000000000004`).
- **Diseño oscuro y responsive:** se ve bien tanto en escritorio como en dispositivos móviles.

## Cómo usarla

### Opción 1: abrir el archivo directamente

Abrí `index.html` en cualquier navegador moderno.

### Opción 2: con un servidor local

Desde la carpeta del proyecto:

```bash
python3 -m http.server 8000
```

Y luego entrá a <http://localhost:8000>.

## Atajos de teclado

| Tecla | Acción |
|-------|--------|
| `0` – `9` | Ingresar dígitos |
| `+` `-` `*` `/` `%` | Operadores |
| `.` | Punto decimal |
| `Enter` | Calcular resultado |
| `Backspace` | Borrar último dígito |
| `Escape` | Limpiar todo |

## Estructura del proyecto

```
.
└── index.html   # HTML, CSS y JavaScript de la calculadora
```

## Licencia

Uso libre para fines personales y educativos.
