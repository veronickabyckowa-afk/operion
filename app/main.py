"""API boundary: schema validation, transaction handling and static UI."""
from contextlib import asynccontextmanager
from pathlib import Path
import csv, io, base64
import cv2
from fastapi import FastAPI, HTTPException, Body
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
from app.db import init, rows, connect, audit
from app.analytics import overview, forecast
from app.knowledge import answer, evaluate
from app.vision import synthetic_dial, read_dial
from app.auth import router as auth_router, auth_middleware

@asynccontextmanager
async def lifespan(app):
    init(); yield
app=FastAPI(title='Operion',version='1.1.0',lifespan=lifespan,description='Synthetic business operations demo; local use only.')
app.middleware('http')(auth_middleware)
app.include_router(auth_router)

class Ticket(BaseModel):
    title:str=Field(min_length=3,max_length=180)
    department:Literal['Procurement','Quality','Operations','Finance']
    priority:Literal['Low','Medium','High']='Medium'
class Status(BaseModel):
    status:Literal['Open','In progress','Done']
class Product(BaseModel):
    model_config=ConfigDict(allow_inf_nan=False)
    sku:str=Field(min_length=1,max_length=40)
    name:str=Field(min_length=1,max_length=120)
    stock:int=Field(ge=0,le=10000000)
    minimum:int=Field(ge=0,le=10000000)
    price:float=Field(ge=0,le=100000000)
class Query(BaseModel):
    question:str=Field(min_length=2,max_length=1200)
    use_llm:bool=False
class Evaluation(BaseModel):
    question:str=Field(min_length=2,max_length=1200)
    candidate:str=Field(min_length=1,max_length=8000)
    reference:str=Field(min_length=1,max_length=8000)
class Inspection(BaseModel):
    model_config=ConfigDict(allow_inf_nan=False)
    instrument:str=Field(min_length=1,max_length=120)
    value:float=Field(ge=0,le=100)
    reference:float=Field(ge=0,le=100)
    tolerance:float=Field(ge=0,le=100)

@app.get('/api/health')
def health(): return {'status':'ok'}
@app.get('/api/overview')
def dashboard(): return overview()
@app.get('/api/products')
def products(): return rows('SELECT * FROM products ORDER BY sku')
@app.post('/api/import')
def import_erp(items:list[Product]=Body(...)):
    if not 1<=len(items)<=500: raise HTTPException(422,'Import 1–500 rows')
    if len({p.sku for p in items})!=len(items): raise HTTPException(422,'Duplicate SKU')
    # Atomic batch: an invalid row cannot partially update inventory.
    with connect() as db:
        db.executemany('INSERT INTO products VALUES (?,?,?,?,?) ON CONFLICT(sku) DO UPDATE SET name=excluded.name,stock=excluded.stock,minimum=excluded.minimum,price=excluded.price',
            [(p.sku,p.name,p.stock,p.minimum,p.price) for p in items]); audit(db,'erp_import',f'{len(items)} records')
    return {'imported':len(items)}
@app.get('/api/forecast/{sku}')
def demand(sku:str):
    try: return forecast(sku)
    except ValueError as e: raise HTTPException(422,str(e)) from e
@app.get('/api/tickets')
def tickets(): return rows('SELECT * FROM tickets ORDER BY id DESC')
@app.post('/api/tickets',status_code=201)
def create_ticket(ticket:Ticket):
    with connect() as db:
        cur=db.execute('INSERT INTO tickets(title,department,priority) VALUES (?,?,?)',(ticket.title,ticket.department,ticket.priority)); audit(db,'ticket_created',str(cur.lastrowid)); return {'id':cur.lastrowid}
@app.patch('/api/tickets/{id}')
def change_ticket(id:int,state:Status):
    with connect() as db:
        cur=db.execute('UPDATE tickets SET status=? WHERE id=?',(state.status,id))
        if not cur.rowcount: raise HTTPException(404,'Ticket not found')
        audit(db,'ticket_status',f'{id}: {state.status}')
    return {'status':state.status}
@app.get('/api/inspections')
def inspections(): return rows('SELECT * FROM inspections ORDER BY id DESC')
@app.post('/api/inspections')
def inspect(item:Inspection):
    image=synthetic_dial(item.value); reading=read_dial(image); error=round(abs(reading-item.reference),3); passed=error<=item.tolerance
    with connect() as db:
        db.execute('INSERT INTO inspections(instrument,reference,reading,tolerance,passed) VALUES (?,?,?,?,?)',(item.instrument,item.reference,reading,item.tolerance,int(passed))); audit(db,'inspection',item.instrument)
    ok,encoded=cv2.imencode('.png',image)
    return {'reading':reading,'error':error,'passed':passed,'image':base64.b64encode(encoded.tobytes()).decode() if ok else None}
@app.post('/api/ask')
def ask(query:Query): return answer(query.question,query.use_llm)
@app.post('/api/evaluations')
def eval_response(item:Evaluation):
    result=evaluate(item.candidate,item.reference)
    with connect() as db:
        db.execute('INSERT INTO evaluations(question,candidate,reference,score) VALUES (?,?,?,?)',(item.question,item.candidate,item.reference,result['score'])); audit(db,'evaluation','Lexical comparison saved')
    return result
@app.get('/api/evaluations')
def evaluations(): return rows('SELECT * FROM evaluations ORDER BY id DESC LIMIT 50')
@app.get('/api/audit')
def audit_log(): return rows('SELECT * FROM audit ORDER BY id DESC LIMIT 100')
@app.get('/api/export')
def export():
    buf=io.StringIO(); writer=csv.DictWriter(buf,fieldnames=['sku','name','stock','minimum','price']); writer.writeheader()
    for row in products():
        # Prevent formula interpretation by spreadsheet applications.
        for field in ('sku','name'):
            if row[field].lstrip().startswith(('=','+','-','@')): row[field]="'"+row[field]
        writer.writerow(row)
    return StreamingResponse(iter([buf.getvalue()]),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=inventory.csv'})
app.mount('/',StaticFiles(directory=Path(__file__).resolve().parents[1]/'web',html=True),name='web')
