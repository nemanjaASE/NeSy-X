"""Shared report theme; edit this file to restyle all participating reports."""

REPORT_CSS = """
.nesy-result{background:#fff;color:#17324d;font:14px/1.5 system-ui,-apple-system,'Segoe UI',sans-serif;max-width:1120px;padding:26px 30px;border:1px solid #e2e8f0;border-radius:8px;margin:10px 0;box-sizing:border-box}
.nesy-result *{box-sizing:border-box}
.nesy-result .eyebrow{font-size:11px;letter-spacing:1.4px;text-transform:uppercase;color:#64748b;font-weight:600}
.nesy-result h2{font-size:23px;line-height:1.3;color:#17324d;margin:6px 0 8px;border:0}
.nesy-result p{margin:0 0 12px}
.nesy-result .context,.nesy-result .group-note{color:#526579;font-size:12px}
.nesy-result .cards{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0 22px}
.nesy-result .summary-card{flex:1 1 240px;background:#f5f8fc;border:1px solid #e2e8f0;border-radius:6px;padding:12px 16px}
.nesy-result .summary-card.selected{border-left:3px solid #6d5bbd}
.nesy-result .summary-card.reference{border-left:3px solid #2563eb}
.nesy-result .summary-card span{display:block;font-size:12px;color:#526579}
.nesy-result .summary-card strong{display:block;margin-top:5px;font-size:18px;font-weight:600;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.nesy-result h3{font-size:15px;color:#17324d;margin:22px 0 4px;border:0}
.nesy-result .sample{font-size:12px;color:#64748b;font-weight:400;margin-left:10px}
.nesy-result .table-scroll{overflow-x:auto;margin:8px 0 18px}
.nesy-result table{border-collapse:collapse;width:100%;color:#17324d;font-size:12px;font-variant-numeric:tabular-nums}
.nesy-result th,.nesy-result td{padding:9px 12px;border:0;border-bottom:1px solid #e2e8f0;text-align:right;vertical-align:middle;white-space:nowrap}
.nesy-result thead th{font-weight:600;background:#f5f8fc;border-top:1px solid #aebdcc;border-bottom:1px solid #aebdcc}
.nesy-result tbody th{font-weight:400;background:transparent}
.nesy-result tbody tr:nth-child(even){background:#fafbfd}
.nesy-result tbody tr.selected-row{background:#f2f0fa}
.nesy-result .threshold{font-family:ui-monospace,Consolas,monospace}
.nesy-result .rate{font-weight:600;display:block}
.nesy-result .count{display:block;color:#64748b;font-size:10px}
.nesy-result .badge{display:inline-block;padding:2px 7px;border-radius:4px;font-size:10px;font-weight:600}
.nesy-result .badge.reference{color:#1d4ed8;background:#eaf1ff}
.nesy-result .badge.selected{color:#604b9b;background:#e9e3f7}
.nesy-result .checkpoint{color:#64748b;font-size:11px}
.nesy-result details{border-top:1px solid #dbe3ec;padding-top:14px;margin-top:20px}
.nesy-result summary{cursor:pointer;font-weight:600;font-size:13px}
.nesy-result .notes{border-top:1px solid #dbe3ec;padding-top:14px;margin-top:20px;font-size:11px;color:#526579}
.nesy-result .notes p{margin:0 0 6px}
.nesy-result .sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
@media(max-width:700px){.nesy-result{padding:18px 14px}.nesy-result h2{font-size:20px}}

.nesy-result .badge.neutral{color:#64748b;background:#edf1f5}
.nesy-result .text-cell{text-align:left;white-space:normal;overflow-wrap:anywhere}
.nesy-result .number-cell{text-align:right}
.nesy-result .nowrap{white-space:nowrap;overflow-wrap:normal}
.nesy-result .context,.nesy-result .notes{overflow-wrap:anywhere}
.nesy-result .empty{text-align:center;color:#64748b;padding:20px}
.nesy-result .report-section{border-top:1px solid #dbe3ec;padding-top:14px;margin-top:22px}
.nesy-result .report-figure{margin:16px 0}
.nesy-result .report-figure img{display:block;width:100%;height:auto}
@media print{.nesy-result{border:0;padding:0;max-width:none}.nesy-result details>section{display:block}.nesy-result .table-scroll{overflow:visible}}
"""
