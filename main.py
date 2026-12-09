from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import SessionLocal, Usuario, Vehiculo, Checklist

app = FastAPI(title="SIPAMOTOR'S AGENCY PRO")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.on_event("startup")
def startup_event():
    db = SessionLocal()
    if not db.query(Usuario).first():
        db.add(Usuario(nombre_completo="Administrador General", especialidad="Jefe de Taller", username="admin", password="123", rol="admin"))
        db.add(Usuario(nombre_completo="Eduardo Hernández", especialidad="Mecánica General y Diagnóstico", username="EDUARDO", password="123", rol="tecnico"))
        db.commit()
    db.close()

@app.get("/", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(Usuario).filter(Usuario.username == username, Usuario.password == password).first()
    if not user:
        return templates.TemplateResponse(request=request, name="login.html", context={"error": "Usuario o contraseña incorrectos"})
    
    response = RedirectResponse(url="/admin-panel" if user.rol == "admin" else "/mi-taller", status_code=303)
    response.set_cookie(key="user_id", value=str(user.id))
    return response

@app.get("/logout")
def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("user_id")
    return response

@app.get("/admin-panel", response_class=HTMLResponse)
def admin_panel(request: Request, db: Session = Depends(get_db)):
    user_id = request.cookies.get("user_id")
    if not user_id or not user_id.isdigit():
        return RedirectResponse(url="/", status_code=303)
    user = db.query(Usuario).filter(Usuario.id == int(user_id), Usuario.rol == "admin").first()
    if not user:
        return RedirectResponse(url="/", status_code=303)
    
    vehiculos = db.query(Vehiculo).order_by(Vehiculo.id.desc()).all()
    tecnicos = db.query(Usuario).filter(Usuario.rol == "tecnico").all()
    return templates.TemplateResponse(request=request, name="admin.html", context={"vehiculos": vehiculos, "tecnicos": tecnicos, "base_url": str(request.base_url)})

@app.post("/crear-tecnico")
def crear_tecnico(nombre_completo: str = Form(...), especialidad: str = Form(...), 
                  username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    existe = db.query(Usuario).filter(Usuario.username == username).first()
    if not existe:
        nuevo_tec = Usuario(nombre_completo=nombre_completo, especialidad=especialidad, username=username, password=password, rol="tecnico")
        db.add(nuevo_tec)
        db.commit()
    return RedirectResponse(url="/admin-panel", status_code=303)

@app.post("/crear-orden")
def crear_orden(modelo: str = Form(...), placas: str = Form(...), kilometraje: str = Form(...),
                cliente: str = Form(...), falla: str = Form(...), tecnico_id: int = Form(...), db: Session = Depends(get_db)):
    nuevo_auto = Vehiculo(modelo=modelo, placas=placas, kilometraje=kilometraje, cliente=cliente, falla_reportada=falla, tecnico_id=tecnico_id)
    db.add(nuevo_auto)
    db.commit()
    db.refresh(nuevo_auto)
    
    db.add(Checklist(vehiculo_id=nuevo_auto.id))
    db.commit()
    return RedirectResponse(url="/admin-panel", status_code=303)

@app.post("/resolver-autorizacion/{vehiculo_id}")
def resolver_autorizacion(vehiculo_id: int, decision: str = Form(...), db: Session = Depends(get_db)):
    check = db.query(Checklist).filter(Checklist.vehiculo_id == vehiculo_id).first()
    if check:
        check.estado_autorizacion = decision
        db.commit()
    return RedirectResponse(url="/admin-panel", status_code=303)

@app.get("/mi-taller", response_class=HTMLResponse)
def panel_tecnico(request: Request, db: Session = Depends(get_db)):
    user_id = request.cookies.get("user_id")
    if not user_id or not user_id.isdigit():
        return RedirectResponse(url="/", status_code=303)
    user = db.query(Usuario).filter(Usuario.id == int(user_id)).first()
    if not user:
        return RedirectResponse(url="/", status_code=303)
    
    vehiculos = db.query(Vehiculo).filter(Vehiculo.tecnico_id == user.id, Vehiculo.estatus != "Finalizado").all()
    return templates.TemplateResponse(request=request, name="tecnico.html", context={"vehiculos": vehiculos, "tecnico": user})

@app.post("/guardar-checklist/{vehiculo_id}")
def guardar_checklist(
    vehiculo_id: int,
    estatus: str = Form(...),
    carroceria_golpes: str = Form("Pendiente"), cristales_espejos: str = Form("Pendiente"),
    luces_exteriores: str = Form("Pendiente"), limpiaparabrisas: str = Form("Pendiente"),
    testigos_tablero: str = Form("Pendiente"), aceite_motor: str = Form("Pendiente"),
    liquido_anticongelante: str = Form("Pendiente"), liquido_frenos: str = Form("Pendiente"),
    aceite_direccion_transmision: str = Form("Pendiente"), bandas_mangueras: str = Form("Pendiente"),
    balatas_delanteras_traseras: str = Form("Pendiente"), discos_rotores: str = Form("Pendiente"),
    amortiguadores_bases: str = Form("Pendiente"), rotulas_terminales: str = Form("Pendiente"),
    desgaste_presion_llantas: str = Form("Pendiente"), bateria_voltaje: str = Form("Pendiente"),
    alternador_carga: str = Form("Pendiente"), sistema_escape: str = Form("Pendiente"),
    aire_acondicionado: str = Form("Pendiente"), escaneo_obd2: str = Form("Pendiente"),
    diagnostico_encontrado: str = Form(""), reparacion_realizada: str = Form(""),
    solicitud_extra: str = Form(""),
    db: Session = Depends(get_db)
):
    auto = db.query(Vehiculo).filter(Vehiculo.id == vehiculo_id).first()
    auto.estatus = estatus

    check = db.query(Checklist).filter(Checklist.vehiculo_id == vehiculo_id).first()
    check.carroceria_golpes = carroceria_golpes
    check.cristales_espejos = cristales_espejos
    check.luces_exteriores = luces_exteriores
    check.limpiaparabrisas = limpiaparabrisas
    check.testigos_tablero = testigos_tablero
    check.aceite_motor = aceite_motor
    check.liquido_anticongelante = liquido_anticongelante
    check.liquido_frenos = liquido_frenos
    check.aceite_direccion_transmision = aceite_direccion_transmision
    check.bandas_mangueras = bandas_mangueras
    check.balatas_delanteras_traseras = balatas_delanteras_traseras
    check.discos_rotores = discos_rotores
    check.amortiguadores_bases = amortiguadores_bases
    check.rotulas_terminales = rotulas_terminales
    check.desgaste_presion_llantas = desgaste_presion_llantas
    check.bateria_voltaje = bateria_voltaje
    check.alternador_carga = alternador_carga
    check.sistema_escape = sistema_escape
    check.aire_acondicionado = aire_acondicionado
    check.escaneo_obd2 = escaneo_obd2
    check.diagnostico_encontrado = diagnostico_encontrado
    check.reparacion_realizada = reparacion_realizada

    texto_limpio = solicitud_extra.strip()
    if texto_limpio != check.solicitud_extra:
        check.solicitud_extra = texto_limpio
        check.estado_autorizacion = "Pendiente de Autorización" if texto_limpio else "Sin Solicitud"
    
    db.commit()
    return RedirectResponse(url="/mi-taller", status_code=303)
