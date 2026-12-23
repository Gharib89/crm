"""The Web API names a target migration inventory holds, and what it cannot answer.

`Names` answers whether a table, an entity set, a column or a navigation property exists in the
target org. An absent name is ``unknown`` only where the extract read everything that could hold
it. Where it did not (a table outside ``--solution``, stock components left out, a kind that was
not completely read, a field an older crm did not record), the answer is ``not_answered``, with
the reason. Names are case-sensitive, as the Web API is.

Six facts about the Web API that no record states were measured against the ``$metadata`` of a
Dataverse online org (2026-12-23, 59 tables): a lookup column is served as ``_<name>_value``; the
label columns (``<lookup>name``, ``<lookup>yominame``, ``<choice>name``, ``<lookup>type``) and the
party lists are not served; an activity table also serves the names of ``activitypointer``; a
many-to-many relationship of a table with itself has a second name, ``<schema>_referenced``; an
entity set recorded with capitals is served in lower case; and two text columns are also served as
``<name>_binary``.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from typing import Literal

from crm.core.inventory import Inventory
from crm.core.inventory_odata import OWNERS, Target

FOUND, UNKNOWN, NOT_ANSWERED = "found", "unknown", "not_answered"
_LOOKUPS = frozenset(("lookup", "customer", "owner"))
_LABELLED = _LOOKUPS | {
    "picklist", "state", "status", "boolean", "virtual", "entityname", "managedproperty"
}  # fmt: skip
"""The attribute types that carry a label column beside them."""
_OWNER = "owner"
_ACTIVITY = "activitypointer"
_BINARY = {"annotation": "documentbody_binary", "webresource": "content_binary"}
"""The columns served beside a text column that no attribute record names."""
_STALE = (
    "the target inventory records relationships of {} without their navigation property names:"
    " extract it again with a current crm (`crm inventory extract`)"
)
Use = Literal["query", "compared", "key", "body"]
"""Where a column name stands: a query, a query's comparison or order (which takes no navigation
property), an alternate key or a query function's ``PropertyName``, or a request body."""


@dataclass(frozen=True)
class Answer:
    """Whether the target holds a name; *table* is the table a found name leads to, if any."""

    state: str
    reason: str = ""
    table: str | None = None
    miscased: bool = False
    """The target holds the name in another case."""


def _label_column(name: str, kind: str, columns: Mapping[str, str]) -> bool:
    """True for a column that only shows another one's label or type."""
    if kind in ("string", "virtual"):
        return any(
            columns.get(name.removesuffix(end)) in _LABELLED
            for end in ("yominame", "name")
            if name.endswith(end)
        )
    return kind == "entityname" and columns.get(name.removesuffix("type")) in _LOOKUPS


class Names:
    """The names of the inventory *inv*, whose tables and columns *target* holds."""

    def __init__(self, inv: Inventory, target: Target) -> None:
        self._target = target
        self._sets = {e.set_name: t for t, e in target.entities.items() if e.set_name}
        self._sets |= {s.lower(): t for s, t in self._sets.items() if s.lower() not in self._sets}
        self._navs: dict[str, dict[str, str]] = {}
        """Each table's navigation properties and the table each leads to."""
        self._stale: set[str] = set()
        """The tables with a relationship recorded without its navigation property names."""
        for r in inv.records:
            if r.kind == "relationship":
                self._relationship({k: v for k, v in r.fields.items() if isinstance(v, str)},
                                   r.fields.keys())  # fmt: skip
        self._scope = ""
        if target.stock_left_out:
            self._scope = (
                "the target inventory was extracted without the stock components: extract it"
                " again with `crm inventory extract --include-system`"
            )
        elif inv.scope.mode == "solutions":
            self._scope = (
                "the target inventory was extracted with --solution, so it can lack a table or a"
                f" part of one that {', '.join(inv.scope.solutions)} does not hold: extract the"
                " whole org"
            )
        self._unread = {
            kind: f"the target inventory's {kind} records were not completely read"
            for kind in ("entity", "attribute", "relationship")
            if kind not in inv.coverage or inv.coverage[kind].status != "complete"
        }

    def _relationship(self, f: Mapping[str, str], recorded: Collection[str]) -> None:
        def add(table: str, nav: str, to: str) -> None:
            if nav:
                self._navs.setdefault(table, {})[nav] = to

        schema = f.get("schema_name", "")
        if f.get("type") == "many_to_many":
            one, two = f.get("entity1", ""), f.get("entity2", "")
            add(one, schema, two)
            add(two, schema if one != two else f"{schema}_referenced", one)
            return
        many, one = f.get("referencing_entity", ""), f.get("referenced_entity", "")
        add(many, f.get("navigation_property", ""), one)
        add(one, f.get("referenced_navigation_property", ""), many)
        if "navigation_property" not in recorded:
            self._stale.add(many)
        if "referenced_navigation_property" not in recorded:
            self._stale.add(one)

    def _lines(self, table: str) -> tuple[str, ...]:
        """The tables whose records together hold the names of *table*."""
        if table in OWNERS:
            return (table, _OWNER)
        if table != _ACTIVITY and self._own(table).get("activityid") == "uniqueidentifier":
            return (table, _ACTIVITY)
        return (table,)

    def _own(self, table: str) -> Mapping[str, str]:
        entity = self._target.entities.get(table)
        if entity is None:
            return {}
        if table == _OWNER:
            return {"ownerid": "uniqueidentifier"}
        return entity.attributes

    def _columns(self, table: str) -> dict[str, str]:
        return {c: kind for t in self._lines(table) for c, kind in self._own(t).items()}

    def _navigation(self, table: str) -> dict[str, str]:
        return {n: to for t in self._lines(table) for n, to in self._navs.get(t, {}).items()}

    def _absent(self, name: str, pool: Iterable[str], what: str, gaps: Iterable[str]) -> Answer:
        """The answer for a *name* that is not in *pool*; each of *gaps* could hide it."""
        near = next((p for p in sorted(pool) if p.casefold() == name.casefold()), None)
        if near is not None:
            why = f"names are case-sensitive: the target has `{near}`"
            return Answer(UNKNOWN, why, miscased=True)
        if gap := next((g for g in gaps if g), None):
            return Answer(NOT_ANSWERED, gap)
        return Answer(UNKNOWN, f"the target has no {what} of this name")

    def table(self, name: str) -> Answer:
        """Whether *name* is a table's logical name."""
        if name in self._target.entities:
            return Answer(FOUND, table=name)
        if name in self._sets:
            why = f"this is an entity set name; the table's logical name is `{self._sets[name]}`"
            return Answer(UNKNOWN, why)
        return self._absent(name, self._target.entities, "table", self._entity_gaps())

    def entity_set(self, name: str) -> Answer:
        """Whether *name* is an entity set."""
        if name in self._sets:
            return Answer(FOUND, table=self._sets[name])
        if name in self._target.entities:
            real = self._target.entities[name].set_name
            why = f"this is a table's logical name; its entity set is `{real}`"
            return Answer(UNKNOWN, why if real else "the target records no entity set for it")
        return self._absent(name, self._sets, "entity set", self._entity_gaps())

    def _entity_gaps(self) -> tuple[str, str]:
        """What could hide a table."""
        return self._scope, self._unread.get("entity", "")

    def _table_gaps(self, table: str, *kinds: str) -> list[str]:
        """What could hide a column or a navigation property (*kinds*) of *table*."""
        gaps = [self._unread.get(kind, "") for kind in kinds]
        if self._scope:
            gaps.append(self._scope)
        elif any(t not in self._target.entities for t in self._lines(table)):
            gaps.append(f"the target inventory does not hold all of `{table}`")
        if "relationship" in kinds and self._stale.intersection(self._lines(table)):
            gaps.append(_STALE.format(f"`{table}`"))
        return gaps

    def navigation(self, table: str, name: str) -> Answer:
        """Whether *name* is a navigation property of *table*."""
        navs = self._navigation(table)
        if name in navs:
            return Answer(FOUND, table=navs[name])
        entity = self._target.entities.get(table)
        if entity is not None and (own := entity.navigation.get(name)):
            spelled = ", ".join(f"`{n}`" for n in sorted(set(own.values())))
            return Answer(UNKNOWN, f"this is a column; its navigation property is {spelled}")
        return self._absent(name, navs, "navigation property", self._table_gaps(
            table, "relationship"))  # fmt: skip

    def navigation_anywhere(self, name: str) -> Answer:
        """Whether *name* is a navigation property of any table; found leads to no table."""
        everywhere = {n for navs in self._navs.values() for n in navs}
        if name in everywhere:
            return Answer(FOUND)
        gaps = [self._scope, self._unread.get("relationship", "")]
        if self._stale:
            gaps.append(_STALE.format("some tables"))
        if gap := next((g for g in gaps if g), None):
            return Answer(NOT_ANSWERED, gap)
        return self._absent(name, everywhere, "navigation property", ())

    def column(self, table: str, name: str, use: Use = "query") -> Answer:
        """Whether *name* is a column or navigation property of *table*, where *use* takes it.

        A query names a lookup column ``_<name>_value``, and an alternate key may use its own
        name too. A request body sets a lookup through its navigation property.
        """
        columns = self._columns(table)
        lookup = columns.get(name) in _LOOKUPS
        served = {
            f"_{c}_value" if kind in _LOOKUPS else c
            for c, kind in columns.items()
            if kind != "partylist" and not _label_column(c, kind, columns)
        }
        served.add(_BINARY.get(table, ""))
        navs = self._navigation(table)
        if name in navs and use != "compared":
            return Answer(FOUND, table=navs[name])
        if name in served or (lookup and use == "key"):
            return Answer(FOUND)
        if lookup and use == "body":
            return self.navigation(table, name)
        if lookup and use == "query":
            leads = self.navigation(table, name)
            if leads.state == NOT_ANSWERED:
                return leads
        if lookup:
            return Answer(UNKNOWN, f"a query reads this lookup as `_{name}_value`")
        if name in navs:
            return Answer(UNKNOWN, "this is a navigation property, not a column")
        if name in columns:
            return Answer(UNKNOWN, "the target has this column, but its Web API does not serve it")
        gaps = self._table_gaps(table, "attribute", "relationship")
        return self._absent(name, served | navs.keys(), "column", gaps)
