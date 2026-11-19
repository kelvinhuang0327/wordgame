import { createReadStream, existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import os from 'node:os';
import { createServer } from 'node:http';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { decodeNativeSaveDirectory } from './native_save_format.mjs';
import { createNativeSaveExport } from './native_save_export.mjs';
import { parseLosslessJson, stringifyLosslessJson } from '../src/native-int64.mjs';
import { convertNativeSaveToGame } from '../src/native-save-import.mjs';

const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const mimeTypes = new Map([
  ['.html', 'text/html; charset=utf-8'],
  ['.css', 'text/css; charset=utf-8'],
  ['.mjs', 'text/javascript; charset=utf-8'],
  ['.js', 'text/javascript; charset=utf-8'],
  ['.json', 'application/json; charset=utf-8'],
  ['.png', 'image/png'],
  ['.svg', 'image/svg+xml'],
  ['.ico', 'image/x-icon'],
]);

function nativeSavePaths() {
  const directory = process.env.NATIVE_SAVE_DIRECTORY;
  const preferences = process.env.NATIVE_SAVE_PREFERENCES;
  if (directory || preferences || process.env.NATIVE_SAVE_UUID) {
    if (!directory) throw new Error('Native save directory is not configured.');
    return { directory, preferences };
  }

  const containers = path.join(os.homedir(), 'Library', 'Containers');
  for (const containerId of readdirSync(containers)) {
    const dataRoot = path.join(containers, containerId, 'Data');
    const candidateDirectory = path.join(dataRoot, 'Documents');
    const candidatePreferences = path.join(dataRoot, 'Library', 'Preferences', 'com.hydrozoa.bac.plist');
    try {
      if (readdirSync(candidateDirectory).includes('livepersons_n_value.sa') && existsSync(candidatePreferences)) {
        return { directory: candidateDirectory, preferences: candidatePreferences };
      }
    } catch {
      // Skip unrelated containers and inaccessible Documents folders.
    }
  }
  throw new Error('Native app save was not found.');
}

function nativeSaveUuid(preferences) {
  if (process.env.NATIVE_SAVE_UUID) return process.env.NATIVE_SAVE_UUID;
  if (process.platform !== 'darwin' || !preferences || !existsSync(preferences)) {
    throw new Error('Native app preferences are unavailable.');
  }
  try {
    return execFileSync('/usr/libexec/PlistBuddy', ['-c', 'Print :uuid', preferences], {
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'ignore'],
    }).trim();
  } catch {
    throw new Error('Native app preferences could not be read.');
  }
}

function readConvertedNativeSave(includeArchive = false) {
  const { decoded } = readNativeSaveSnapshot();
  const converted = convertNativeSaveToGame(decoded);
  return includeArchive ? { ...converted, archive: decoded.tables } : converted;
}

function readNativeSaveSnapshot() {
  const { directory, preferences } = nativeSavePaths();
  if (!existsSync(directory)) throw new Error('Native app save folder is unavailable.');
  const entries = Object.fromEntries(readdirSync(directory)
    .filter((name) => name.endsWith('.sa'))
    .map((name) => [name, readFileSync(path.join(directory, name), 'utf8')]));
  const appUuid = nativeSaveUuid(preferences);
  return { decoded: decodeNativeSaveDirectory(entries, appUuid), appUuid };
}

const MAX_NATIVE_EXPORT_BODY_BYTES = 256 * 1024 * 1024;

function requestFailure(status, message) {
  const error = new Error(message);
  error.status = status;
  return error;
}

function readJsonBody(request, maxBytes = MAX_NATIVE_EXPORT_BODY_BYTES) {
  return new Promise((resolve, reject) => {
    const declaredSize = Number(request.headers['content-length']);
    if (Number.isFinite(declaredSize) && declaredSize > maxBytes) {
      request.resume();
      reject(requestFailure(413, '原生存檔匯出資料超過大小限制。'));
      return;
    }

    const chunks = [];
    let size = 0;
    let tooLarge = false;
    request.on('data', (chunk) => {
      size += chunk.length;
      if (size > maxBytes) {
        tooLarge = true;
        chunks.length = 0;
      } else if (!tooLarge) {
        chunks.push(chunk);
      }
    });
    request.on('error', reject);
    request.on('end', () => {
      if (tooLarge) {
        reject(requestFailure(413, '原生存檔匯出資料超過大小限制。'));
        return;
      }
      try {
        resolve(parseLosslessJson(Buffer.concat(chunks).toString('utf8')));
      } catch {
        reject(requestFailure(400, '原生存檔匯出資料格式錯誤。'));
      }
    });
  });
}

function jsonResponse(response, status, payload) {
  const body = stringifyLosslessJson(payload);
  response.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Content-Length': Buffer.byteLength(body),
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
  });
  response.end(body);
}

function isSameLocalOrigin(request) {
  const origin = request.headers.origin;
  const host = request.headers.host;
  if (typeof origin !== 'string' || typeof host !== 'string') return false;
  try {
    const url = new URL(origin);
    return ['localhost', '127.0.0.1', '[::1]', '::1'].includes(url.hostname)
      && url.host === host
      && (url.protocol === 'http:' || url.protocol === 'https:');
  } catch {
    return false;
  }
}

const server = createServer(async (request, response) => {
  let pathname;
  try {
    pathname = decodeURIComponent(new URL(request.url ?? '/', 'http://localhost').pathname);
  } catch {
    response.writeHead(400).end('Invalid URL');
    return;
  }

  if (pathname === '/api/native-save/summary' && request.method === 'GET') {
    try {
      const { report } = readConvertedNativeSave();
      jsonResponse(response, 200, { available: true, report });
    } catch {
      jsonResponse(response, 503, { available: false, message: '找不到可讀取的原生存檔，或存檔格式無法解析。' });
    }
    return;
  }

  if (pathname === '/api/native-save/import' && request.method === 'POST') {
    if (!isSameLocalOrigin(request)) {
      jsonResponse(response, 403, { message: '只允許從本機復刻頁面發起匯入。' });
      return;
    }
    try {
      const { game, report, archive } = readConvertedNativeSave(true);
      jsonResponse(response, 200, { game, report, archive });
    } catch {
      jsonResponse(response, 503, { message: '原生存檔目前無法匯入；瀏覽器中的既有進度未變更。' });
    }
    return;
  }

  if (pathname === '/api/native-save/export' && request.method === 'POST') {
    if (!isSameLocalOrigin(request)) {
      jsonResponse(response, 403, { message: '只允許從本機復刻頁面匯出原生存檔。' });
      return;
    }
    let payload;
    try {
      payload = await readJsonBody(request);
    } catch (error) {
      jsonResponse(response, error.status ?? 400, { message: error.message ?? '原生存檔匯出資料格式錯誤。' });
      return;
    }
    try {
      const { decoded, appUuid } = readNativeSaveSnapshot();
      const nativeSave = createNativeSaveExport(payload, appUuid, {
        tableNames: Object.keys(decoded.tables),
        mapNames: Object.keys(decoded.maps),
        validateDecoded: convertNativeSaveToGame,
      });
      response.writeHead(200, {
        'Content-Type': 'application/zip',
        'Content-Length': nativeSave.bytes.length,
        'Content-Disposition': 'attachment; filename="native-save-export.zip"',
        'Cache-Control': 'no-store',
        'X-Content-Type-Options': 'nosniff',
        'X-Native-Save-File-Count': String(nativeSave.filenames.length),
      });
      response.end(nativeSave.bytes);
    } catch {
      jsonResponse(response, 503, { message: '無法重建原生 .sa 檔案；原生存檔仍保持未修改。' });
    }
    return;
  }

  if (request.method !== 'GET' && request.method !== 'HEAD') {
    response.writeHead(405, { Allow: 'GET, HEAD' }).end('Method not allowed');
    return;
  }

  if (pathname === '/') pathname = '/index.html';
  const filename = path.resolve(projectRoot, `.${pathname}`);
  if (filename !== projectRoot && !filename.startsWith(`${projectRoot}${path.sep}`)) {
    response.writeHead(403).end('Forbidden');
    return;
  }

  let info;
  try {
    info = statSync(filename);
    if (!info.isFile()) throw new Error('Not a file');
  } catch {
    response.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }).end('Not found');
    return;
  }
  response.writeHead(200, {
    'Content-Type': mimeTypes.get(path.extname(filename)) ?? 'application/octet-stream',
    'Content-Length': info.size,
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
  });
  if (request.method === 'HEAD') response.end();
  else createReadStream(filename).pipe(response);
});

const port = Number(process.env.PORT ?? 4174);
server.listen(port, '127.0.0.1', () => {
  process.stdout.write(`門派復刻原型已啟動：http://127.0.0.1:${server.address().port}\n`);
});
