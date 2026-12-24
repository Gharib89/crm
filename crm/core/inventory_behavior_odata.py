"""The OData half of the side-by-side run: the names it answers with, and its stand-in server.

`SERVICE` is JavaScript that `inventory_behavior_harness` places inside its stand-in, so it runs in
the script's own realm. It reads an OData v2 request and a Web API request into one form (the
table, the key, the query or the record change, all by logical name) and answers both from the
same made-up rows, each in its protocol's shape. The harness then compares the forms, never the
URL or the body text. The v2 shapes are written here on their own and not taken from the adapter
`crm inventory convert` generates, so a fault in the adapter reads ``different`` too.
"""

from __future__ import annotations

from typing import Any

from crm.core.inventory_odata import Target


def target_model(target: Target) -> dict[str, Any]:
    """The names of *target* as the stand-in server reads them, by table logical name."""
    entities: dict[str, Any] = {}
    for name, e in sorted(target.entities.items()):
        if e.set_name is None:
            continue
        entities[name] = {
            "set": e.set_name,
            "attrs": {
                logical: [e.schema_names.get(logical), kind, logical in e.date_only]
                for logical, kind in sorted(e.attributes.items())
            },
            "navs": {
                lookup: {
                    to: [nav, other.set_name if (other := target.entities.get(to)) else None]
                    for to, nav in sorted(navs.items())
                }
                for lookup, navs in sorted(e.navigation.items())
            },
            "stale": e.unwritable,
        }
    return {"clears": target.clears_lookups, "entities": entities}


SERVICE = r"""
  /* The stand-in server of OData v2 and the Web API, null without a target inventory.
     serve() returns null for an address that is neither, else the effect to record and the
     answer. An effect's `odata` says how the request was read: `read`, `refused` (v2 itself
     turns it down, such as a key that is no guid) or `unread` (this server cannot tell what it
     asks, with the reason in `why`); `wrong` holds what the target would not take, `misnamed` the
     columns among it; `call` tells one request of the script from another, and `raw` is the request as sent, which two requests of one protocol are compared by. */
  const odata = limits.model && (() => {
    const tables = limits.model.entities;
    const ADDRESS = /^([\s\S]*?)\/(?:(XRMServices\/2011\/OrganizationData\.svc)|api\/data\/v(\d+)(?:\.\d+)?)\/([^?]*)(?:\?([\s\S]*))?$/i;
    const GUID = /^\{?([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})\}?$/i;
    const DAY = /^\d{4}-\d\d-\d\d(?:T\d\d:\d\d(?::\d\d(?:\.\d+)?)?(?:Z|[+-]\d\d:\d\d)?)?$/;
    const TOKEN = /\s*(?:guid'([^']*)'|datetime'([^']*)'|('(?:[^']|'')*')|(\{?[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\}?)|(\d{4}-\d\d-\d\d(?:T[\d:.]+(?:Z|[+-]\d\d:\d\d)?)?)|(-?\d+(?:\.\d+)?)([mld]?)(?![\w.])|([a-z_][\w.]*(?:\/\w+)*)|([(),]))/iy;
    const WORDS = ["and", "or", "not", "eq", "ne", "gt", "ge", "lt", "le", "true", "false", "null"];
    const COMPARES = ["eq", "ne", "gt", "ge", "lt", "le"];
    const V4_OPTIONS = ["$expand", "$apply", "$skiptoken", "$compute", "$search", "fetchXml", "savedQuery", "userQuery"];
    const REFERENCE = ["lookup", "customer", "owner"], OPTION = ["picklist", "state", "status"];
    const NUMBER = ["integer", "bigint", "decimal", "double"];
    const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
    const stop = (state, why) => { throw { state, why }; };
    const bare = (id) => { const m = GUID.exec(String(id)); return m ? m[1].toLowerCase() : null; };
    const instant = (text) => { const ms = RealDate.parse(/T/.test(text) && !/(Z|[+-]\d\d:\d\d)$/.test(text) ? text + "Z" : text); return Number.isNaN(ms) ? null : ms; };
    const iso = (ms) => new RealDate(ms).toISOString();
    const decoded = (text) => { try { return decodeURIComponent(text); } catch (e) { return text; } };
    /* The lines of the script that lead to this request and what it asks without its run-time
       values, so one call is not taken for another. A null stays: it is often a branch of its own.
       A value may hold anything, such as the brackets in the text of a Date. */
    function callOf(headers, sent, body) {
      const most = Error.stackTraceLimit;
      Error.stackTraceLimit = 100;
      const lines = String(new Error().stack).match(/(?:original|edited)\.js:\d+:\d+/g);
      Error.stackTraceLimit = most;
      const [path, query = ""] = decoded(sent).split("?");
      const asks = query.replace(/'(?:[^']|'')*'/g, "''").replace(/ (eq|ne|gt|ge|lt|le) (?!null\b)(?:(?! (?:and|or) |&).)*/g, " $1 ").replace(/(\$top=)[^&]*/g, "$1");
      let keys = [];
      try { const given = JSON.parse(body); keys = Object.keys(given).sort().map((k) => [k, given[k] === null]); } catch (e) { /* no JSON object */ }
      return stringify([lines, sent.split(" ")[0], headers["x-http-method"], path.replace(/\(.*\)/, "()").replace(/^.*\//, ""), asks, keys]);
    }
    const kindOf = (table, column) => tables[table].attrs[column][1];

    /* A v2 column name (or `Lookup/Id`, `Option/Value` in a filter) as its logical name. */
    function v2Column(table, path, filter) {
      const [head, tail] = path.split("/"), column = head.toLowerCase();
      if (!has(tables[table].attrs, column)) stop("unread", head + " is not a column of " + table + " in the target inventory");
      const kind = kindOf(table, column);
      const wants = REFERENCE.includes(kind) ? "Id" : OPTION.includes(kind) || kind === "money" ? "Value" : undefined;
      if (tail !== (filter ? wants : undefined)) stop("unread", path + " is not how an OData v2 " + (filter ? "filter" : "select") + " reads the " + kind + " column " + head);
      return column;
    }
    function v4Column(table, name, wrong) {
      const lookup = /^_(\w+)_value$/.exec(name), column = lookup ? lookup[1] : name;
      const known = has(tables[table].attrs, column) && REFERENCE.includes(kindOf(table, column)) === Boolean(lookup);
      if (known) return column;
      wrong.push(name);
      return name + " (not a column of " + table + ")";
    }
    function filter(text, table, v2, wrong, misnamed) {
      const out = [];
      for (let at = 0; text.slice(at).trim();) {
        const value = COMPARES.includes(out[out.length - 1]);
        TOKEN.lastIndex = at;
        const m = TOKEN.exec(text);
        if (!m) {
          if (v2) stop(value ? "refused" : "unread", "the filter " + text + " is not one this run reads");
          wrong.push(text.slice(at));
          out.push(text.slice(at) + " (not Web API syntax)");
          break;
        }
        at = TOKEN.lastIndex;
        const [, guidText, dateText, string, id, day, number, suffix, name, mark] = m;
        const old = guidText !== undefined || dateText !== undefined || suffix;
        if (v2 ? id || day : old) {
          if (v2) stop("refused", m[0].trim() + " is no OData v2 value");
          wrong.push(m[0]);
          out.push(m[0].trim() + " (OData v2 syntax)");
        } else if (guidText !== undefined) {
          if (!bare(guidText)) stop("refused", "guid'" + guidText + "' holds no id");
          out.push(bare(guidText));
        } else if (dateText !== undefined || day) {
          const given = day || dateText;
          if (!DAY.test(given) || instant(given) === null) {
            if (v2) stop("refused", "datetime'" + given + "' holds no date");
            wrong.push(given);
            out.push(given);
          } else out.push(iso(instant(given)));
        } else if (string) out.push(string);
        else if (id) out.push(bare(id));
        else if (number) out.push(String(Number(number)));
        else if (mark || WORDS.includes(name)) out.push(mark || name);
        else if (/^\s*\(/.test(text.slice(at))) {
          if (!(v2 ? ["substringof", "startswith", "endswith"] : ["contains", "startswith", "endswith"]).includes(name)) {
            if (v2 || !["substringof"].includes(name)) stop("unread", "the filter function " + name + " is not one this run reads");
            wrong.push(name);
          }
          out.push(name);
        } else if (v2) {
          if (value && !has(tables[table].attrs, name.split("/")[0].toLowerCase())) stop("refused", name + " is no value to compare with");
          out.push(v2Column(table, name, true));
        } else {
          const before = wrong.length;
          out.push(v4Column(table, name, wrong));
          if (wrong.length > before && (/^\s+(eq|ne|gt|ge|lt|le)\s/.test(text.slice(at)) || /\b(contains|startswith|endswith) \($/.test(out.slice(0, -1).join(" ")))) misnamed.push(name);
        }
      }
      if (v2) {
        for (let i = out.indexOf("substringof"); i >= 0; i = out.indexOf("substringof")) {
          if (out[i + 1] !== "(" || out[i + 3] !== "," || out[i + 5] !== ")") stop("unread", "this use of substringof is not one this run reads");
          out.splice(i, 6, "contains", "(", out[i + 4], ",", out[i + 2], ")");
        }
      }
      for (let i = 0; i < out.length; i++) {
        if (["contains", "startswith", "endswith"].includes(out[i]) && out.slice(i + 5, i + 8).join(" ") === ") eq true") out.splice(i + 6, 2);
      }
      return out.join(" ");
    }
    function query(text, table, v2, wrong, misnamed) {
      const asked = { names: null };
      for (const part of (text || "").split("&")) {
        if (!part) continue;
        const cut = part.indexOf("="), name = decoded(cut < 0 ? part : part.slice(0, cut)), value = decoded(cut < 0 ? "" : part.slice(cut + 1));
        const column = (n) => {
          const before = wrong.length, found = v2 ? v2Column(table, n) : v4Column(table, n, wrong);
          if (wrong.length > before) misnamed.push(n);
          return found;
        };
        if (name === "$select") {
          if (value.trim() === "*") continue;
          asked.names = value.split(",").map((n) => n.trim());
          asked.select = Array.from(new Set(asked.names.map(column))).sort();
        } else if (name === "$filter") asked.filter = filter(value, table, v2, wrong, misnamed);
        else if (name === "$orderby") {
          asked.orderby = value.split(",").map((each) => {
            const [n, way] = each.trim().split(/\s+/);
            return column(n.replace(v2 ? /\/(Id|Value)$/ : /$^/, "")) + " " + (way || "asc");
          });
        } else if (name === "$top") asked.top = value.trim();
        else if (v2 ? name === "$inlinecount" : name === "$count") { if (value === (v2 ? "allpages" : "true")) asked.count = true; }
        else if (v2 || V4_OPTIONS.includes(name)) stop("unread", "the query option " + name + " is not one this run reads");
        else { wrong.push(name); asked[name] = value + " (not a Web API option)"; }
      }
      return asked;
    }
    /* A value of the wrong type is one v2 refuses, so nothing was written to compare with. */
    function v2Value(column, kind, dateOnly, v) {
      const wrongType = () => stop("refused", "the value of " + column + " is no " + kind);
      if (v === null || v === undefined) return null;
      if (REFERENCE.includes(kind)) {
        if (v.Id === null) return null;
        return bare(v.Id) && typeof v.LogicalName === "string" ? { to: v.LogicalName, id: bare(v.Id) } : wrongType();
      }
      if (OPTION.includes(kind) || kind === "money") {
        if (typeof v !== "object" || !("Value" in v)) wrongType();
        v = v.Value;
        if (v === null) return null;
      }
      if (OPTION.includes(kind) || kind === "money" || NUMBER.includes(kind)) {
        const n = typeof v === "number" || (typeof v === "string" && v.trim()) ? Number(v) : NaN;
        if (Number.isNaN(n) || (!Number.isInteger(n) && (OPTION.includes(kind) || kind === "integer" || kind === "bigint"))) wrongType();
        return n;
      }
      if (kind === "datetime") {
        const old = /^\/Date\((-?\d+)(?:[+-]\d{4})?\)\/$/.exec(v), ms = old ? Number(old[1]) : DAY.test(v) ? instant(v) : null;
        return ms === null ? wrongType() : dateOnly ? iso(ms).slice(0, 10) : iso(ms);
      }
      if (kind === "uniqueidentifier") return bare(v) || wrongType();
      if (kind === "boolean" ? typeof v !== "boolean" : ["string", "memo"].includes(kind) && typeof v !== "string") wrongType();
      return v;
    }
    /* What a write body asks for, by logical name. A Web API value of the wrong type stays as it
       is, so it differs from the one v2 asked for. */
    function change(table, v2, body, wrong, misnamed) {
      let given;
      try { given = JSON.parse(body); } catch (e) { given = null; }
      if (given === null || typeof given !== "object") stop("unread", "the body is not a JSON object");
      const { attrs, navs, stale } = tables[table], out = {};
      if (v2 && stale) stop("unread", stale);
      for (const key of Object.keys(given)) {
        const value = given[key];
        if (v2) {
          if (key === "__metadata") continue;
          const column = Object.keys(attrs).find((c) => attrs[c][0] === key);
          if (!column) stop("unread", key + " is not a column of " + table + " in the target inventory");
          out[column] = v2Value(column, attrs[column][1], attrs[column][2], value);
        } else if (/@odata\.bind$/.test(key)) {
          const nav = key.slice(0, -"@odata.bind".length), link = /^(?:.*\/)?(\w+)\(([^()]*)\)$/.exec(String(value));
          const found = [];
          for (const c of Object.keys(navs)) for (const to of Object.keys(navs[c])) if (navs[c][to][0] === nav && (value === null || (link && navs[c][to][1] === link[1]))) found.push([c, to]);
          if (!found.length || (value === null && !limits.model.clears)) {
            wrong.push(key);
            out[key] = value + (found.length ? " (this target does not clear a lookup this way)" : " (no such lookup of " + table + " in the target)");
          } else {
            if (link && /[{}]/.test(link[2])) stop("unread", "the braces in " + value + " are not a link this run reads");
            const [column, to] = found[0], points = value === null ? null : { to, id: bare(link[2]) || link[2] };
            if (has(out, column) && stringify(out[column]) !== stringify(points)) { wrong.push(key); out[key] = "a second link of " + column; } else out[column] = points;
          }
        } else if (key.startsWith("@odata.")) continue;
        else if (key.includes("@")) stop("unread", "the annotation " + key + " is not one this run reads");
        else if (has(attrs, key) && !REFERENCE.includes(attrs[key][1])) {
          const [, kind, dateOnly] = attrs[key];
          if (kind === "datetime" && !dateOnly && typeof value === "string" && DAY.test(value)) out[key] = iso(instant(value));
          else out[key] = kind === "uniqueidentifier" ? bare(value) || value : value;
        } else { wrong.push(key); misnamed.push(key); out[key + " (not a column of " + table + ")"] = value; }
      }
      return Object.fromEntries(Object.keys(out).sort().map((k) => [k, out[k]]));
    }

    /* The made-up value of a column: a number, a text or, for a lookup, what it points at. */
    function cell(table, column, n) {
      const [, kind, dateOnly] = tables[table].attrs[column], h = hash(column) + n, given = set.kind === "literal" ? set.literal : undefined;
      if (set.kind === "empty") return null;
      if (REFERENCE.includes(kind)) {
        const to = Object.keys(tables[table].navs[column] || {})[0] || "account";
        return { to, id: bare(guid(column + n)), name: "name of " + column + " " + n };
      }
      if (OPTION.includes(kind) || kind === "integer" || kind === "bigint") return Number.isInteger(given) ? given : 1 + (h % 50);
      if (kind === "money" || kind === "decimal" || kind === "double") return typeof given === "number" ? given : (h % 1000) + 0.5;
      if (kind === "boolean") return typeof given === "boolean" ? given : true;
      if (kind === "datetime") return dateOnly ? iso(NOW + h * 86400000).slice(0, 10) : iso(NOW + h * 86400000);
      if (kind === "uniqueidentifier") return bare(guid(column + n));
      return typeof given === "string" ? given : "text of " + column + " " + n;
    }
    function v2Shape(kind, v) {
      if (REFERENCE.includes(kind)) return v ? { Id: v.id, LogicalName: v.to, Name: v.name } : { Id: null, LogicalName: null, Name: null };
      if (OPTION.includes(kind)) return { Value: v };
      if (kind === "money") return { Value: v === null ? null : String(v) };
      if (v === null) return null;
      if (kind === "datetime") return "/Date(" + RealDate.parse(v) + ")/";
      return kind === "decimal" || kind === "bigint" ? String(v) : v;
    }
    function row(table, v2, names, id, n, annotated) {
      const { attrs } = tables[table], out = {}, all = Object.keys(attrs);
      if (v2 && !names && all.some((c) => !attrs[c][0])) stop("unread", "the target inventory records no schema names for " + table + ": extract it again");
      const picked = names ? names.map((name) => [v2 ? name.toLowerCase() : name.replace(/^_(\w+)_value$/, "$1"), name]) : all.map((c) => [c, v2 ? attrs[c][0] : null]);
      for (const [column, name] of picked) {
        const kind = attrs[column][1], key = [table + "id", "activityid"].includes(column) && kind === "uniqueidentifier";
        const v = key && id ? id : cell(table, column, n);
        if (v2) { out[name] = v2Shape(kind, v); continue; }
        const at = REFERENCE.includes(kind) ? "_" + column + "_value" : column;
        out[at] = v && v.id ? v.id : v;
        if (!annotated || v === null) continue;
        if (v.id) out[at + "@Microsoft.Dynamics.CRM.lookuplogicalname"] = v.to;
        if (v.id || kind !== "string") out[at + "@OData.Community.Display.V1.FormattedValue"] = v.id ? v.name : "text of " + v;
      }
      return out;
    }

    /* The request in the one form both protocols share. */
    function read(method, address, headers, body, adapted) {
      const m = ADDRESS.exec(address);
      if (!m) return null;
      const v2 = Boolean(m[2]), wrong = [], asked = { protocol: v2 ? "v2" : "v4", state: "read", wrong, misnamed: [], headers, ...(adapted ? { adapted } : {}) };
      const found = { v2, wrong, odata: asked, names: null, id: undefined, args: { server: m[1] } };
      try {
        const pages = /odata\.maxpagesize=(\d+)/i.exec(headers.prefer || "");
        if (!v2 && !["8", "9"].includes(m[3])) wrong.push("version " + m[3] + " of the Web API");
        if (!v2 && headers["x-http-method"]) wrong.push("X-HTTP-Method");
        if (pages) found.args["page size"] = Number(pages[1]);
        const path = (v2 ? /^(\w+)(?:\(guid'([^']*)'\))?$/ : /^(\w+)(?:\(([^()=]*)\))?$/).exec(decoded(m[4]).trim());
        if (!path && !v2 && /\)[^\/]/.test(decoded(m[4]))) wrong.push(m[4]);
        if (!path) stop("unread", "the address " + m[4] + " is not one this run reads");
        const name = path[1];
        found.table = Object.keys(tables).find((t) => (v2 ? t + "set" === name.toLowerCase() : tables[t].set === name));
        if (!found.table && v2) stop("unread", name + " is not a table of the target inventory");
        const override = String(headers["x-http-method"] || "").toUpperCase(), given = String(method).toUpperCase();
        const verb = v2 && given === "POST" && override ? override : given;
        found.act = { GET: "read", POST: "create", DELETE: "delete", [v2 ? "MERGE" : "PATCH"]: "update" }[verb];
        if (!found.act && !v2 && verb !== "PUT") wrong.push(verb);
        if (!found.act) stop("unread", "the method " + verb + " is not one this run reads");
        if (found.act === "update" && !v2 && headers["if-match"] !== "*") found.act = "update or create";
        asked.what = "OData " + found.act + " of " + (found.table || name + " (no entity set of the target)");
        if (path[2] !== undefined) {
          found.id = bare(path[2]);
          if (!found.id && v2) stop("refused", "guid'" + path[2] + "' holds no id");
          found.args.id = found.id || path[2];
          if (!v2 && /[{}]/.test(path[2])) { wrong.push(path[2]); found.args.id = path[2]; }
        }
        if (!found.table) { wrong.push(name); return found; }
        asked.table = found.table;
        if (adapted && limits.madeUp && tables[found.table].stale) stop("unread", tables[found.table].stale);
        if (found.act === "read") {
          const { names, ...rest } = query(m[5], found.table, v2, wrong, asked.misnamed);
          found.names = names;
          Object.assign(found.args, rest);
        } else {
          if (m[5]) stop("unread", "a write with a query option is not one this run reads");
          if (found.act !== "delete") found.args.change = change(found.table, v2, body, wrong, asked.misnamed);
        }
      } catch (e) {
        if (!e || !e.state) throw e;
        Object.assign(asked, e);
      }
      return found;
    }
    function answer(found, headers) {
      const { v2, table, act, id, names, args } = found;
      const reply = (status, statusText, value, extra) => ({ status, statusText, text: value === undefined ? "" : stringify(value), headers: extra || {} });
      const failed = (status, message) => reply(status, "Error", { error: { code: "0x1", message: v2 ? { lang: "en-US", value: message } : message } });
      if (set.absent) return failed(500, "stand-in failure");
      if (found.wrong.length) return failed(400, "the request names what the target does not have");
      const prefer = String(headers.prefer || ""), annotated = /include-annotations/.test(prefer), wants = /return=representation/.test(prefer);
      if (act === "read") {
        if (id) { const one = row(table, v2, names, id, 0, annotated); return reply(200, "OK", v2 ? { d: one } : one); }
        const most = set.kind === "empty" ? 0 : Math.min(2, args.top === undefined ? 2 : Number(args.top) || 0), list = [];
        for (let n = 0; n < most; n++) list.push(row(table, v2, names, null, n, annotated));
        if (v2) return reply(200, "OK", { d: { results: list, ...(args.count ? { __count: String(most) } : {}) } });
        return reply(200, "OK", { ...(args.count ? { "@odata.count": most } : {}), value: list });
      }
      if (act !== "create") return wants && act !== "delete" ? reply(200, "OK", row(table, v2, null, id, 0, annotated)) : reply(204, "No Content");
      const made = bare(guid("created")), at = args.server + "/" + tables[table].set + "(" + made + ")";
      if (v2) return reply(201, "Created", { d: row(table, v2, null, made, 0) }, { location: at });
      return wants ? reply(201, "Created", row(table, v2, null, made, 0, annotated), { "odata-entityid": at }) : reply(204, "No Content", undefined, { "odata-entityid": at });
    }
    /* *raw* is what the call was, for one that is no request of its own; *adapted* is whether the
       generated adapter sends it. */
    function serve(method, address, headers, body, async, raw, adapted) {
      const found = read(method, address, headers, body, adapted);
      if (!found) return null;
      let reply = null;
      if (found.odata.state === "read") {
        try { reply = answer(found, headers); } catch (e) {
          if (!e || !e.state) throw e;
          Object.assign(found.odata, e);
        }
      }
      const sent = String(method).toUpperCase() + " " + address, unread = found.odata.state !== "read";
      const exact = describe(raw || [sent, async, headers, body], []);
      const shown = unread ? { async, headers, body: body === undefined ? null : body } : { async, ...found.args };
      return { effect: { kind: "request", what: unread ? sent : found.odata.what, args: [describe(shown, [])], sent, odata: { ...found.odata, headers: describe(headers, []), call: callOf(headers, sent, body), raw: exact } }, reply };
    }
    /* The first OData address a call to other code passes, read as a request. */
    function passed(args) {
      let found = null;
      stringify(args, (key, value) => {
        if (!found && typeof value === "string" && value.length < 10000) found = read("GET", value, {}, undefined);
        return value;
      });
      return found && { protocol: found.odata.protocol, state: "passed", wrong: found.wrong, asks: found.odata.state === "read" ? { what: found.odata.what, args: [found.args] } : null };
    }
    /* What a form column or a parameter named like a column holds, by the column's type. */
    function typed(given) {
      const name = given.toLowerCase(), table = Object.keys(tables).find((t) => has(tables[t].attrs, name));
      if (!table) return "text of " + given;
      const kind = kindOf(table, name), v = cell(table, name, 0);
      if (REFERENCE.includes(kind)) return [{ id: "{" + v.id.toUpperCase() + "}", name: v.name, entityType: v.to, typename: v.to, type: "1" }];
      return kind === "datetime" ? new Date(v) : v;
    }
    return { serve, passed, typed, tables };
  })();
"""  # noqa: E501
"""The stand-in server's JavaScript, for the inside of the harness's ``standIn``."""
