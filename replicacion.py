import pandas as pd
from sqlalchemy import create_engine, text
import urllib

# --- CONFIGURACIÓN SQL SERVER ---
server = 'DESKTOP-FBSKOF3\\SITIO_C'
database = 'techstore_bi'
params_mssql = urllib.parse.quote_plus(f'DRIVER={{SQL Server}};SERVER={server};DATABASE={database};UID=sa;PWD=12345')
engine_mssql = create_engine(f"mssql+pyodbc:///?odbc_connect={params_mssql}")

# --- CONFIGURACIÓN SUPABASE (LA QUE YA FUNCIONÓ) ---
USER = "postgres.lliuzeydltqsvhiwbkam" 
PASS = "Steevenarevalo12345" 
HOST = "aws-1-us-west-2.pooler.supabase.com"
PORT = "5432"
DBNAME = "postgres"

supabase_url = f"postgresql://{USER}:{PASS}@{HOST}:{PORT}/{DBNAME}?sslmode=require"
engine_supabase = create_engine(supabase_url)

tablas_a_migrar = [
    "dim_cliente",
    "dim_metodo_pago",
    "dim_fecha",
    "dim_producto",
    "dim_sucursal",
    "fact_ventas"
]

def iniciar_migracion():
    print("\n🚀 Iniciando proceso de migración...\n")
    
    with engine_supabase.connect() as conn_sub:
        for tabla in tablas_a_migrar:
            try:
                print(f"📦 Procesando tabla: {tabla}")
                
                # 1. Leer de SQL Server
                df = pd.read_sql(f"SELECT * FROM {tabla}", engine_mssql)
                
                if len(df) > 0:
                    # 2. LIMPIEZA PREVIA (Opcional): Borra datos actuales para no duplicar al usar 'append'
                    # Esto no borra la tabla, solo el contenido, así que las FK no molestan.
                    conn_sub.execute(text(f"TRUNCATE TABLE {tabla} CASCADE"))
                    conn_sub.commit()

                    # 3. Enviar a Supabase con 'append'
                    df.to_sql(tabla, engine_supabase, if_exists="append", index=False)
                    print(f"   📤 {len(df)} filas replicadas con éxito.")
                else:
                    print(f"   ⚠️ Tabla vacía.")

            except Exception as e:
                print(f"   ❌ Error en {tabla}: {str(e)}")
            print("-" * 30)

if __name__ == "__main__":
    iniciar_migracion()
    print("\n🏁 ¡Migración completa del modelo estelar!")