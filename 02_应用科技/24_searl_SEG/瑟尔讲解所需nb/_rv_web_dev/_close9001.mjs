const r = await fetch('http://127.0.0.1:9401/json/version').catch(e=>null);
if(!r){ console.log('NO_CDP'); process.exit(0); }
const j = await r.json();
console.log('target:', j.Browser);
const ws = new WebSocket(j.webSocketDebuggerUrl);
ws.onopen = () => ws.send(JSON.stringify({id:1, method:'Browser.close'}));
ws.onmessage = (m) => { console.log('resp:', String(m.data).slice(0,120)); };
setTimeout(()=>process.exit(0), 2500);
