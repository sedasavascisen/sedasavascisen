"""RAPOR.md -> Patent_D3_Karsilastirma_Raporu.pdf (python-markdown to HTML, then headless Chromium via Node playwright)."""
import pathlib, markdown, subprocess
H = pathlib.Path(__file__).resolve().parent
body = markdown.markdown((H / "RAPOR.md").read_text(), extensions=["tables"])
html = f"""<html><head><meta charset="utf-8"><style>
body{{font-family:'DejaVu Sans',sans-serif;font-size:10.5pt;line-height:1.4;margin:0}}
table{{border-collapse:collapse;margin:8px 0;font-size:9pt}} td,th{{border:1px solid #999;padding:3px 6px}}
th{{background:#eee}} h1{{font-size:16pt}} h2{{font-size:13pt;margin-top:18px}} code{{font-size:9pt}}
</style></head><body>{body}</body></html>"""
tmp = H / "raw" / "rapor.html"; tmp.write_text(html)
js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{tmp}');await p.pdf({{path:'{H / "Patent_D3_Karsilastirma_Raporu.pdf"}',format:'A4',
margin:{{top:'18mm',bottom:'18mm',left:'16mm',right:'16mm'}}}});await b.close();}})();"""
subprocess.run(["node", "-e", js], check=True)
print("ok")
