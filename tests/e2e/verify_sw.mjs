import test from "node:test";
import assert from "node:assert/strict";
import vm from "node:vm";
import {readFileSync} from "node:fs";

const callbacks = {};
const deleted = [];
const origin = "http://localhost:3060";
const stored = new Map();
const cache = {
  put: async (request, response) => stored.set(request.url, response),
  match: async request => stored.get(request.url)?.clone(),
};
let online = true;
vm.runInNewContext(readFileSync(new URL("../../frontend/public/sw.js", import.meta.url), "utf8"), {
  URL, Response,
  self: {
    location: {origin},
    clients: {claim() {}},
    addEventListener: (name, fn) => { callbacks[name] = fn; },
  },
  caches: {
    open: async () => cache,
    keys: async () => ["janseva-public-v4","janseva-public-v5","unrelated"],
    delete: async name => deleted.push(name),
  },
  fetch: async () => {
    if (!online) throw new Error("offline");
    return new Response("fresh page", {headers: {"Content-Type":"text/html"}});
  },
});

function request(path, mode="navigate") {
  let result;
  callbacks.fetch({request:{url:origin+path, method:"GET", mode}, respondWith(value){result=value;}});
  return result;
}

test("upgrade preserves unrelated caches", async () => {
  let pending;
  callbacks.activate({waitUntil(promise){pending=promise;}});
  await pending;
  assert.deepEqual(deleted, ["janseva-public-v4","janseva-public-v5"]);
});

test("private pages, queries, RSC and API requests bypass the cache", () => {
  for(const path of ["/office","/dashboard","/career","/api/v5/shares","/schemes?q=private","/login","/erp","/chat"]) {
    assert.equal(request(path), undefined);
  }
  assert.equal(request("/schemes","cors"),undefined);
});

test("public navigation refreshes cached HTML and falls back offline", async () => {
  stored.set(origin+"/", new Response("stale"));
  assert.equal(await (await request("/")).text(),"fresh page");
  online = false;
  assert.equal(await (await request("/")).text(),"fresh page");
  assert.equal((await request("/schemes")).status,503);
});
