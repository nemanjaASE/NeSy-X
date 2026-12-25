"""Shared report theme; edit this file to restyle all participating reports.

The theme follows the figures and tables of current scientific journals: a
sans-serif typeface, thin horizontal rules, and one muted blue that marks only
what matters (the selected row and the stage label).
"""

REPORT_CSS = """
.nesy-result{--ink:#222;--muted:#5f6468;--accent:#1f5c7a;--rule:#c9cdd1;background:#fff;color:var(--ink);font:14px/1.5 Arial,Helvetica,'Liberation Sans',sans-serif;max-width:1120px;padding:20px 24px;margin:10px 0;box-sizing:border-box}
.nesy-result *{box-sizing:border-box}
.nesy-result .eyebrow{font-size:13px;color:var(--accent)}
.nesy-result h2{font-size:21px;font-weight:700;line-height:1.3;color:var(--ink);margin:2px 0 8px;border:0}
.nesy-result h3{font-size:15px;font-weight:700;color:var(--ink);margin:26px 0 4px;border:0}
.nesy-result p{margin:0 0 12px}
.nesy-result .context,.nesy-result .group-note{color:var(--muted);font-size:13px}
.nesy-result .cards{display:flex;flex-wrap:wrap;gap:12px 40px;margin:16px 0 24px}
.nesy-result .summary-card{flex:0 1 auto;max-width:440px}
.nesy-result .summary-card span{display:block;font-size:13px;color:var(--muted)}
.nesy-result .summary-card strong{display:block;font-size:16px;font-weight:700;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.nesy-result .summary-card.selected strong{color:var(--accent)}
.nesy-result .sample{font-size:13px;color:var(--muted);font-weight:400;margin-left:10px}
.nesy-result .table-scroll{overflow-x:auto;margin:8px 0 18px}
.nesy-result table{border-collapse:collapse;width:100%;color:var(--ink);font-size:13px;font-variant-numeric:tabular-nums;border:0;border-top:1px solid var(--ink);border-bottom:1px solid var(--ink)}
.nesy-result th,.nesy-result td{padding:6px 12px;border:0;text-align:right;vertical-align:middle;white-space:nowrap}
.nesy-result thead th{font-weight:700;background:none;border-bottom:1px solid var(--ink)}
.nesy-result tbody th{font-weight:400;background:none}
.nesy-result tbody tr,.nesy-result tbody tr:nth-child(even){background:none}
.nesy-result tbody tr.selected-row{background:#e8f0f4}
.nesy-result .rate{display:block}
.nesy-result .count{display:block;color:var(--muted);font-size:11px}
.nesy-result .badge{display:inline-block;color:var(--muted)}
.nesy-result .badge.selected{color:var(--accent);font-weight:700}
.nesy-result .rate+.badge,.nesy-result .badge+.badge{margin-left:6px}
.nesy-result .checkpoint{color:var(--muted);font-size:12px}
.nesy-result details{border-top:1px solid var(--rule);padding-top:14px;margin-top:20px}
.nesy-result summary{cursor:pointer;font-weight:700;font-size:14px}
.nesy-result .notes{border-top:1px solid var(--rule);padding-top:12px;margin-top:20px;font-size:12.5px;color:var(--muted)}
.nesy-result .notes p{margin:0 0 6px}
.nesy-result .sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.nesy-result .text-cell{text-align:left;white-space:normal;overflow-wrap:anywhere}
.nesy-result .number-cell{text-align:right}
.nesy-result .nowrap{white-space:nowrap;overflow-wrap:normal}
.nesy-result .context,.nesy-result .notes{overflow-wrap:anywhere}
.nesy-result .empty{text-align:center;color:var(--muted);padding:20px}
.nesy-result .report-section{border-top:1px solid var(--rule);padding-top:14px;margin-top:22px}
.nesy-result .report-figure{margin:16px 0}
.nesy-result .report-figure img{display:block;width:100%;height:auto}
@media(max-width:700px){.nesy-result{padding:16px 12px}.nesy-result h2{font-size:18px}}
@media print{.nesy-result{padding:0;max-width:none}.nesy-result details>section{display:block}.nesy-result .table-scroll{overflow:visible}}
"""
