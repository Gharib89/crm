"""Browser XSLT in web resources (#1437), through `crm inventory assess`.

Edge 159 and Chrome 159 have no `XSLTProcessor` and no `transformNode`, and show the XML tree in
place of a page whose prolog applies an XSL stylesheet. Which instructions a browser applied
was read off Chrome 157, the last version tried that still had XSLT.
"""

# pyright: basic

from __future__ import annotations

import json
import time
from pathlib import Path

import pytest
from click.testing import CliRunner

from crm.cli import cli
from crm.core import inventory as inv
from crm.core import inventory_assess as assess
from crm.tests.test_inventory_convert import ORG, _record

PROCESSOR = "web-resource-xslt-processor"
TRANSFORM_NODE = "web-resource-transform-node"
APPLIED = "web-resource-xml-stylesheet-xsl"
STYLESHEET = "web-resource-xsl-stylesheet"
RULES = {PROCESSOR, TRANSFORM_NODE, APPLIED, STYLESHEET}
XSL_NS = 'xmlns:xsl="http://www.w3.org/1999/XSL/Transform"'
PI = '<?xml-stylesheet type="text/xsl" href="s.xsl"?>'
HTML, SCRIPT, XML, XSL = 1, 3, 4, 9


def _assess(tmp_path: Path, content: str, code: int, target: str = "online") -> dict:
    """Findings of one web resource by rule id: class, reason and [line, column] locations."""
    folder = tmp_path / "inv"
    folder.mkdir()
    record = _record("new_/item", content, folder, code=code, ext="txt")
    manifest = inv.Inventory(
        schema_version=inv.SCHEMA_VERSION,
        source=inv.Source("crm2011", ORG, None, "5.0.9690.4376"),
        extracted_at="2026-12-23T10:00:00Z",
        cli_version="1.129.8",
        scope=inv.Scope("org", ()),
        publication="published",
        records=(record,),
        coverage={"web_resource": inv.KindCoverage("complete", 1, 1, False, ())},
        gaps=(),
    )
    (folder / inv.MANIFEST_NAME).write_text(inv.dump_manifest(manifest), encoding="utf-8")
    out = tmp_path / "findings.json"
    args = ["--json", "inventory", "assess", str(folder), "--target", target, "--out", str(out)]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    data = json.loads(out.read_text(encoding="utf-8"))
    return {
        f["rule"]: (
            f["class"],
            f["reason"],
            [[at["line"], at["column"]] for at in (f["evidence"] or {}).get("locations", [])],
        )
        for f in data["findings"]
    }


@pytest.mark.parametrize("target", ["online", "onprem-9.1"])
@pytest.mark.parametrize(
    ("rule", "cls", "code", "content", "at"),
    [
        (PROCESSOR, "blocker", SCRIPT, "var a;\nvar p = new XSLTProcessor();\n", [2, 13]),
        (TRANSFORM_NODE, "blocker", SCRIPT, "var a;\nx = doc.transformNode(s);\n", [2, 8]),
        (PROCESSOR, "blocker", HTML, "<p>\n<script>\nnew XSLTProcessor();</script>", [3, 5]),
        (APPLIED, "blocker", XML, f'<?xml version="1.0"?>\n{PI}\n<r/>', [2, 1]),
        (STYLESHEET, "deprecated", XSL, f"<xsl:stylesheet\n {XSL_NS}/>", [2, 2]),
    ],
    ids=["processor", "transform-node", "page", "applied", "stylesheet"],
)
def test_each_pattern_is_flagged_with_its_line_on_both_targets(
    tmp_path, target, rule, cls, code, content, at
):
    assert _assess(tmp_path, content, code, target) == {rule: (cls, None, [at])}


@pytest.mark.parametrize(
    ("code", "content"),
    [
        (SCRIPT, "// new XSLTProcessor()\n/* d.transformNode(s) */\n"),
        (SCRIPT, "var s = 'new XSLTProcessor()' + \"d.transformNode(s)\";\n"),
        (SCRIPT, "var s = `XSLTProcessor ${1} d.transformNode(s)`;\n"),
        (SCRIPT, "var r = /XSLTProcessor/;\n"),
        (SCRIPT, "new MyXSLTProcessor(); d.transformNodes();\n"),
        (HTML, "<!-- <script>new XSLTProcessor();</script> -->"),
        (HTML, "<script>// new XSLTProcessor()\nvar s = 'd.transformNode(s)';</script>"),
        (HTML, "<p title='XSLTProcessor'>XSLTProcessor and d.transformNode(s)</p>"),
        (HTML, "<script type='text/template'>new XSLTProcessor()</script>"),
        (HTML, "<script>new XSLTProcessor()"),
        (HTML, "<script src='x.js'>new XSLTProcessor()</script>"),
        (HTML, f"{PI}<html><body>x</body></html>"),
        (XML, f"<!-- {PI} -->\n<r/>"),
        (XML, f"<r><![CDATA[{PI}]]></r>"),
        (XML, f"<r>{PI}</r>"),
        (XML, f"<!DOCTYPE r [<!-- {PI} -->]><r/>"),
        (XML, '<?xml-stylesheet-x type="text/xsl" href="s.xsl"?><r/>'),
        (XML, """<?xml-stylesheet type="text/css" title=' type="text/xsl"'?><r/>"""),
        (HTML, '<a onclick="f(&quot;XSLTProcessor&quot;)">x</a>'),
        (HTML, "<textarea><script>new XSLTProcessor()</script></textarea>"),
        (HTML, "<xmp><script>new XSLTProcessor()</script></xmp>"),
        (HTML, "<noscript><script>new XSLTProcessor()</script></noscript>"),
        (HTML, "<iframe src='a.htm'><a onclick='new XSLTProcessor()'>x</a></iframe>"),
        (HTML, "<a onclick='c()' onclick='new XSLTProcessor()'>x</a>"),
        (XML, '<?xml-stylesheet type="text/css" href="s.css"?><r/>'),
        (XML, '<?xml-stylesheet href="s.xsl"?><r/>'),
        (XML, '<?xml-stylesheet type="text/xsl" href="s.xsl" alternate="yes"?><r/>'),
        (XSL, f"<!-- {XSL_NS} --><r/>"),
    ],
)
def test_the_same_text_outside_live_code_is_not_flagged(tmp_path, code, content):
    assert not RULES & _assess(tmp_path, content, code).keys()


@pytest.mark.parametrize(
    ("content", "column"),
    [
        ("var s = `é ${new XSLTProcessor()}`;", 18),
        ("var s = 'é//'; new XSLTProcessor();", 20),
        ("/* é */ window.XSLTProcessor;", 16),
    ],
    ids=["template-substitution", "after-string", "after-comment"],
)
def test_live_code_beside_a_string_or_comment_is_flagged_at_its_column(tmp_path, content, column):
    assert _assess(tmp_path, content, SCRIPT) == {PROCESSOR: ("blocker", None, [[1, column]])}


@pytest.mark.parametrize(
    "content",
    [
        '<a onclick="new XSLTProcessor()">x</a>',
        "<a href='javascript:new XSLTProcessor()'>x</a>",
        "<a onclick='new XSLTProcessor()' onclick='c()'>x</a>",
        "<a onclick=run('a',XSLTProcessor)>x</a>",
        "<!-- a --!><script>new XSLTProcessor()</script>",
        "<!--><script>new XSLTProcessor()</script>",
        "<style><!-- a{}</style><script>new XSLTProcessor()</script>",
        "<a onclick='// c&#10;new XSLTProcessor()'>x</a>",
        "<svg><a xlink:href='javascript:new XSLTProcessor()'>x</a></svg>",
        "<svg><title/><style /></svg><script>new XSLTProcessor()</script>",
        "<iframe onload='new XSLTProcessor()'></iframe>",
        "<iframe></iframe><script>new XSLTProcessor()</script>",
        "<script type=module>new XSLTProcessor()</script>",
        "<p don't><script>new XSLTProcessor()</script><p title='x'>",
        "<SCRIPT TYPE='text/jscript'>new XSLTProcessor()</SCRIPT >",
        "<script><!--\nnew XSLTProcessor()\n//--></script>",
    ],
)
def test_every_place_a_page_runs_script_from_is_read(tmp_path, content):
    assert _assess(tmp_path, content, HTML).keys() == {PROCESSOR}


@pytest.mark.parametrize(
    "instruction",
    [
        "<?xml-stylesheet type='text/xsl' href='s.xsl'?>",
        '<?xml-stylesheet\n href="s.xsl?v=1"\n type = "text/xml" ?>',
        """<?xml-stylesheet title=' alternate="yes"' type="text/xsl" href="s.xsl"?>""",
        '<?xml-stylesheet type="application/xml" href="s.xsl"?>',
        '<?xml-stylesheet type="application/xhtml+xml" href="s.xsl"?>',
        '<?xml-stylesheet type="application/rss+xml" href="s.xsl"?>',
        '<?xml-stylesheet type="application/atom+xml" href="s.xsl"?>',
    ],
)
def test_every_type_a_browser_applied_as_xsl_is_flagged(tmp_path, instruction):
    assert _assess(tmp_path, f"{instruction}<r/>", XML) == {APPLIED: ("blocker", None, [[1, 1]])}


def test_a_match_only_in_a_script_that_does_not_parse_is_unknown(tmp_path):
    """A broken file leaves no way to tell a string from code, so it must not read `clear`."""
    found = _assess(tmp_path, "var s = 'new XSLTProcessor()';\nfunction ( {{\n", SCRIPT)
    assert found[PROCESSOR][0] == "unknown"
    assert "does not parse" in found[PROCESSOR][1]


def test_a_repeated_attribute_moves_no_later_column(tmp_path):
    page = "<a onclick='a()' href='javascript:b()' onclick='c()'>x</a><script>new XSLTProcessor()"
    found = _assess(tmp_path, page + "</script>", HTML)
    assert found == {PROCESSOR: ("blocker", None, [[1, page.index("XSLT") + 1]])}


def test_an_entity_for_a_newline_moves_no_later_line(tmp_path):
    page = "<a onclick='a(&#10;)'>x</a><script>new XSLTProcessor()</script>"
    found = _assess(tmp_path, page, HTML)
    assert found == {PROCESSOR: ("blocker", None, [[1, page.index("XSLT") + 1]])}


def test_an_operator_written_as_entities_parses(tmp_path):
    """A handler that reads as broken would turn the comment into an `unknown`."""
    handler = "if (a &amp;&amp; b &gt;&#61; c) go() /* XSLTProcessor */; d.transformNode(s)"
    page = f'<a onclick="{handler}">x</a>'
    column = page.index("transformNode")
    assert _assess(tmp_path, page, HTML) == {TRANSFORM_NODE: ("blocker", None, [[1, column]])}


@pytest.mark.parametrize("subset", ['<!ENTITY a "<b>]x</b>">', "<?a don't?>", "<!-- don't -->"])
def test_an_instruction_after_a_doctype_that_holds_markup_is_flagged(tmp_path, subset):
    doctype = f"<!DOCTYPE r [{subset}]>"
    assert _assess(tmp_path, f"{doctype}{PI}<r/>", XML).keys() == {APPLIED}


@pytest.mark.parametrize(("code", "rule"), [(XML, APPLIED), (XSL, STYLESHEET)])
def test_text_with_nul_between_its_characters_is_unknown(tmp_path, code, rule):
    """What a UTF-16 file reads as."""
    cls, reason, _ = _assess(tmp_path, "\0".join(f"{PI}<r {XSL_NS}/>"), code)[rule]
    assert cls == "unknown"
    assert "NUL" in reason


def test_a_match_beside_a_nul_is_one_finding(tmp_path):
    script = "var s = '\0'; new XSLTProcessor();"
    assert _assess(tmp_path, script, SCRIPT)[PROCESSOR] == ("blocker", None, [[1, 18]])


@pytest.mark.parametrize(
    ("code", "content"),
    [
        (HTML, "<a b " * 40_000 + "XSLTProcessor"),
        (HTML, "<a " + "b" * 40_000 + ">XSLTProcessor"),
        (XML, PI + "<?a " * 40_000),
        (XML, "<?xml-stylesheet " * 4_000),
        (XML, PI + "<!DOCTYPE " * 6_000),
        (XML, PI + "<!DOCTYPE r [" * 6_000),
        (XML, PI + "<!DOCTYPE r [" + "<!--" * 20_000),
        (XML, PI + "<!DOCTYPE r [" * 6_000 + "]x"),
    ],
    ids=[
        "open-tags",
        "long-name",
        "open-instructions",
        "bare-instructions",
        "open-doctypes",
        "open-subsets",
        "open-subset-comments",
        "subset-with-no-end",
    ],
)
def test_malformed_markup_is_read_in_linear_time(tmp_path, code, content):
    started = time.monotonic()
    _assess(tmp_path, content, code)
    assert time.monotonic() - started < 3


@pytest.mark.parametrize(
    ("change", "match"),
    [({"code_only": "yes"}, "true or false"), ({"web_resource_types": [2]}, "code_only reads")],
)
def test_a_code_only_rule_that_cannot_be_read_is_refused(change, match):
    data = json.loads(assess.RULES_PATH.read_text(encoding="utf-8"))
    rule = next(r for r in data["rules"] if r["id"] == PROCESSOR)
    rule["detection"].update(change)
    with pytest.raises(inv.InventoryError, match=match):
        assess.parse_rules(data)


def test_a_web_resource_no_xslt_rule_hits_is_clear(tmp_path):
    assert _assess(tmp_path, "<r/>", XML) == {None: ("clear", None, [])}
