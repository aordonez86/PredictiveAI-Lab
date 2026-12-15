import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { validate } from './backup.mjs';

import { credentials } from './reconcile.mjs';
const identify = credentials(process.env.SCOPE_USERS, process.env.SCOPE_TOKEN);
const { Pool } = await import('pg');
const pool = new Pool({ connectionString: process.env.DATABASE_URL });
await pool.query('CREATE TABLE IF NOT EXISTS scope_snapshot (id int PRIMARY KEY, revision int NOT NULL, payload text)');
await pool.query('INSERT INTO scope_snapshot VALUES (1,0,NULL) ON CONFLICT DO NOTHING');

createServer(async (req, res) => {
  const send = (status: number, message: string) => {
    res.writeHead(status);
    res.end(message);
  };
  res.setHeader('Cache-Control', 'no-store');
  try {
    const path = req.url?.split('?')[0] || '/';
    if (path !== '/api/snapshot') {
      const file = path === '/' ? 'index.html' : path.slice(1);
      if (!/^(index\.html|style\.css|[a-z]+\.mjs)$/.test(file)) return send(404, 'Missing');
      const body = await readFile(new URL(file, import.meta.url));
      res.setHeader('Content-Type', file.endsWith('.mjs') ? 'text/javascript' : file.endsWith('.css') ? 'text/css' : 'text/html');
      res.end(body);
      return;
    }
    const user = identify(req.headers.authorization);
    if (user && req.method === 'PUT' && user.role !== 'editor') return send(403, 'Read only');
    if (!user) return send(401, 'Unauthorized');
    if (req.method === 'GET') {
      const { rows } = await pool.query('SELECT revision,payload FROM scope_snapshot WHERE id=1');
      res.setHeader('Content-Type', 'application/json');
      return send(200, JSON.stringify(rows[0]));
    }
    if (req.method !== 'PUT') return send(405, 'GET or PUT');
    const chunks: Buffer[] = [];
    let size = 0;
    for await (const chunk of req) {
      size += chunk.length;
      if (size > 2000000) return send(413, 'Too large');
      chunks.push(chunk);
    }
    const body = Buffer.concat(chunks).toString();
    validate(JSON.parse(body));
    const revision = req.headers['if-match'];
    if (!revision || !/^\d+$/.test(revision)) return send(428, 'Revision required');
    const result = await pool.query('UPDATE scope_snapshot SET revision=revision+1,payload=$1 WHERE id=1 AND revision=$2 RETURNING revision', [body, revision]);
    if (!result.rowCount) return send(409, 'Remote changes / Cambios remotos');
    send(200, String(result.rows[0].revision));
  } catch {
    send(400, 'Request failed / Solicitud fallida');
  }
}).listen(Number(process.env.PORT || 8177), '127.0.0.1');
