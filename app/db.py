"""SQLite storage and reproducible demo seed. All amounts are in RUB."""
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from random import Random

@contextmanager
def connect():
    db = sqlite3.connect(os.getenv('OPERION_DB', 'operion.sqlite3'), timeout=10)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    try:
        with db:
            yield db
    finally:
        db.close()

SCHEMA = '''
CREATE TABLE IF NOT EXISTS products(sku TEXT PRIMARY KEY, name TEXT NOT NULL,
 stock INTEGER NOT NULL CHECK(stock>=0), minimum INTEGER NOT NULL CHECK(minimum>=0),
 price REAL NOT NULL CHECK(price>=0));
CREATE TABLE IF NOT EXISTS sales(day TEXT, sku TEXT REFERENCES products(sku),
 units INTEGER CHECK(units>=0), PRIMARY KEY(day,sku));
CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, title TEXT NOT NULL,
 department TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Open',
 created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS inspections(id INTEGER PRIMARY KEY, instrument TEXT NOT NULL,
 reference REAL NOT NULL, reading REAL NOT NULL, tolerance REAL NOT NULL CHECK(tolerance>=0),
 passed INTEGER NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS evaluations(id INTEGER PRIMARY KEY, question TEXT NOT NULL,
 candidate TEXT NOT NULL, reference TEXT NOT NULL, score REAL NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, action TEXT NOT NULL,
 detail TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
'''
PRODUCTS = [('P-101','Pressure sensor',48,20,4100),('P-102','Control relay',9,18,1850),
 ('P-103','Temperature probe',72,25,2400),('P-104','Flow meter',12,20,8900),
 ('P-105','Valve assembly',35,12,5700),('P-106','Calibration kit',5,8,12500)]

def audit(db, action, detail):
    db.execute('INSERT INTO audit(action,detail) VALUES (?,?)',(action,detail))

def init():
    with connect() as db:
        db.executescript(SCHEMA)
        if db.execute('SELECT COUNT(*) FROM products').fetchone()[0]:
            return
        db.executemany('INSERT INTO products VALUES (?,?,?,?,?)', PRODUCTS)
        rng = Random(42)
        start = date.today()-timedelta(days=84)
        for i in range(84):
            for j,p in enumerate(PRODUCTS):
                units=max(0,round(4+j*.8+i*.035+(3 if i%7<5 else -2)+rng.gauss(0,1.5)))
                db.execute('INSERT INTO sales VALUES (?,?,?)',((start+timedelta(days=i)).isoformat(),p[0],units))
        db.executemany('INSERT INTO tickets(title,department,priority,status) VALUES (?,?,?,?)',[
          ('Replenish relay stock','Procurement','High','Open'),('Review calibration procedure','Quality','Medium','Open'),
          ('Check flow meter shipment','Operations','High','In progress'),('Prepare monthly stock report','Finance','Low','Done')])
        for i,(reading,reference) in enumerate([(50.2,50),(49.9,50),(51.2,50),(25.1,25),(24.8,25),(26,25)]):
            db.execute('INSERT INTO inspections(instrument,reference,reading,tolerance,passed) VALUES (?,?,?,?,?)',
            (f'Gauge {i+1}',reference,reading,.5,int(abs(reading-reference)<=.5)))
        audit(db,'seed','Synthetic demonstration dataset initialized')

def rows(query, params=()):
    with connect() as db:
        return [dict(r) for r in db.execute(query, params).fetchall()]
