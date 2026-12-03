// Node.js 18+ smoke-test client demonstrating REST interoperability.
const base = process.argv[2] || 'http://127.0.0.1:8000';
const response = await fetch(`${base}/api/health`);
if (!response.ok || (await response.json()).status !== 'ok') throw Error('Health check failed');
const overview = await fetch(`${base}/api/overview`);
if (!overview.ok) throw Error('Overview failed');
console.log(JSON.stringify(await overview.json(), null, 2));
