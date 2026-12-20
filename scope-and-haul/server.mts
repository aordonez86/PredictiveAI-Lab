import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { validate } from './backup.mjs';
import { searchCatalog } from './retail-server.mjs';

import { credentials } from './reconcile.mjs';
const identify = credentials(process.env.SCOPE_USERS, process.env.SCOPE_TOKEN);
const { Pool } = await import('pg');
const pool = new Pool({ connectionString: process.env.DATABASE_URL });
await pool.query('CREATE TABLE IF NOT EXISTS scope_snapshot (id int PRIMARY KEY, revision int NOT NULL, payload text)');
await pool.query('INSERT INTO scope_snapshot VALUES (1,0,NULL) ON CONFLICT DO NOTHING');
const catalogWindows = new Map<string, number[]>();

async function body(req, maximum: number) {
  const chunks: Buffer[] = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > maximum) throw new RangeError('Request body is too large.');
    chunks.push(chunk);
  }
  return Buffer.concat(chunks).toString();
}

createServer(async (req, res) => {
  const send = (status: number, message: string) => {
    res.writeHead(status);
    res.end(message);
  };
  res.setHeader('Cache-Control', 'no-store');
  try {
    const path = req.url?.split('?')[0] || '/';
    if (path !== '/api/snapshot' && path !== '/api/catalog/search') {
      const file = path === '/' ? 'index.html' : path.slice(1);
      if (!/^(index\.html|materials\.html|style\.css|[a-z-]+\.mjs)$/.test(file)) return send(404, 'Missing');
      const body = await readFile(new URL(file, import.meta.url));
      res.setHeader('Content-Type', file.endsWith('.mjs') ? 'text/javascript' : file.endsWith('.css') ? 'text/css' : 'text/html');
      res.end(body);
      return;
    }
    const user = identify(req.headers.authorization);
    if (path === '/api/catalog/search') {
      if (!user) return send(401, 'Unauthorized');
      if (req.method !== 'POST') return send(405, 'POST required');
      const key = user.name;
      const now = Date.now();
      const recent = (catalogWindows.get(key) ?? []).filter(time => time > now - 60_000);
      if (recent.length >= 20) return send(429, 'Catalog request limit reached');
      recent.push(now);
      catalogWindows.set(key, recent);
      const result = await searchCatalog(JSON.parse(await body(req, 64_000)));
      res.setHeader('Content-Type', 'application/json');
      return send(200, JSON.stringify(result));
    }
    if (user && req.method === 'PUT' && user.role !== 'editor') return send(403, 'Read only');
    if (!user) return send(401, 'Unauthorized');
    if (req.method === 'GET') {
      const { rows } = await pool.query('SELECT revision,payload FROM scope_snapshot WHERE id=1');
      res.setHeader('Content-Type', 'application/json');
      return send(200, JSON.stringify(rows[0]));
    }
    if (req.method !== 'PUT') return send(405, 'GET or PUT');
    const payload = await body(req, 2_000_000);
    validate(JSON.parse(payload));
    const revision = req.headers['if-match'];
    if (!revision || !/^\d+$/.test(revision)) return send(428, 'Revision required');
    const result = await pool.query('UPDATE scope_snapshot SET revision=revision+1,payload=$1 WHERE id=1 AND revision=$2 RETURNING revision', [payload, revision]);
    if (!result.rowCount) return send(409, 'Remote changes / Cambios remotos');
    send(200, String(result.rows[0].revision));
  } catch {
    send(400, 'Request failed / Solicitud fallida');
  }
}).listen(Number(process.env.PORT || 8177), '127.0.0.1');

