---
status: accepted
---

# Node.js is an optional external tool for the side-by-side run

`crm inventory convert` rewrites JavaScript, and people finish the rest by hand. Nothing
showed that an edited script still does what the original did, short of clicking through
forms. Comparing the two means running them, and this CLI has no JavaScript engine. The
**side-by-side run** (`crm inventory compare-behavior`) therefore runs them in Node.js.
The owner approved Node as an optional external tool on 2026-12-23.

## Decision

- **Node is optional and external.** `crm` never installs, bundles or downloads it, and
  finds it on `PATH`. The harness uses Node's own modules only, so there is no npm install.
- **`convert` never needs it, and no gate depends on it.** No other verb looks for Node.
  `check-applied` and `verify` read neither the harness nor its report: a verification result
  can cite the evidence files, and `verify` checks their hashes as it does any file's.
- **Without Node the run proves nothing and says so.** The command writes the harness, the
  scripts and the case list, prints the command to run on another machine, warns on stderr
  and exits 0. No function is reported, so none can read `equal`.
- **The harness ships as text inside the package**, as the OData v2 adapter does, so the
  PyInstaller bundle does not change. The harness does the comparing, so a run on another
  machine writes the same report as a run by `crm`.
- **There is no security boundary.** Node's `vm` module separates global names, not trust:
  the scripts run with the rights of the user who runs the command. The help, the harness
  header and the docs say to run only code you trust.

- **2026-12-24, OData edits are compared by meaning
  ([#1440](https://github.com/Gharib89/crm/issues/1440)).** The harness holds a stand-in server that reads an
  OData v2 request and a Web API request into one form, by the target inventory's names, and answers both
  from the same made-up rows. Its v2 shapes are written apart from the generated adapter, so
  a fault in the adapter reads `different` too. A request it cannot read is never `equal`: the
  function reads `not_exercised` with the reason.
- **Planted faults stay in the harness's memory.** `cases.json` lists each as a splice, and no faulty script
  is written, so none can reach a convert output or a repository.

## Considered options

- **A JavaScript engine as a Python dependency.** Rejected: it changes the PyInstaller bundle
  on every platform, for one verb that most users never run.
- **A headless browser.** Rejected: a far larger tool to install, and the form API would still
  need a stand-in, because no org is touched.
- **Comparing the URL and body text of an OData edit.** Rejected: both change by design, so every
  converted call would read `different`.
- **Exit 1 without Node.** Rejected: exit 1 means a function reads `different`. A run that
  compared nothing warns instead, as `check-applied` does for `nothing_checked`.
