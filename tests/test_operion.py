"""API and algorithm regression coverage; each test gets isolated SQLite data."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.vision import synthetic_dial, read_dial

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setenv('OPERION_DB',str(tmp_path/'test.sqlite3'))
    monkeypatch.setenv('OPERION_USERNAME','demo')
    monkeypatch.setenv('OPERION_PASSWORD','operion-demo')
    with TestClient(app) as c:
        c.headers['X-Operion-Request']='1'
        assert c.post('/api/auth/login',json={'username':'demo','password':'operion-demo'}).status_code==200
        yield c

def test_overview(client):
    assert client.get('/api/health').json()['status']=='ok'
    data=client.get('/api/overview').json()
    assert data['low_stock']==3 and data['open_tickets']==3
    assert len(data['daily'])==28
    assert client.get('/').status_code==200

def test_work_order_lifecycle(client):
    r=client.post('/api/tickets',json={'title':'Replace gauge','department':'Quality','priority':'High'})
    assert r.status_code==201
    id=r.json()['id']
    assert client.patch(f'/api/tickets/{id}',json={'status':'Done'}).status_code==200
    assert client.get('/api/tickets').json()[0]['status']=='Done'
    assert client.patch('/api/tickets/999',json={'status':'Done'}).status_code==404

def test_erp_validation_and_import(client):
    product={'sku':'NEW','name':'Meter','stock':12,'minimum':5,'price':10}
    assert client.post('/api/import',json=[product,{**product,'sku':'BAD','stock':-1}]).status_code==422
    assert len(client.get('/api/products').json())==6
    assert client.post('/api/import',json=[product,product]).status_code==422
    assert client.post('/api/import',json=[product]).json()=={'imported':1}
    assert len(client.get('/api/products').json())==7
    assert 'NEW,Meter,12,5,10.0' in client.get('/api/export').text

def test_forecast(client):
    r=client.get('/api/forecast/P-101').json()
    assert len(r['forecast'])==7 and min(r['forecast'])>=0
    assert r['holdout_days']==14 and r['mae']>=0
    assert client.get('/api/forecast/unknown').status_code==422

def test_retrieval_and_abstention(client):
    r=client.post('/api/ask',json={'question':'What is calibration tolerance?'}).json()
    assert r['sources'][0]['id']=='SOP-02'
    assert r['mode']=='extractive'
    assert client.post('/api/ask',json={'question':'quasars xylophone'}).json()['mode']=='abstain'

def test_evaluation(client):
    r=client.post('/api/evaluations',json={'question':'Test?','candidate':'stock quantity','reference':'stock quantity'}).json()
    assert r['score']==1 and r['human_review_required']
    assert len(client.get('/api/evaluations').json())==1

@pytest.mark.parametrize('value',[0,10,25,50,75,90,100])
def test_vision(value):
    assert abs(read_dial(synthetic_dial(value))-value)<=0.6

def test_inspection(client):
    r=client.post('/api/inspections',json={'instrument':'Test','value':51,'reference':50,'tolerance':0.5}).json()
    assert not r['passed'] and r['image']
    assert len(client.get('/api/inspections').json())==7
    assert client.get('/api/audit').json()[0]['action']=='inspection'

def test_authentication(client):
    assert client.post('/api/auth/logout').status_code==200
    assert client.get('/api/products').status_code==401
    assert client.post('/api/auth/login',json={'username':'demo','password':'wrong'}).status_code==401
    r=client.post('/api/auth/login',json={'username':'demo','password':'operion-demo'})
    assert r.status_code==200 and 'HttpOnly' in r.headers['set-cookie']
    assert client.get('/api/auth/session').json()['username']=='demo'
    assert client.get('/api/products').status_code==200

def test_csrf_header(client):
    client.headers.pop('X-Operion-Request')
    assert client.post('/api/tickets',json={'title':'Unauthorized change','department':'Quality','priority':'Low'}).status_code==403

def test_tampered_cookie(client):
    client.cookies.set('operion_session','9999999999.fake.invalid',domain='testserver.local',path='/')
    assert client.get('/api/products').status_code==401
