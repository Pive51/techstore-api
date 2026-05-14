import os
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import create_engine
import pandas as pd
from jose import jwt
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Cargamos las variables del archivo .env
load_dotenv()

# --- CONFIGURACIÓN ---
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
DB_URL = os.getenv("DB_URL")

engine = create_engine(DB_URL)
app = FastAPI(title="TechStore API")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# --- FUNCIONES DE SEGURIDAD ---
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# --- ENDPOINTS ---

# Login para obtener el Token
@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # Usuario de prueba (Luego puedes usar una tabla de usuarios)
    if form_data.username == "pive" and form_data.password == "admin123":
        access_token = create_access_token(data={"sub": form_data.username})
        return {"access_token": access_token, "token_type": "bearer"}
    raise HTTPException(status_code=400, detail="Credenciales incorrectas")

# Endpoint protegido: Lista de Clientes
# --- ENDPOINTS RESTful ---

# 1. Login para obtener el Token (JWT)
@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    if form_data.username == "pive" and form_data.password == "admin123":
        access_token = create_access_token(data={"sub": form_data.username})
        return {"access_token": access_token, "token_type": "bearer"}
    raise HTTPException(status_code=400, detail="Credenciales incorrectas")

# 2. Clientes
@app.get("/clientes")
async def get_clientes(token: str = Depends(oauth2_scheme)):
    df = pd.read_sql("SELECT * FROM dim_cliente", engine)
    return df.to_dict(orient="records")

# 3. Productos
@app.get("/productos")
async def get_productos(token: str = Depends(oauth2_scheme)):
    df = pd.read_sql("SELECT * FROM dim_producto", engine)
    return df.to_dict(orient="records")

# 4. Sucursales
@app.get("/sucursales")
async def get_sucursales(token: str = Depends(oauth2_scheme)):
    df = pd.read_sql("SELECT * FROM dim_sucursal", engine)
    return df.to_dict(orient="records")

# 5. Métodos de Pago
@app.get("/metodos-pago")
async def get_metodos_pago(token: str = Depends(oauth2_scheme)):
    df = pd.read_sql("SELECT * FROM dim_metodo_pago", engine)
    return df.to_dict(orient="records")

# 6. Fechas (Cuidado, son casi 2000 filas)
@app.get("/fechas")
async def get_fechas(token: str = Depends(oauth2_scheme)):
    df = pd.read_sql("SELECT * FROM dim_fecha", engine)
    return df.to_dict(orient="records")

# 7. Ventas (Hechos)
@app.get("/ventas")
async def get_ventas(token: str = Depends(oauth2_scheme)):
    # Traemos las últimas 100 ventas para no saturar el JSON inicial
    query = "SELECT * FROM fact_ventas ORDER BY id_fecha DESC LIMIT 100"
    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")

# 8. Resumen Ejecutivo (KPI)
@app.get("/dashboard/resumen")
async def get_resumen(token: str = Depends(oauth2_scheme)):
    query = """
        SELECT 
            SUM(total_venta) as ingresos_totales,
            COUNT(*) as transacciones_totales,
            AVG(total_venta) as ticket_promedio
        FROM fact_ventas
    """
    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")[0]