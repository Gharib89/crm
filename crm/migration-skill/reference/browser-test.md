# Browser test: prove a form script, ribbon command or site map entry

The test that a `form_script`, `ribbon_command` or `sitemap_entry` requirement
needs (`reference/verification.md`). The CLI drives no browser: the runner is
Playwright in a headed Chromium with a persistent profile, so the human signs in
once and the agent reuses that session. Proven on Dataverse online with an
`onload` handler; on-premises sign-in pages (NTLM, AD FS) are untested.

**Only a browser run passes these kinds.** A handler run outside the browser (a
Node harness, a mocked `Xrm`) proves the handler's logic, not that the target
loads the library and wires the event: record it as unit-test evidence for the
shared library, and record the requirement `blocked` with the reason "browser
test not run".

## 1. Preconditions

- The target passed the `whoami` check (`reference/verification.md`).
- The repaired component is deployed and published.
- The package's requirement `details` are in hand (a `form_script`'s libraries
  and handlers: event, function, attribute), and its expected behavior is
  known (`reference/verification.md`).
- For a `ribbon_command` or `sitemap_entry`, the label to click is known. Its
  `details` carry only the web resources, so read the control's label (ribbon)
  or the entry's title and the app id (site map) from the component's XML in
  the application source or the target.

Done when all four hold. A missing expected behavior or label goes back to the
user; for any other unmet precondition, record the requirement `blocked`,
naming it in `--error`, and stop.

## 2. Install the runner, outside the application repository

Run both commands in every session: they are idempotent, and a re-run finishes
at once when nothing is missing.

```sh
mkdir -p ~/.crm-browser/tool && cd ~/.crm-browser/tool
npm install playwright && npx playwright install chromium
```

Save this as `~/.crm-browser/tool/browser-test.mjs`. It exits 0 on pass, 1 on
fail, 2 on blocked (a bad URL or check file, the browser did not start, the
page did not load, or the sign-in did not finish within the window, 600 seconds
by default), and writes
`screenshot.png` and `console.log` to the output folder.

```js
// node browser-test.mjs <session-dir> <url> <output-dir> <check.mjs> [sign-in-seconds]
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [sessionDir, url, outDir, checkFile, waitS = '600'] = process.argv.slice(2);
let check, org;
try {
  check = (await import(pathToFileURL(resolve(checkFile)).href)).default;
  if (typeof check !== 'function') throw new Error(`${checkFile} has no default export function`);
  org = new URL(url).origin;
  mkdirSync(outDir, { recursive: true });
} catch (e) {
  console.log(`BLOCKED: runner setup: ${e.message.split('\n')[0]}`);
  process.exit(2);
}

const ctx = await chromium.launchPersistentContext(sessionDir, { headless: false }).catch((e) => {
  console.log(`BLOCKED: browser did not start: ${e.message.split('\n')[0]}`);
  process.exit(2);
});
const page = ctx.pages()[0] ?? (await ctx.newPage());
const log = [];
page.on('console', (m) => log.push(`[${m.type()}] ${m.text()}`));
page.on('pageerror', (e) => log.push(`[pageerror] ${e.message}`));

try {
  const loadErr = await page.goto(url, { timeout: Number(waitS) * 1000 }).then(() => null, (e) => e);
  if (!loadErr) console.log('WAITING: sign in (and finish MFA) in the browser window');
  const ready =
    !loadErr &&
    (await page
      .waitForFunction((o) => location.origin === o && !!window.Xrm?.Utility?.getGlobalContext, org, {
        timeout: Number(waitS) * 1000,
      })
      .then(() => true, () => false));
  if (!ready) {
    const why = loadErr ? `page did not load: ${loadErr.message.split('\n')[0]}` : 'sign-in not completed';
    console.log(`BLOCKED: ${why}`);
    process.exitCode = 2;
  } else {
    await check(page);
    await page.screenshot({ path: `${outDir}/screenshot.png` });
    console.log('PASS');
  }
} catch (e) {
  await page.screenshot({ path: `${outDir}/screenshot.png` }).catch(() => {});
  console.log(`FAIL: ${e.message}`);
  process.exitCode = 1;
} finally {
  writeFileSync(`${outDir}/console.log`, log.join('\n') + '\n');
  await ctx.close();
}
```

Done when `npx playwright install chromium` exited 0 and the script is saved.

## 3. Test each requirement

Write `<results folder>/checks/<requirement>.mjs`, exporting
`async (page) => {...}` that drives the page and asserts a visible result for
every handler the requirement lists, or for the control or entry step 1 found,
taken from its expected behavior. Run it:

```sh
node ~/.crm-browser/tool/browser-test.mjs ~/.crm-browser/session-<profile> \
  '<org url>/main.aspx?pagetype=entityrecord&etn=<entity>' \
  <results folder>/runs/<requirement> <results folder>/checks/<requirement>.mjs
```

Open a new record unless the expected behavior names an existing one; then add
`&id=<record id>`. Add `&appid=<app id>` when the entity lives in a specific app.

**The first run of a session signs the human in.** The session folder,
`~/.crm-browser/session-<profile>`, holds the signed-in browser profile with its
cookies: it stays outside the application repository and the results folder,
uncommitted and uncited. On the first run, start the command in the background;
when it prints `WAITING`, tell the human in one message: a browser window is
open on the target org; sign in with an account that can open the form or app
under test, finish MFA there, and nothing else is needed. The run continues on
its own once the page is back on the org with the client API loaded. Later runs
reuse the session until it expires.

The check, per kind:

- `form_script`, `onload`: opening the form fires it. Assert what the handler
  shows: `await page.getByText('<text>', { exact: true }).waitFor()`. Use
  `exact: true`: the form renders a notification's text twice (the banner and
  a screen-reader copy), and a loose match fails on the duplicate.
- `form_script`, `onchange`: change the attribute through its control on the
  form (`page.getByLabel('<field label>').fill(...)`, then press Tab), then
  assert the result. `onsave`: save from the command bar, then assert.
- `ribbon_command`: find the control by its label
  (`page.getByRole('menuitem', { name: '<label>' })`), click it, assert the
  result it should reach.
- `sitemap_entry`: open the app (`main.aspx?appid=<app id>`), click the
  navigation entry by its title, assert the page it lands on (heading or URL).

Only the `onload` check has run live. For every other check, a `FAIL` whose
screenshot shows the control never appeared is a check bug: fix the selector
and rerun before recording `fail`.

Done when every browser requirement of the package has a run that exited.

## 4. Save and record the evidence

Cite only the `screenshot.png` (the asserted state; it shows the signed-in
user's name) and `console.log` (the browser console, where a handler's own
errors land) the runner writes, as `reference/verification.md` says evidence is
cited. A Playwright trace records network traffic and browser storage, session
cookies included, so the runner records none. Before recording a log, run
`grep -inE 'cookie|bearer|token|eyJ|CrmOwinAuth|ReqClientId|ESTSAUTH' console.log`
(`eyJ` starts a JWT; the last three are Dataverse and Entra session cookie
names, which a logged `name=value` pair carries without the word "cookie") and
remove each line it prints.

Map the exit code to the result:

- `0`: `pass`, with both files as evidence.
- `1`: `fail`; put the `FAIL:` line in `--actual` and each console error in
  `--error`, and cite the screenshot.
- `2`, a crash (any other code), or no run (no human available, sign-in
  refused, the runner would not install): `blocked`, with the reason in
  `--error`, such as "browser test not run: the sign-in was not completed".

`--environment` is the `whoami` profile and org, even though the browser ran as
the signed-in human. Done when each browser requirement has its result and the
grep prints nothing for every cited log.
