# Market Examples

## Internal management tool

User request: Create an internal asset management system with permissions, dashboards, and audit records.

Suggested first request:

```text
Create an internal asset management system with asset registration, lending and returns, permissions, dashboards, and audit records.
```

Output type: Web application and internal tool.

Workflow: `chat` → PRD refinement → `generate-app --watch`.

Publishing happens only after the user explicitly requests it.

## SaaS product prototype

User request: Create a customer follow-up SaaS for small teams with customer lists, follow-up records, and analytics.

Suggested first request:

```text
Create a customer follow-up SaaS for small teams with customer lists, contacts, follow-up records, owner assignment, and analytics.
```

Output type: SaaS product and web application.

Workflow: Complete clarification and generation first, then use later `chat` turns to modify the generated application.

## Native mobile application

User request: Create a native iOS and Android habit-tracking app.

Suggested first request:

```text
Create a native iOS and Android habit-tracking app with reminders, streak statistics, and offline records.
```

Output type: Native mobile application.

State “native app” and the target platforms in the first request so the result is not interpreted as a mobile web page.

## Content output

User request: Generate a product competitor analysis report or presentation.

Suggested first request:

```text
Generate a competitor analysis report for enterprise collaboration tools with market context, feature comparison, user profiles, and conclusions.
```

Output type: Research report, data analysis document, or presentation.

Workflow: Content requests complete during `chat` and do not require `generate-app` or `publish`.

## Delivery ending examples

These are wording templates, not real platform results. Angle-bracket
placeholders must not be used to construct URLs. Say “generated” or “modified”
only with actual success evidence for this turn; a terminal exit, IDs, or a
preview alone is insufficient. The single detailed three-address and card
contract is [地址类型和访问权限](contracts.md#地址类型和访问权限);
the default download boundary is [网页和 HTML 交付](contracts.md#网页和-html-交付).

### Generated, not published

```text
The webpage was generated, confirmed by this run's actual platform success result, and has not been published.
Development preview — developer login required: <real project preview entry returned by the platform>.
Delivery stays on Miaoda; no source/HTML files were downloaded or local copies created.
```

Keep the preview line only if a real project entry was returned; otherwise say
“No project development preview entry was obtained.” Do not construct one or
deliver the sandbox. Login does not authorize downloading or automatic
publishing. For a confirmed modification, replace “generated” with “modified”;
that does not mean the change was published.

### Publish succeeded

```text
This publish succeeded: the current releaseId's status is SUCCESS.
Public entry: <real published public URL returned by the platform>.
```

Use the entry line only when a real public URL was obtained. Pass through an
`mcp-app` marker unchanged only if it satisfies the public-card contract.
Label historical entries separately from this attempt's progress; do not reuse
historical sandbox cards.

### Public URL not obtained

```text
This publish succeeded: the current releaseId's status is SUCCESS, but no public URL was obtained.
The existing release status and results were checked. No repeat publish was submitted and no development preview was substituted for the public entry.
```

Use this template only after this attempt's `SUCCESS` is confirmed and existing
results were checked without finding a URL. If still processing or unconfirmed,
report the actual status instead of claiming publish success.
