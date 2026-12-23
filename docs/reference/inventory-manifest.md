# Inventory manifest v6

A **migration inventory** is one extraction's descriptive record of an org's
customizations ([ADR 0032](../adr/0032-inventory-descriptive-contract-keyed-by-component-key.md)).
This page defines its format, `schema_version` 6, which the CRM 2011 path and
the v9 on-prem and cloud paths all emit. `crm inventory extract` writes one
on any profile: a `crm2011` profile over SOAP, a v9 on-prem or cloud profile
over the Web API ([How-to: inventory](../how-to/inventory.md)).

The format ships in the `crm` wheel as a JSON Schema (draft 2020-12),
`crm/schemas/inventory-manifest-v6.schema.json` (the standalone binaries leave
it out, since no command loads it; the v1 to v5 schemas stay beside it for old manifests), and as typed records with a
reader and writer in `crm/core/inventory.py` (`read_inventory`,
`parse_manifest`, `dump_manifest`, `SCHEMA_VERSION`). The reader checks the
contract without `jsonschema`, and it also checks the rules the schema cannot
express (marked "reader" below).

## Layout

```text
<inventory>/
  manifest.json
  artifacts/<kind>/<slug>-<hash>.<name>
```

`manifest.json` is UTF-8 JSON. Each raw artifact sits directly under
`artifacts/<kind>/`. Its file name is a readable slug of the component key, the
first 12 hex digits of a SHA-256 over the kind and the full key, and the
artifact's name within the record (`form.xml`, `fetch.xml`, `layout.xml`,
`content.js`, `workflow.xaml`). Two keys never share a file, even when they
slug alike. Records that share an ambiguous key add their source id to the hash
(`artifact_path(..., discriminator=<id>)`), or, with no source id (a ribbon), their
key fields' values as JSON, so each keeps its own file. The
reader refuses an artifact path that two records share.

## Header

| Field | Value |
|---|---|
| `schema_version` | `6` (the reader also takes `1` to `5`, see [Versioning](#versioning)) |
| `source.platform` | `crm2011`, `onprem` or `cloud` |
| `source.org_url` | the org's `http` or `https` URL, never with credentials in it |
| `source.organization_id` | the organization id, or `null` |
| `source.version` | the org's build or version string |
| `extracted_at` | when the extraction ran, an RFC 3339 date-time (`2026-11-04T10:00:00Z`); the only time field |
| `cli_version` | the `crm` version that wrote the manifest |
| `scope` | `{"mode": "org", "solutions": []}`, or `{"mode": "solutions", "solutions": [<unique name>...]}`; plus `"system": "excluded"` when stock components were left out (the default org-wide run). Absent or `"included"` means a full read (`--include-system`, or `--solution`). `"usage_read": true` when the run was made with `--with-usage` or `--with-fill-counts` (absent means no usage was read) |
| `publication` | `published`: extractors read the published customization only and never publish |

## Records

`records` holds one entry per component:

| Field | Value |
|---|---|
| `kind` | one of the kinds below |
| `key` | the component key, which decides matching across inventories |
| `id` | the source GUID, or `null`; informational, it never decides a match |
| `display_name` | the display name, or `null` |
| `origin` | `custom`, `system` or `unknown` |
| `managed` | `true`, `false` or `null` |
| `publication_state` | `published` or `unknown` |
| `fields` | the kind's normalized fields; the key fields below are required, others are the extractor's |
| `artifacts` | `[{path, content, sha256, normalized_sha256}]`, `content` being `text` or `binary` |
| `usage` | optional, written by `extract --with-usage` on `entity`, `plugin_assembly`, `plugin_type`, `step` and `process` records, and by `extract --with-fill-counts` on custom `attribute` records (signal `column_fill`): `{state, signal, value, as_of, reason}`. `state` is `used`, `unused` or `unknown`; `signal` names what was measured; `value` is an integer or `null`; `as_of` is when it was read; `reason` says why a state is `unknown`. A record with no `usage` was not read, which is not the same as `state: unknown`. A row is never `unused` because a record was absent: the probe failing or not answering for it gives `unknown` |

Two records with the same kind and key are **ambiguous**: both stay in the
manifest, and `Inventory.ambiguous()` reports them. Nothing picks one.

## Kinds and component keys

The key joins the kind's key fields, in the order below, with `|`. Each part
escapes `%` as `%25` and `|` as `%7C`, so different field values never give
one key. The code fields (`form_type`, `stage`, `mode`, `image_type`,
`category`, `dependency_type`) are the platform's integer codes, written in
decimal, which CRM 2011 and v9 share. Every other key field is a non-empty
string, and only the four fields the Notes column calls nullable may be
`null`, written as an empty part. The one other empty value is a reference to the
application ribbon or default sitemap (below). A
field holding another component's key (`plugin_type`, `step`, `member_key`,
`dependent_key`, `required_key`) nests it as one escaped part. The reader
refuses a record whose `key` differs from the key its fields give
(`component_key(kind, fields)`).

| Kind | Key fields | Notes |
|---|---|---|
| `entity` | `logical_name` | |
| `attribute` | `entity`, `logical_name` | |
| `relationship` | `schema_name` | |
| `global_option_set` | `name` | |
| `local_option_set` | `entity`, `attribute` | |
| `form` | `entity`, `form_type`, `name` | `form_type` is the `systemform.type` code (2 main, 5 mobile, 7 quick create, ...) |
| `view` | `entity`, `name` | can repeat, so watch for ambiguity |
| `web_resource` | `name` | |
| `plugin_assembly` | `name` | |
| `plugin_type` | `assembly`, `type_name` | one class name can be registered from two assemblies |
| `step` | `message`, `primary_entity`, `stage`, `mode`, `plugin_type`, `name` | `primary_entity` is `null` for a message with no entity |
| `step_image` | `step`, `alias`, `image_type` | |
| `process` | `category`, `primary_entity`, `name` | `category` is the `workflow.category` code; `primary_entity` is nullable |
| `solution` | `unique_name` | |
| `solution_membership` | `solution`, `member_kind`, `member_key` | `member_key` is `""` when `member_kind` is `ribbon` or `sitemap` and the member is the application ribbon or default sitemap |
| `dependency` | `dependent_kind`, `dependent_key`, `required_kind`, `required_key`, `dependency_type` | a key field is `""` on the same terms: its kind field is `ribbon` or `sitemap` and the component is the application ribbon or default sitemap |
| `ribbon` | `entity` | `null` is the application ribbon, key `""` (empty): no entity logical name is empty, so it never meets the ribbon of an entity named `application` |
| `ribbon_diff` | `entity` | the raw `RibbonDiffXml` of one entity (its logical name) or, with `null` and key `""` (empty), of the application: what the org's customizations layer over the stock ribbon, read from a solution export. Only a diff with content is a record (an empty skeleton or `<RibbonNotSupported/>` is not). Never stock. Artifact `ribbon-diff.xml`; see [Ribbon diffs](#ribbon-diffs) |
| `report` | `name` | one report: its RDL body is one text artifact (`report.rdl`), and `fields.data_provider` is `fetch`, `sql` or `unknown` (the classifier's answer over the body). The key is the report name; the source GUID is the record `id` and is never matched on. A same-name pair is `ambiguous` |
| `security_role` | `name` | a role of the root business unit only: each child business unit holds a copy of every role under the same name |
| `field_security_profile` | `name` | |
| `duplicate_rule` | `base_entity`, `name` | `base_entity` is the rule's `baseentityname` |
| `email_template` | `template_type`, `title` | `template_type` is the `templatetypecode`, the logical name of the entity the template is for. Artifact `body.xsl`, the body |
| `connection_role` | `name` | |
| `sla` | `name` | |
| `app_module` | `unique_name` | a model-driven app |
| `alternate_key` | `entity`, `schema_name` | the entity's logical name and the key's schema name. Read from the entity's metadata, so it follows its entity through `--solution` like an attribute; a platform-made key (`KeyForNoSqlEntityWithPKPartitionId`, `KeyForNoSqlEntityWithSecondaryKeyAndPartitionId`, `EntitySettingkey`) is stock |
| `environment_variable` | `schema_name` | the definition's schema name |
| `connection_reference` | `logical_name` | the `connectionreferencelogicalname` |
| `sitemap` | `unique_name` | `null` is the default sitemap, key `""` (empty), for the same reason: a sitemap named `default` keeps its own key |

### Fields beyond the key

`fields` may carry more normalized fields; a reader ignores the ones it does not
know. v1 defines three, so the source-map and packages slices can rely on them,
and the reader and the schema both check their shape when present:

| Kind | Field | Value |
|---|---|---|
| `form` | `libraries` | web resource names of the form libraries, in load order |
| `form` | `handlers` | `[{event, attribute, function, library, enabled}]`, `attribute` `null` for a form-level event |
| `process` | `activities` | plug-in type keys of the custom workflow activities the definition uses |
| `report` | `report_type`, `personal`, `custom`, `language` | the `reporttypecode` (1 Reporting Services, 3 link), `ispersonal`, `iscustomreport` and `languagecode` of the row |
| `report` | `data_provider` | `fetch`, `sql` or `unknown`; the schema checks the value |
| `report` | `data_provider_reason` | present only with `unknown`: one line saying why (the endpoint did not return a Reporting Services report's body, or the report has no RDL body) |
| `security_role` | `privileges` | each privilege the role holds, by privilege name, to its `privilegedepthmask`: 1 user, 2 business unit, 4 parent: child business units, 8 organization |
| `field_security_profile` | `permissions` | each secured column the profile grants, as `<entity>.<attribute>`, to `{read, create, update}` (`canread`, `cancreate`, `canupdate`: 0 not allowed, 4 allowed) |
| `duplicate_rule` | `matching_entity`, `state`, `status`, `case_sensitive`, `exclude_inactive` | the `matchingentityname`, `statecode` (0 inactive, 1 active), `statuscode` (0 unpublished, 1 publishing, 2 published), `iscasesensitive` and `excludeinactiverecords` of the rule |
| `duplicate_rule` | `conditions` | `[{base_attribute, matching_attribute, operator, operator_param, ignore_blank}]`, one per condition row (`operator` is the `operatorcode`) |
| `email_template` | `subject`, `language`, `personal` | the `subject` as stored (an XSL stylesheet), `languagecode` and `ispersonal` |
| `connection_role` | `category`, `state` | the role's `category` option value and `statecode` |
| `sla` | `primary_entity`, `sla_type`, `sla_version`, `default`, `applicable_from`, `state` | `primary_entity` is the logical name of the entity whose `primaryentityotc` (an object type code, assigned per org for a custom entity) the SLA holds; then the `slatype`, `slaversion`, `isdefault`, `applicablefrom` and `statecode` of the SLA |
| `app_module` | `name`, `client_type`, `state` | the app's display `name`, `clienttype` and `statecode` |
| `alternate_key` | `columns` | the logical names of the key's columns (`KeyAttributes`), in key order |
| `environment_variable` | `display_name`, `type`, `default_value` | the `displayname`, `type` option value and `defaultvalue`; the org's current value (`environmentvariablevalue`) is not read, since it is set per environment and a text variable can hold a credential |
| `connection_reference` | `display_name`, `connector` | the `connectionreferencedisplayname` and `connectorid` |

### Attribute facets

An `attribute` record also carries the facets its type defines (the table's Types
column), so a column can be rebuilt as the source has it. Each is optional: another
type omits it even where the metadata carries a value, and the same keys and units come
from CRM 2011 and from v9 and Dataverse online. The schema types them; a reader ignores
any it does not know, so adding them needed no `schema_version` bump.

| Field | Value | Types |
|---|---|---|
| `max_length` | integer | String, Memo |
| `format` | the type's `Format` enum name (`Text`, `TextArea`, `DateOnly`, ...) | String, Memo, Integer, DateTime |
| `default_value` | a boolean, or a picklist's `DefaultFormValue` integer (`-1` is no default) | Boolean, Picklist |
| `precision` | integer | Decimal, Money, Double |
| `min_value`, `max_value` | number; a whole value is an integer on both platforms | Decimal, Money, Integer, Double |
| `option_set_global` | boolean: whether the option set is a global one | Picklist |

A source that returns nothing for a facet leaves it out; there is no `null`.
`inventory diff` compares a facet only where **both** manifests recorded it, so
a manifest extracted before they existed does not read every column as changed. Both
sides carrying it and differing is a `fields.<name>` change, `fields.max_length`
for a changed length.

### Form activation

A v9 or Dataverse extract records whether a `form` is active as the boolean
`fields.active`, read from `systemform.formactivationstate`. A source that does not
return the column (a CRM 2011 extract, one written before this field existed, or a row
with a null value) records none: the form's activation is not read. The field is optional,
so adding it needed no `schema_version` bump, and `inventory diff` skips it where only one
side recorded it, so a missing value is never a difference or agreement. Both sides
carrying it and differing is a `fields.active` change.

### Entity set name

A v9 or Dataverse extract records the server's `EntitySetName` as `entity_set_name`
on each `entity` record (the Web API collection name, `accounts` for `account`); an
entity whose set name the server returns empty records none. A CRM 2011 extract
records none: the platform has no Web API. `inventory convert --target-inventory`
reads it to resolve an OData v2 call and never derives a set name by pluralising. The
field is optional and free-form, so adding it needed no `schema_version` bump, and
`inventory diff` skips it where only one side recorded it, so an older extract does
not read every entity as changed. Both sides carrying it and differing is a
`fields.entity_set_name` change.

### Write metadata

A v9 or Dataverse extract records four more fields. `inventory convert
--target-inventory` reads the first three to translate an OData v2 write body for the
Web API, and `inventory check-edit` reads the two of a relationship:

| Kind | Field | Value |
|---|---|---|
| `attribute` | `schema_name` | the attribute's `SchemaName`, the spelling an OData v2 body uses |
| `attribute` | `date_behavior` | DateTime only: the `DateTimeBehavior` value (`UserLocal`, `DateOnly`, `TimeZoneIndependent`) |
| `relationship` | `navigation_property` | one-to-many only: the referencing entity's navigation property, the name a Web API body binds the lookup through (`parentcustomerid_account`); `null` where the server returns none |
| `relationship` | `referenced_navigation_property` | one-to-many only: the referenced entity's collection navigation property (`contact_customer_accounts`), which is not always the relationship's schema name; `null` where the server returns none |

A CRM 2011 extract records none of them. Each is optional, so adding them needed
no `schema_version` bump, and `inventory diff` skips each where only one side
recorded it. A target inventory extracted before the first three leaves a write to
manual review, with a reason that says to re-extract it. One extracted before a
relationship field makes `check-edit` read a name it does not find on that table as
`not_answered`, with the same advice.

## Kind coverage

`coverage` maps each kind to `{status, pages, records, truncated, errors}`.
`status` is `complete`, `partial`, `unsupported` or `failed`. Rules:

- A truncated read is never `complete` (schema and reader).
- Every kind that has a record has a coverage entry (reader).
- `records` equals the number of records of that kind in the manifest (reader).
- A v6 manifest has a coverage entry for `sla`, `app_module`, `alternate_key`,
  `environment_variable` and `connection_reference` (schema; the reader adds them to an older
  one, see v5 to v6). A CRM 2011 run records each `unsupported` with the error
  `not read: CRM 2011 has no <kind> component`, and issues no read for it.
- A v5 or v6 manifest has a coverage entry for `security_role`, `field_security_profile`,
  `duplicate_rule`, `email_template` and `connection_role` (schema; the reader adds them
  to an older one, see v4 to v5).
- A v4 to v6 manifest has a `report` coverage entry (schema; the reader adds it to an older one,
  see v3 to v4). It is `complete` when every report row was read: a report whose body
  the endpoint did not return is one extraction gap, not a partial kind, and the coverage
  is `partial` or `failed` only when reading the rows themselves faulted.

Equal counts never prove two orgs equivalent: compare coverage first.

## Extraction gaps

`gaps` lists what the source cannot expose, as `{kind, key, description,
reason}`. `kind` may be `null`, and each entry names a `key` or a
`description`. A `ribbon`, `ribbon_diff` or `sitemap` gap names the application ribbon, the application
ribbon diff or the default sitemap with the key `""`; no other kind may. Typical gaps are an assembly registered on disk or in the GAC,
an ISV page, an external integration, the shared data sources of SSRS reports (no component
named), a Reporting Services report whose RDL body the endpoint did not return (a `report`
gap naming its key, with the same reason as the record's `data_provider_reason`), and a kind
whose rows carry no `ismanaged`, kept whole by the default scope (duplicate rules on CRM 2011
and on-prem v9, whose rule table has no `ismanaged` or `solutionid`).

## Normalization

- A text artifact's `normalized_sha256` hashes its bytes with a leading UTF-8
  BOM stripped and CRLF converted to LF. `sha256` always hashes the raw bytes.
- A binary artifact uses the raw hash for both (reader).
- A ribbon artifact's `normalized_sha256` hashes a canonical form of its XML
  instead: the children of `EnableRules`, `DisplayRules` and
  `CommandDefinitions` are put in a fixed order (by tag, `Id`, then full
  canonical content, since sibling `Id`s repeat), so a server that returns the
  same ribbon with those siblings reordered keeps one hash. Elements elsewhere
  keep their order, and a ribbon that does not parse as XML falls back to the
  text rule above. The artifact file and `sha256` stay as the server sent them.
  This is an ordinary v1 normalization rule, not a schema bump: a manifest
  written before it hashes its ribbons by the text rule, so one diff of an old
  extract against a new one reports its ribbons `changed`.
- No other artifact kind has XML canonicalization; it is deferred to a later
  schema version.
- `dump_manifest` sorts records by kind, then key, then content, artifacts by
  path and gaps by content, and writes sorted JSON keys. Two extractions of an
  unchanged org differ only in `extracted_at`.

## Versioning

`schema_version` is an integer that changes only on a breaking change; an
additive field keeps the version. A reader refuses an unknown `schema_version`
with an error naming the versions it reads (`1, 2, 3, 4, 5 and 6`), before it reads anything
else, and ignores fields it does not know.

**Usage (#1095).** `record.usage` and `scope.usage_read` are optional and additive, so
`schema_version` stays as it was: a manifest written without `--with-usage` is byte-identical
to before, and a reader that ignores unknown fields reads one with usage.

**v1 to v2 (#1070).** v1 keyed the application ribbon `application` and the
default sitemap `default`, names an entity or a sitemap can hold, so two records
shared one key. v2 keys both `""`, the one part no entity logical name or
sitemap unique name can be. `schema_version` 2 is the only change, and it is a
break because a v2 record may carry an empty `key`, which the v1 schema forbids.
The reader accepts v1 and upgrades it on read: a `ribbon` record whose
`fields.entity` is null, or a `sitemap` record whose `fields.unique_name` is
null, takes key `""`, decided by the field and not by the old key, so a v1
manifest that holds the collision upgrades to distinct keys. The result reads as
v2, so `diff` pairs a v1 manifest with a v2 one. A v1 gap keyed `application` or
`default` is re-keyed to `""`, and gains a twin instead where the key is ambiguous (the
original stays, since it may name an entity's ribbon or a named sitemap). A v1 record that is neither of
those keeps its key. A v1 `solution_membership` or `dependency` row that references
the application ribbon or default sitemap (its `member_key`, `dependent_key` or
`required_key` `application` or `default`) is re-keyed to `""` too, unless the manifest
also holds an entity `application` ribbon or a sitemap named `default`: the row cannot
say which of the two it meant, so it keeps the v1 reference and does not pair with its
v2 twin in a diff. A v1 null ribbon or sitemap keyed by any other name is
refused. One consequence: artifact file names are derived from the key, so a
v2 extraction names these two files `component-<hash>` where a v1 one named
them `application-<hash>` and `default-<hash>`; `diff` pairs a record's
artifacts by their name within the record (`ribbon.xml`), not by path, so it is
unaffected.

**v2 to v3 (#1100).** v3 adds the `ribbon_diff` kind, with a coverage entry for it, and
the matching `gaps[].kind`. A v2 record never changes, but a v2 manifest has no
`ribbon_diff` coverage and the v3 schema requires one, so the version moves. The reader
accepts v1 and v2 and upgrades them on read: it adds `ribbon_diff` coverage `unsupported`
with the error `not read: a schema_version N extraction predates the ribbon_diff kind`, so a
diff or an assessment reads the kind as not extracted and never as an empty, complete one.

**v3 to v4 (#1205).** v4 adds the `report` kind, with a coverage entry for it, and the matching
`gaps[].kind`. A v3 record never changes, but a v3 manifest has no `report` coverage and the v4
schema requires one, so the version moves. The reader accepts v1, v2 and v3 and upgrades them on
read: it adds `report` coverage `unsupported` with the error `not read: a schema_version N
extraction predates the report kind`, so a diff or an assessment reads the kind as not extracted
and never as an empty, complete one. The v1, v2 and v3 schema files stay for old manifests.

**v4 to v5 (#1340).** v5 adds the `security_role`, `field_security_profile`,
`duplicate_rule`, `email_template` and `connection_role` kinds, with a coverage entry for
each, and the matching `gaps[].kind`. A v4 record never changes, but a v4 manifest has none of
the five coverage entries and the v5 schema requires them, so the version moves. The reader
accepts v1 to v4 and upgrades them on read: it adds each kind's coverage `unsupported` with the
error `not read: a schema_version N extraction predates the <kind> kind`, so a diff or an
assessment reads the kind as not extracted and never as an empty, complete one. The v1 to v4
schema files stay for old manifests.

**v5 to v6 (#1344).** v6 adds the `sla`, `app_module`, `alternate_key`,
`environment_variable` and `connection_reference` kinds, with a coverage entry for each, and
the matching `gaps[].kind`. A v5 record never changes, but a v5 manifest has none of the five
coverage entries and the v6 schema requires them, so the version moves. The reader accepts v1
to v5 and upgrades them on read: it adds each kind's coverage `unsupported` with the error
`not read: a schema_version N extraction predates the <kind> kind`. The v1 to v5 schema files
stay for old manifests.

## Ribbon diffs

A `ribbon_diff` record is read from a solution export (`ExportSolution`), not from the
ribbon reads: the export's `customizations.xml` holds the application's `RibbonDiffXml` and
one per entity, which is the customization (the `ribbon` record is the merged ribbon). A
run exports the **Default** solution for the whole org, or each `--solution` it names, in
order; the first solution to hold an entity's diff wins. The zip is streamed to disk,
read once and deleted, and the export call waits up to 30 minutes (measured on a CRM 2011
org: 258 s and 88 MB for the Default solution).

The Web API (Dataverse online and on-prem v9) refuses to export the Default solution, so a
whole-org run on a cloud or on-prem v9 profile rebuilds one diff per entity from the
unmanaged rows of the `ribbondiffs` and `ribboncommands` tables (`CustomActions` and
`CommandDefinitions` only, no managed diff): `ribbon_diff` coverage is `partial` with a
gap saying what is not read, and `unsupported` (with the reason) only if a table read
faults. A `--solution` run reads the named solutions'. A managed solution cannot be
exported either, so each one named is a `ribbon_diff` gap with a one-line reason (the
server's fault is never recorded), and the kind is `unsupported` when every named solution
is managed. A failed export is `failed`, or `partial`
where some solutions read, never `complete`; a re-run resumes it from its checkpoint.

## What the existing read paths give an extractor

For each kind, the v9/cloud read path an extractor can reuse today and what it
lacks. Measured from the code in #1048. The CRM 2011 path reads through
`crm/core/legacy_reads.py` (`crm legacy metadata` and `crm legacy components`),
which pages every FetchXML read to its last page.

| Kind | Reusable read path (v9/cloud) | Lacks |
|---|---|---|
| entity | `metadata.list_entities` (`crm metadata entities`) | the GUID (`MetadataId` is not selected); `entity_info` has it per entity |
| attribute | `metadata.list_attributes` (`crm metadata attributes`) | nothing for v1 (it selects `MetadataId`) |
| relationship | `relationships.list_relationships` (`crm metadata relationships`) | the GUID |
| global option set | `optionsets.list_optionsets` (`crm metadata list-optionsets`) | the GUID; `get_optionset` has it per set |
| local option set | `metadata.picklist_options` (`crm metadata picklist`), per attribute | a list reader |
| form | `forms.read_entity_forms` (`crm form list`), form XML via `crm form export` | reads main forms only unless `--all` or `--type` |
| form event handlers | `forms.list_form_handlers` (`crm form list-handlers`) | handler rows carry no id |
| form libraries | none | a list reader (libraries appear only on handler rows) |
| saved view | `views.read_entity_views` (`crm view list`) | public views only; fetch and layout XML are read but not returned |
| web resource | `webresource.list_webresources` (`crm webresource list`), content via `crm webresource get` | the GUID in the list |
| plug-in assembly | none | a list reader (only register and unregister exist) |
| plug-in type | `plugin.list_types` (`crm plugin list-types`) | nothing for v1 |
| SDK message processing step | `plugin.find_step` (one step by exact name) | a list reader |
| step image | `plugin.find_step_image` (one image by step and alias) | a list reader |
| process | `workflow.list_workflows` (`crm workflow list`), XAML via `crm workflow export` | definitions only (`type=1`), which is what v1 wants |
| custom workflow activity | `workflow.assess_workflow_migrations` (`crm workflow migration-assess`) scans XAML | a list reader; its read caps at 100 pages and says nothing when it stops |
| solution | `solution.list_solutions` (`crm solution list`) | nothing for v1 |
| solution membership | `solution.solution_components` (`crm solution components`) | the `solutioncomponentid` (it returns `objectid`) |
| dependency | `dependencies.retrieve_dependencies` (`crm metadata dependencies`) | reads one page only, and covers four kinds (entity, attribute, option set, relationship) |
| ribbon | `ribbon.retrieve_entity_ribbon` and `retrieve_application_ribbon` (`crm ribbon export`) | nothing for v1 (a ribbon has no GUID) |
| report | `report.list_reports` (`crm report list`), the RDL body via `crm report get`; the extractor reads the `report` entity by FetchXML (`RetrieveMultiple` on CRM 2011) with the body in small pages | a body-less Reporting Services row reads `unknown` |
| security role | `security.list_roles` (`crm security list-roles`), privileges via `security.get_role_privileges` | privileges are read one role at a time; the extractor reads `role` and `roleprivileges` by FetchXML, root business unit only |
| field security profile | `fieldsec.list_profiles` (`crm fieldsec list`), permissions via `fieldsec.get_profile` (`crm fieldsec get`) | permissions are read one profile at a time; the extractor reads `fieldsecurityprofile` and `fieldpermission` by FetchXML |
| duplicate rule | `dup.list_rules` (`crm dup list`), conditions via `dup.get_rule` (`crm dup get`) | conditions are read one rule at a time; the extractor reads `duplicaterule` and `duplicaterulecondition` by FetchXML |
| email template | none | a list reader; the extractor reads `template` by FetchXML |
| connection role | none (`crm connectionrole` creates, scopes and matches only) | a list reader; the extractor reads `connectionrole` by FetchXML |
| SLA | none (`crm sla` creates and activates only) | a list reader; the extractor reads `sla` by FetchXML |
| model-driven app | none (`crm app` builds and edits only) | a list reader; the extractor reads `appmodule` by FetchXML |
| alternate key | `crm metadata keys` (one entity) | the extractor takes `Keys` from the per-entity metadata read it already makes |
| environment variable | none | a list reader; the extractor reads `environmentvariabledefinition` by FetchXML |
| connection reference | none | a list reader; the extractor reads `connectionreference` by FetchXML |
| ribbon diff | none (`ExportSolution` and `customizations.xml`: `ribbon_diff.read_ribbon_diffs`; online whole-org: the `ribbondiffs` and `ribboncommands` tables, `ribbon_diff.rebuild_ribbon_diffs`) | nothing |
| sitemap | none (`sitemap._load` reads one by id, for edits) | a list reader |

Two more limits apply across kinds:

- `D365Backend.get_collection(max_pages=N)` stops at the cap and returns the
  rows it has with no truncation signal, so a capped read looks complete. An
  extractor must detect the cap itself to record `truncated`. Metadata list
  endpoints (`EntityDefinitions` and the rest) return their full set in one
  response, so they do not page.
- `solution export-spec` is not a source for a migration inventory: it is apply-seedable
  only ([ADR 0019](../adr/0019-export-spec-apply-seedable-invariant.md)). It
  skips plug-ins and processes, and reads main forms only, so other forms drop
  out without a skipped entry. `org brief` is a capped summary (name lists
  capped at 200, the workflow total read from one page), not a migration
  inventory.
