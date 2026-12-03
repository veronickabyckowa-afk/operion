// Node.js 18+ smoke-test client demonstrating REST interoperability.
const base = process.argv[2] || 'http://127.0.0.1:8000';
const response = await fetch(`${base}/api/health`);
if (!response.ok || (await response.json()).status !== 'ok') throw Error('Health check failed');
const login = await fetch(base+'/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json','X-Operion-Request':'1'},body:JSON.stringify({username:process.env.OPERION_USERNAME||'demo',password:process.env.OPERION_PASSWORD||'operion-demo'})});
if (!login.ok) throw Error('Authentication failed');
const cookie=login.headers.get('set-cookie').split(';')[0];
const overview=await fetch(base+'/api/overview',{headers:{Cookie:cookie}});
if (!overview.ok) throw Error('Overview failed');
console.log(JSON.stringify(await overview.json(), null, 2));
