# ControlMidas - Gestión de Inventario de Alimentos

Aplicación de escritorio para el control de vencimiento de alimentos, diseñada para reducir el desperdicio en el hogar mediante alertas visuales por fechas de caducidad.

## 🚀 Características
* **CRUD Completo**: Registro, lectura, edición in-situ y eliminación de alimentos.
* **Filtros Dinámicos**: Búsqueda por texto en tiempo real y filtrado combinado por categoría y ubicación (Nevera, Congelador, Despensa).
* **Gestión de Fechas Adaptada**: Formato de entrada intuitivo (`DD-MM-YYYY`) almacenado internamente en ISO (`YYYY-MM-DD`) para ordenación cronológica precisa.
* **Alertas Visuales**: Indicadores de estado por colores (Vencido, Urgente <= 3 días, Normal).

## 🛠️ Tecnologías utilizadas
* **Lenguaje**: Python 3
* **Interfaz Gráfica**: CustomTkinter
* **Base de Datos**: SQLite3