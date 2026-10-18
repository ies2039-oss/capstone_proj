// Keep credentials in the local environment, never in process arguments.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';

const root = dirname(fileURLToPath(import.meta.url));
let key = process.env.CSMAP_API_KEY?.trim();
if (!key) {
  try { key = readFileSync(join(root, '.csmap-key'), 'utf8').trim(); }
  catch { /* Report the missing credential below. */ }
}
if (!key || /[\r\n]/.test(key)) {
  console.error('CSMaP API key required. Run: python3 csmap login');
  process.exit(1);
}
const child = spawn(process.execPath, [
  join(root, 'node_modules/mcp-remote/dist/proxy.js'),
  ...process.argv.slice(2),
  '--header', 'Authorization: Bearer ${CSMAP_API_KEY}',
], { stdio: 'inherit', env: { ...process.env, CSMAP_API_KEY: key } });
child.on('error', () => {
  console.error('Unable to start the MCP bridge. Rerun setup.');
  process.exitCode = 1;
});
child.on('exit', (code) => { process.exitCode = code ?? 1; });
for (const signal of ['SIGTERM', 'SIGINT']) {
  process.on(signal, () => child.kill(signal));
}
