#!/usr/bin/env node
// Exercise the exact project MCP launch command and one real target inspection.
import { spawn } from "node:child_process";
import { readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createInterface } from "node:readline";
import { parse } from "smol-toml";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const config = parse(readFileSync(resolve(root, ".codex/config.toml"), "utf8")).mcp_servers.rea;
const projectPackage = JSON.parse(readFileSync(resolve(root, "package.json"), "utf8"));
const installedPackage = JSON.parse(readFileSync(resolve(root, "node_modules/rea-agents/package.json"), "utf8"));
const repositoryUrl = installedPackage.repository?.url?.replace(/^git\+/, "").replace(/\.git$/, "");
if (projectPackage.devDependencies?.["rea-agents"] !== installedPackage.version) {
  throw new Error(`REA dependency pin mismatch: project=${projectPackage.devDependencies?.["rea-agents"]}, installed=${installedPackage.version}`);
}
if (repositoryUrl !== "https://github.com/morluto/rea") {
  throw new Error(`Unexpected REA source repository: ${repositoryUrl}`);
}
if (resolve(config.command) !== resolve(root, "scripts/rea") || config.cwd !== root || config.args?.join(" ") !== "--mcp") {
  throw new Error("Project REA MCP launcher configuration does not match scripts/rea --mcp");
}
const child = spawn(config.command, config.args, {
  cwd: config.cwd,
  stdio: ["pipe", "pipe", "pipe"],
});
let nextId = 0;
let stderr = "";
const pending = new Map();
const reader = createInterface({ input: child.stdout });
child.stderr.on("data", (bytes) => { stderr = (stderr + bytes).slice(-8000); });
reader.on("line", (line) => {
  let message;
  try { message = JSON.parse(line); } catch { return; }
  const request = pending.get(message.id);
  if (!request) return;
  pending.delete(message.id);
  clearTimeout(request.timer);
  if (message.error) request.reject(new Error(JSON.stringify(message.error)));
  else request.resolve(message.result);
});

function rejectPending(error) {
  for (const request of pending.values()) {
    clearTimeout(request.timer);
    request.reject(error);
  }
  pending.clear();
}
child.on("error", rejectPending);
child.on("exit", (code) => rejectPending(new Error(`REA exited (${code}): ${stderr}`)));
function send(message) { child.stdin.write(`${JSON.stringify({ jsonrpc: "2.0", ...message })}\n`); }
function request(method, params) {
  const id = ++nextId;
  return new Promise((resolveRequest, reject) => {
    const timer = setTimeout(() => {
      pending.delete(id);
      reject(new Error(`MCP ${method} timed out: ${stderr}`));
    }, 30000);
    pending.set(id, { resolve: resolveRequest, reject, timer });
    send({ id, method, params });
  });
}

try {
  const initialization = await request("initialize", {
    protocolVersion: "2025-03-26", capabilities: {},
    clientInfo: { name: "wordgame-feasibility", version: "0.1.0" },
  });
  if (initialization.serverInfo?.name !== "rea" || initialization.serverInfo?.version !== "6.8.0") {
    throw new Error("Unexpected MCP server identity/version");
  }
  send({ method: "notifications/initialized" });
  const catalog = await request("tools/list", {});
  const tool = catalog.tools.find((item) => item.name === "inspect_plist");
  if (!tool?.inputSchema?.properties?.path) throw new Error("inspect_plist path schema unavailable");
  const metadataTool = catalog.tools.find((item) => item.name === "inspect_il2cpp_metadata");
  if (!metadataTool?.inputSchema?.properties?.path) {
    throw new Error("inspect_il2cpp_metadata path schema unavailable");
  }
  const opened = await request("tools/call", {
    name: "open_binary",
    arguments: { path: "/Applications/建立门派.app/Wrapper/ProductName.app" },
  });
  if (opened.isError) throw new Error(JSON.stringify(opened));
  const inspection = await request("tools/call", {
    name: tool.name,
    arguments: { path: "/Applications/建立门派.app/Wrapper/ProductName.app/Info.plist" },
  });
  if (inspection.isError) throw new Error(JSON.stringify(inspection));
  const texts = inspection.content?.filter((item) => item.type === "text").map((item) => item.text) ?? [];
  if (!texts.some((text) => text.includes("com.hydrozoa.bac") && text.includes("1.368"))) {
    throw new Error("MCP inspection did not return the expected target identity/version");
  }
  const metadata = await request("tools/call", {
    name: metadataTool.name,
    arguments: { path: "/Applications/建立门派.app/Wrapper/ProductName.app/Data/Managed/Metadata/global-metadata.dat" },
  });
  if (metadata.isError) throw new Error(JSON.stringify(metadata));
  const metadataTexts = metadata.content?.filter((item) => item.type === "text").map((item) => item.text) ?? [];
  if (!metadataTexts.some((text) => /metadata_version\D+31/.test(text) && /methods\D+52181/.test(text))) {
    throw new Error("IL2CPP metadata inspection did not return the expected v31 method inventory");
  }
  const closed = await request("tools/call", { name: "close_binary", arguments: {} });
  if (closed.isError) throw new Error(JSON.stringify(closed));
  const output = resolve(root, "research/evidence/rea-mcp.json");
  mkdirSync(dirname(output), { recursive: true });
  const summary = {
    status: "PASS", launch_config: config, server: initialization.serverInfo,
    package_source: {
      name: installedPackage.name,
      version: installedPackage.version,
      repository: installedPackage.repository.url,
      dependency_pin: projectPackage.devDependencies["rea-agents"],
    },
    protocol: initialization.protocolVersion, tool_count: catalog.tools.length,
    called_tools: ["open_binary", tool.name, metadataTool.name, "close_binary"],
    il2cpp_metadata: { version: 31, methods: 52181 },
    limitation: "This direct MCP client verifies the configured server command; it does not prove the current Codex chat loaded project configuration.",
  };
  writeFileSync(output, `${JSON.stringify({ ...summary, inspection }, null, 2)}\n`);
  console.log(JSON.stringify(summary, null, 2));
} finally {
  child.stdin.end();
  const stopTimer = setTimeout(() => child.kill("SIGTERM"), 2000);
  stopTimer.unref();
}
