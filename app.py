from flask import Flask, render_template, request, redirect, session, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import uuid
import threading
import time
from werkzeug.utils import secure_filename

# ReportLab Components
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

app = Flask(__name__)

# CONFIGURACIÓN
app.config['SECRET_KEY'] = 'girasav2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

def guardar_imagen(archivo):
    if archivo and archivo.filename:
        nombre = f"{uuid.uuid4().hex}_{secure_filename(archivo.filename)}"
        archivo.save(os.path.join("static/uploads", nombre))
        return nombre
    return ""

# ==========================
# MODELOS DE BASE DE DATOS
# ==========================
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    admin = db.Column(db.Boolean, default=False)

class Informe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    usuario = db.relationship('Usuario', backref='informes')
    
    proyecto = db.Column(db.String(200))
    supervisor = db.Column(db.String(200))
    clima = db.Column(db.String(100))
    fecha = db.Column(db.DateTime, default=datetime.now)
    
    director_obra = db.Column(db.String(200))
    supervisor_1 = db.Column(db.String(200))
    supervisor_2 = db.Column(db.String(200))
    supervisor_calidad = db.Column(db.String(200))
    supervisor_seguridad = db.Column(db.String(200))
    
    ayudantes_plomeria = db.Column(db.Integer, default=0)
    plomeros = db.Column(db.Integer, default=0)
    contratista_gas = db.Column(db.Integer, default=0)
    contratista_incendios = db.Column(db.Integer, default=0)
    contratista_plomeria = db.Column(db.Integer, default=0)
    tecnico_pasante = db.Column(db.Integer, default=0)
    contra_incendio = db.Column(db.Integer, default=0)
    
    areas = db.Column(db.Text)
    descripcion = db.Column(db.Text)
    imprevistos = db.Column(db.Text)
    
    foto = db.Column(db.String(255))
    desc_foto1 = db.Column(db.String(255))
    foto2 = db.Column(db.String(255))
    desc_foto2 = db.Column(db.String(255))
    foto3 = db.Column(db.String(255))
    desc_foto3 = db.Column(db.String(255))
    foto4 = db.Column(db.String(255))
    desc_foto4 = db.Column(db.String(255))
    foto5 = db.Column(db.String(255))
    desc_foto5 = db.Column(db.String(255))
    
    cambios_trabajos_nuevos = db.Column(db.Text)
    estatus_ejecucion = db.Column(db.String(50))
    estatus_financiero = db.Column(db.String(50))
    estatus_pago = db.Column(db.String(50))
    
    cambio_foto1 = db.Column(db.String(255))
    cambio_foto2 = db.Column(db.String(255))
    cambio_foto3 = db.Column(db.String(255))

class PersonalDetalle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    informe_id = db.Column(db.Integer, db.ForeignKey('informe.id', ondelete='CASCADE'))
    informe = db.relationship('Informe', backref=db.backref('personal_dinamico', cascade='all, delete-orphan'))
    tipo_personal = db.Column(db.String(100)) 
    nombre_personal = db.Column(db.String(200))
    foto_identificacion = db.Column(db.String(255))
    hora = db.Column(db.String(50))  # Aquí guardamos la cantidad de horas trabajadas

# ==========================
# RUTAS DE PROCESAMIENTO
# ==========================
@app.route("/guardar", methods=["POST"])
def guardar():
    if "usuario_id" not in session:
        return redirect("/")

    foto1 = guardar_imagen(request.files.get("foto"))
    foto2 = guardar_imagen(request.files.get("foto2"))
    foto3 = guardar_imagen(request.files.get("foto3"))
    foto4 = guardar_imagen(request.files.get("foto4"))
    foto5 = guardar_imagen(request.files.get("foto5"))
    
    cambio_f1 = guardar_imagen(request.files.get("cambio_foto1"))
    cambio_f2 = guardar_imagen(request.files.get("cambio_foto2"))
    cambio_f3 = guardar_imagen(request.files.get("cambio_foto3"))

    informe = Informe(
        usuario_id=session["usuario_id"],
        proyecto=request.form.get("proyecto"),
        supervisor=request.form.get("supervisor"),
        clima=request.form.get("clima"),
        
        director_obra=request.form.get("director_obra"),
        supervisor_1=request.form.get("supervisor_1"),
        supervisor_2=request.form.get("supervisor_2"),
        supervisor_calidad=request.form.get("supervisor_calidad"),
        supervisor_seguridad=request.form.get("supervisor_seguridad"),
        
        ayudantes_plomeria=int(request.form.get("ayudantes") or 0),
        plomeros=int(request.form.get("plomeros") or 0),
        contratista_gas=int(request.form.get("gas") or 0),
        contratista_incendios=int(request.form.get("incendios") or 0),
        contratista_plomeria=int(request.form.get("plomeria") or 0),
        tecnico_pasante=int(request.form.get("tecnico_pasante") or 0),
        contra_incendio=int(request.form.get("contra_incendio") or 0),
        
        areas=request.form.get("areas"),
        descripcion=request.form.get("descripcion"),
        imprevistos=request.form.get("imprevistos"),
        
        foto=foto1, foto2=foto2, foto3=foto3, foto4=foto4, foto5=foto5,
        desc_foto1=request.form.get("desc_foto1"),
        desc_foto2=request.form.get("desc_foto2"),
        desc_foto3=request.form.get("desc_foto3"),
        desc_foto4=request.form.get("desc_foto4"),
        desc_foto5=request.form.get("desc_foto5"),
        
        cambios_trabajos_nuevos=request.form.get("cambios_trabajos_nuevos"),
        estatus_ejecucion=request.form.get("estatus_ejecucion"),
        estatus_financiero=request.form.get("estatus_financiero"),
        estatus_pago=request.form.get("estatus_pago"),
        cambio_foto1=cambio_f1, cambio_foto2=cambio_f2, cambio_foto3=cambio_f3
    )
    db.session.add(informe)
    db.session.flush()

    tipos_personal = ['ayudantes', 'plomeros', 'gas', 'incendios', 'plomeria', 'tecnico_pasante', 'contra_incendio']
    mapeo_nombres = {
        'ayudantes': 'Ayudante Plomería', 'plomeros': 'Plomero', 'gas': 'Contratista Gas',
        'incendios': 'Contratista Incendios', 'plomeria': 'Contratista Plomería',
        'tecnico_pasante': 'Técnico Pasante', 'contra_incendio': 'Contra Incendio'
    }
    
    for tipo in tipos_personal:
        cantidad = int(request.form.get(tipo) or 0)
        for i in range(1, cantidad + 1):
            nombre_input = request.form.get(f"nombre_{tipo}_{i}")
            foto_input = request.files.get(f"foto_{tipo}_{i}")
            hora_input = request.form.get(f"hora_{tipo}_{i}") 
            if nombre_input:
                foto_guardada = guardar_imagen(foto_input)
                detalle = PersonalDetalle(
                    informe_id=informe.id,
                    tipo_personal=mapeo_nombres[tipo],
                    nombre_personal=nombre_input,
                    foto_identificacion=foto_guardada,
                    hora=hora_input or "0"  # Guarda el número de horas
                )
                db.session.add(detalle)

    db.session.commit()
    flash("Bitácora guardada correctamente")
    return redirect("/inicio")

# ==========================
# CONTROL DE FLUJO PDF
# ==========================
def construir_pdf(id, tipo_reporte):
    informe = Informe.query.get_or_404(id)
    PDF_FOLDER = "static/pdf"
    if not os.path.exists(PDF_FOLDER): os.makedirs(PDF_FOLDER)

    ruta_pdf = os.path.join(PDF_FOLDER, f"reporte_{tipo_reporte}_{id}_{uuid.uuid4().hex}.pdf")
    doc = SimpleDocTemplate(ruta_pdf, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Small', parent=styles['Normal'], fontSize=8, leading=10))
    styles.add(ParagraphStyle(name='BoldNormal', parent=styles['Normal'], fontName='Helvetica-Bold'))
    story = []

    if os.path.exists("static/logo.png"):
        story.append(Image("static/logo.png", width=120, height=50))
        story.append(Spacer(1, 10))

    titulo_pdf = f"BITÁCORA DIARIA - REPORTE {'INTERNO' if tipo_reporte == 'interno' else 'CLIENTE'}"
    story.append(Paragraph(titulo_pdf, styles['Title']))
    story.append(Spacer(1, 12))

    # ENCABEZADO: Mostrar Supervisor General
    data_general = [
        [Paragraph("<b>Proyecto:</b>", styles['Normal']), informe.proyecto, Paragraph("<b>Supervisor General:</b>", styles['Normal']), informe.supervisor],
        [Paragraph("<b>Director Obra:</b>", styles['Normal']), informe.director_obra or "N/A", Paragraph("<b>Sup. 1:</b>", styles['Normal']), informe.supervisor_1 or "N/A"],
        [Paragraph("<b>Sup. 2:</b>", styles['Normal']), informe.supervisor_2 or "N/A", Paragraph("<b>Sup. Calidad:</b>", styles['Normal']), informe.supervisor_calidad or "N/A"],
        [Paragraph("<b>Sup. Seguridad:</b>", styles['Normal']), informe.supervisor_seguridad or "N/A", Paragraph("<b>Fecha:</b>", styles['Normal']), informe.fecha.strftime('%d/%m/%Y')],
        [Paragraph("<b>Clima:</b>", styles['Normal']), informe.clima, "", ""]
    ]
    t_gen = Table(data_general, colWidths=[100, 150, 100, 150])
    t_gen.setStyle(TableStyle([('GRID', (0,0), (-1,-1), 0.5, colors.grey), ('VALIGN', (0,0), (-1,-1), 'MIDDLE')]))
    story.append(t_gen)
    story.append(Spacer(1, 15))

    if tipo_reporte == "interno":
        story.append(Paragraph("Resumen de Personal", styles['Heading2']))
        data_personal = [
            ["Ayud. Plom.", "Plomeros", "Cont. Gas", "Cont. Incend.", "Cont. Plom.", "Téc. Pas.", "C. Incendio"],
            [informe.ayudantes_plomeria, informe.plomeros, informe.contratista_gas, informe.contratista_incendios, informe.contratista_plomeria, informe.tecnico_pasante, informe.contra_incendio]
        ]
        t_pers = Table(data_personal, colWidths=[72]*7)
        t_pers.setStyle(TableStyle([('GRID', (0,0), (-1,-1), 0.5, colors.black), ('ALIGN', (0,0), (-1,-1), 'CENTER'), ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'), ('FONTSIZE', (0,0), (-1,-1), 9)]))
        story.append(t_pers)
        story.append(Spacer(1, 15))

        if informe.personal_dinamico:
            story.append(Paragraph("Fichas Técnicas de Personal Activo", styles['Heading3']))
            for p in informe.personal_dinamico:
                # REPORTE: Indica las horas trabajadas acumuladas de forma clara
                p_desc = f"<b>{p.tipo_personal}:</b> {p.nombre_personal} | <b>Hrs. Trabajadas:</b> {p.hora}"
                story.append(Paragraph(p_desc, styles['Normal']))
                if p.foto_identificacion and os.path.exists(os.path.join("static/uploads", p.foto_identificacion)):
                    story.append(Spacer(1, 4))
                    story.append(Image(os.path.join("static/uploads", p.foto_identificacion), width=80, height=80))
                story.append(Spacer(1, 8))

    for titulo, contenido in [("Áreas de Trabajo", informe.areas), ("Sistema Ejecutado (Descripción)", informe.descripcion), ("Imprevistos", informe.imprevistos)]:
        story.append(Paragraph(titulo, styles['Heading2']))
        story.append(Paragraph(contenido or "Sin registros.", styles['Normal']))
        story.append(Spacer(1, 12))

    story.append(Paragraph("Adicional / Cambios / Trabajos Nuevos", styles['Heading2']))
    story.append(Paragraph(informe.cambios_trabajos_nuevos or "Sin novedades.", styles['Normal']))
    story.append(Spacer(1, 8))
    
    data_estatus = [
        [Paragraph("<b>Estatus Ejecución:</b>", styles['Normal']), informe.estatus_ejecucion or "N/A"],
        [Paragraph("<b>Estatus Financiero:</b>", styles['Normal']), informe.estatus_financiero or "N/A"],
        [Paragraph("<b>Estado de Pago:</b>", styles['Normal']), informe.estatus_pago or "N/A"]
    ]
    t_est = Table(data_estatus, colWidths=[150, 200])
    t_est.setStyle(TableStyle([('LINEBELOW', (0,0), (-1,-1), 0.5, colors.lightgrey), ('PADDING', (0,0), (-1,-1), 4)]))
    story.append(t_est)
    story.append(Spacer(1, 15))

    fotos_cambios = [informe.cambio_foto1, informe.cambio_foto2, informe.cambio_foto3]
    for archivo in fotos_cambios:
        if archivo and os.path.exists(os.path.join("static/uploads", archivo)):
            story.append(Image(os.path.join("static/uploads", archivo), width=180, height=135))
            story.append(Spacer(1, 10))

    story.append(PageBreak())
    story.append(Paragraph("Registro Fotográfico del Proyecto", styles['Title']))
    story.append(Spacer(1, 10))

    fotos_principales = [
        (informe.foto, informe.desc_foto1), (informe.foto2, informe.desc_foto2),
        (informe.foto3, informe.desc_foto3), (informe.foto4, informe.desc_foto4),
        (informe.foto5, informe.desc_foto5)
    ]
    for archivo, desc in fotos_principales:
        if archivo and os.path.exists(os.path.join("static/uploads", archivo)):
            story.append(Image(os.path.join("static/uploads", archivo), width=240, height=180))
            if desc:
                story.append(Spacer(1, 4))
                story.append(Paragraph(desc, styles['Small']))
            story.append(Spacer(1, 15))

    story.append(Spacer(1, 40))
    story.append(Paragraph("________________________________________", styles['Normal']))
    story.append(Paragraph(f"Ing. {informe.usuario.nombre}", styles['BoldNormal']))
    story.append(Paragraph("Firma Responsable Autorizado", styles['Normal']))

    doc.build(story)
    
    def borrar_luego(path):
        time.sleep(20)
        if os.path.exists(path): os.remove(path)
    threading.Thread(target=borrar_luego, args=(ruta_pdf,), daemon=True).start()
    return ruta_pdf

# ==========================
# RUTAS DE AUTENTICACIÓN Y MENÚ
# ==========================
@app.route("/pdf/interno/<int:id>")
def pdf_interno(id):
    informe = Informe.query.get_or_404(id)
    if not session.get("admin") and informe.usuario_id != session["usuario_id"]: return redirect("/inicio")
    archivo = construir_pdf(id, "interno")
    return send_file(archivo, as_attachment=True, download_name=f"REPORTE_INTERNO_{id}.pdf")

@app.route("/pdf/externo/<int:id>")
def pdf_externo(id):
    informe = Informe.query.get_or_404(id)
    if not session.get("admin") and informe.usuario_id != session["usuario_id"]: return redirect("/inicio")
    archivo = construir_pdf(id, "externo")
    return send_file(archivo, as_attachment=True, download_name=f"REPORTE_CLIENTE_{id}.pdf")

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nombre = request.form["nombre"]
        password = request.form["password"]
        usuario = Usuario.query.filter_by(nombre=nombre).first()
        if usuario and check_password_hash(usuario.password, password):
            session["usuario_id"] = usuario.id
            session["nombre"] = usuario.nombre
            session["admin"] = usuario.admin
            return redirect("/inicio")
        flash("Usuario o contraseña incorrectos")
    return render_template("login.html")

@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form["nombre"]
        password = generate_password_hash(request.form["password"])
        existe = Usuario.query.filter_by(nombre=nombre).first()
        if existe:
            flash("Ese usuario ya existe")
            return redirect("/registro")
        nuevo_usuario = Usuario(nombre=nombre, password=password)
        db.session.add(nuevo_usuario)
        db.session.commit()
        flash("Usuario creado correctamente")
        return redirect("/")
    return render_template("register.html")

@app.route("/inicio")
def inicio():
    if "usuario_id" not in session: return redirect("/")
    if session.get("admin"):
        informes = Informe.query.order_by(Informe.fecha.desc()).all()
    else:
        informes = Informe.query.filter_by(usuario_id=session["usuario_id"]).order_by(Informe.fecha.desc()).all()
    return render_template("index.html", informes=informes, admin=session.get("admin"), nombre=session.get("nombre"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/borrar/<int:id>", methods=["POST", "GET"])
def borrar(id):
    if not session.get("admin"): return redirect("/inicio")
    informe = Informe.query.get_or_404(id)
    db.session.delete(informe)
    db.session.commit()
    return redirect("/inicio")

if __name__ == "__main__":
    if not os.path.exists("static/uploads"): os.makedirs("static/uploads")
    with app.app_context():
        db.create_all()
        if not Usuario.query.filter_by(nombre="admin").first():
            db.session.add(Usuario(nombre="admin", password=generate_password_hash("egirasav"), admin=True))
            db.session.commit()
    app.run(debug=True)