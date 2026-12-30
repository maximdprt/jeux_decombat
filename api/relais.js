import http from 'node:http';
import { WebSocketServer } from 'ws';
import { relier } from './_lib/relais.mjs';
const server = http.createServer((q, r) => { r.statusCode = 200; r.end('REYN relais'); });
new WebSocketServer({ server, maxPayload: 65536 }).on('connection', (ws, req) => relier(ws, req.url));
export default server;
