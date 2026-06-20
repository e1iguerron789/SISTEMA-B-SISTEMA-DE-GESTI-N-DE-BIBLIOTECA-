from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'clave_academica_fase1_biblioteca'

# ==========================================
# DATOS ENRIQUECIDOS (MOCK DATA)
# ==========================================
MOCK_AREAS = [
    {"id": 1, "nombre": "Ingeniería de Software", "icono": "bi-code-square", "cantidad": 45},
    {"id": 2, "nombre": "Ciberseguridad", "icono": "bi-shield-lock", "cantidad": 32},
    {"id": 3, "nombre": "Bases de Datos", "icono": "bi-database", "cantidad": 28}
]

MOCK_LIBROS = [
    {"id": 101, "area_id": 1, "titulo": "Clean Architecture", "autor": "Robert C. Martin", "isbn": "9780132350884", "edicion": "1ra", "estado": "Disponible", "foto": "https://covers.openlibrary.org/b/isbn/9780132350884-M.jpg"},
    {"id": 102, "area_id": 1, "titulo": "Design Patterns", "autor": "Gang of Four", "isbn": "9780201633610", "edicion": "1ra", "estado": "Prestado", "foto": "https://covers.openlibrary.org/b/isbn/9780201633610-M.jpg"},
    {"id": 103, "area_id": 2, "titulo": "The Web Application Hacker's Handbook", "autor": "Dafydd Stuttard", "isbn": "9781118026472", "edicion": "2da", "estado": "Disponible", "foto": "https://covers.openlibrary.org/b/isbn/9781118026472-M.jpg"}
]

# Préstamos unificados. El sistema los filtra por su "estado".
MOCK_PRESTAMOS = [
    {"alumno": "Mathias Vera", "matricula": "ALU-903", "libro": "Clean Architecture", "fecha_prestamo": "2026-06-15", "fecha_limite": "2026-06-29", "estado": "Activo"},
    {"alumno": "Elizabeth Guerrón", "matricula": "ALU-901", "libro": "Design Patterns", "fecha_prestamo": "2026-05-20", "fecha_limite": "2026-06-05", "dias_retraso": 14, "deuda": 3.50, "estado": "Mora"},
    {"alumno": "Jean Luc Morales", "matricula": "ALU-902", "libro": "The Web Application Hacker's Handbook", "fecha_prestamo": "2026-05-10", "fecha_limite": "2026-05-24", "dias_retraso": 26, "deuda": 6.50, "estado": "Mora"}
]

# ==========================================
# RUTAS DE ACCESO (PÚBLICAS)
# ==========================================
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        session['admin_logeado'] = True
        return redirect(url_for('areas'))
    return render_template('login.html')

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        flash("Usuario registrado exitosamente. Por favor, inicie sesión.", "success")
        return redirect(url_for('login'))
    return render_template('registro.html')

@app.route('/recuperar', methods=['GET', 'POST'])
def recuperar():
    if request.method == 'POST':
        flash("Se han enviado las instrucciones de recuperación a su correo institucional.", "info")
        return redirect(url_for('login'))
    return render_template('recuperar.html')

# ==========================================
# RUTAS DEL SISTEMA (PRIVADAS)
# ==========================================
@app.route('/areas', defaults={'area_id': 0})
@app.route('/areas/<int:area_id>')
def areas(area_id):
    if 'admin_logeado' not in session: return redirect(url_for('login'))
    libros_mostrar = MOCK_LIBROS if area_id == 0 else [l for l in MOCK_LIBROS if l['area_id'] == area_id]
    area_actual = "Todos los Libros" if area_id == 0 else next((a['nombre'] for a in MOCK_AREAS if a['id'] == area_id), "Desconocida")
    return render_template('areas.html', areas=MOCK_AREAS, libros=libros_mostrar, area_actual=area_actual)

@app.route('/libros/nuevo', methods=['GET', 'POST'])
def nuevo_libro():
    if 'admin_logeado' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        flash("Libro ingresado al catálogo correctamente.", "success")
        return redirect(url_for('areas'))
    return render_template('nuevo_libro.html', areas=MOCK_AREAS)

@app.route('/prestamos', methods=['GET', 'POST'])
def prestamos():
    if 'admin_logeado' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        flash("Préstamo autorizado y registrado en el sistema.", "success")
        return redirect(url_for('prestamos'))
        
    libros_disponibles = [l for l in MOCK_LIBROS if l['estado'] == 'Disponible']
    prestamos_activos = [p for p in MOCK_PRESTAMOS if p['estado'] == 'Activo']
    return render_template('prestamos.html', prestamos=prestamos_activos, disponibles=libros_disponibles)

@app.route('/mora')
def mora():
    if 'admin_logeado' not in session: return redirect(url_for('login'))
    prestamos_mora = [p for p in MOCK_PRESTAMOS if p['estado'] == 'Mora']
    return render_template('mora.html', morosos=prestamos_mora)

@app.route('/perfil', methods=['GET', 'POST'])
def perfil():
    if 'admin_logeado' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        flash("Datos del perfil actualizados correctamente.", "success")
        return redirect(url_for('perfil'))
        
    admin_info = {"nombre": "Admin Biblioteca", "rol": "Jefe de Inventario", "email": "admin@educonnect.edu", "telefono": "+593 99 123 4567"}
    return render_template('perfil.html', admin=admin_info)

@app.route('/logout')
def logout():
    session.pop('admin_logeado', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(port=5001, debug=True)