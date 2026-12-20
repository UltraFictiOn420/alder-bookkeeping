"""Create local, macro-free workbooks from the requesting user's authorized reports."""
import base64
import io
import re
from zipfile import ZipFile, ZIP_DEFLATED
from html import escape
from .core import require, decimal_text
from .workflow import snapshot

MAIN="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
DOC="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL="http://schemas.openxmlformats.org/package/2006/relationships"
CONTENT="application/vnd.openxmlformats-officedocument.spreadsheetml."
STYLES=f"""<styleSheet xmlns="{MAIN}">
<fonts count="3"><font><sz val="11"/><name val="Calibri"/></font><font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Calibri"/></font><font><b/><color rgb="FF103B35"/><sz val="15"/><name val="Calibri"/></font></fonts>
<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF15614F"/><bgColor indexed="64"/></patternFill></fill></fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="5">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>
<xf numFmtId="4" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>
<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/>
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="center"/></xf>
</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>"""


def quoteattr(name):
    return '"'+escape(name,quote=True)+'"'


def xmltext(v):
    return escape(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]","",str(v))[:32767])


def column(n):
    out=""
    while n:
        n,r=divmod(n-1,26)
        out=chr(65+r)+out
    return out


def cell(ref,val,style=0):
    # Inline text can never become a formula, even if it starts with '='.
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{xmltext(val)}</t></is></c>'


def sheet(name,r,header,money):
    cols,rows=r["columns"],r["rows"]
    require(len(rows)<1048572,"Narrow the report dates for this workbook.")
    last=column(len(cols))
    parts=[f'<worksheet xmlns="{MAIN}"><sheetViews><sheetView workbookViewId="0"><pane ySplit="4" topLeftCell="A5" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>']
    for i,k in enumerate(cols,1):
        width=max([16,len(k)+5]+[min(52,len(str(row[i-1]))+3) for row in rows[:200]])
        parts.append(f'<col min="{i}" max="{i}" width="{width}" customWidth="1"/>')
    parts.append('</cols><sheetData>')
    for i,(v,style,height) in enumerate([(name,3,26),(header,4,34),(r.get("note",""),4,54)],1):
        parts.append(f'<row r="{i}" ht="{height}" customHeight="1">'+cell("A"+str(i),v,style)+'</row>')
    parts.append('<row r="4" ht="22" customHeight="1">'+''.join(cell(column(i)+"4",k,1) for i,k in enumerate(cols,1))+'</row>')
    for i,row in enumerate(rows,5):
        parts.append(f'<row r="{i}">')
        for j,(k,v) in enumerate(zip(cols,row),1):
            ref=column(j)+str(i)
            if k in money and type(v) is int and abs(v)<10**15:
                parts.append(f'<c r="{ref}" s="2" t="n"><v>{decimal_text(v)}</v></c>')
            elif k in ("Units","Months","Quantity","Regular","Sick","OT","Vacation","Hours","Vacation hours","Sick hours","Discount %") and re.fullmatch(r"-?\d{1,12}(\.\d{1,2})?",str(v)):
                parts.append(f'<c r="{ref}" t="n"><v>{v}</v></c>')
            else:
                parts.append(cell(ref,decimal_text(v) if k in money and type(v) is int else v))
        parts.append('</row>')
    parts.append(f'</sheetData><autoFilter ref="A4:{last}{4+len(rows)}"/><mergeCells count="3">')
    for n in (1,2,3):
        parts.append(f'<mergeCell ref="A{n}:{last}{n}"/>')
    parts.append('</mergeCells><pageMargins left=".3" right=".3" top=".5" bottom=".5" header=".2" footer=".2"/><pageSetup orientation="landscape" fitToWidth="1" fitToHeight="0"/></worksheet>')
    return ''.join(parts)


def export(c,p):
    data=snapshot(c,p)
    reports=data["reports"]
    choice=p.get("report")
    require(isinstance(choice,str) and (choice in reports or choice=="all"),"Choose an available report.")
    names=list(reports) if choice=="all" else [choice]
    header="  |  ".join([c.info["name"],p["start"]+" to "+p["end"],c.info["currency"]+" ledger"])
    out=io.BytesIO()
    rels,entries,types=[],[],[]
    with ZipFile(out,"w",ZIP_DEFLATED) as z:
        z.writestr("_rels/.rels",f'<Relationships xmlns="{REL}"><Relationship Id="r1" Type="{DOC}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr("xl/styles.xml",STYLES)
        for i,name in enumerate(names,1):
            file=f"worksheets/sheet{i}.xml"
            entries.append(f'<sheet name={quoteattr(name[:31])} sheetId="{i}" r:id="r{i}"/>')
            rels.append(f'<Relationship Id="r{i}" Type="{DOC}/worksheet" Target="{file}"/>')
            types.append(f'<Override PartName="/xl/{file}" ContentType="{CONTENT}worksheet+xml"/>')
            z.writestr("xl/"+file,sheet(name,reports[name],header,data["moneyColumns"]))
        z.writestr("xl/workbook.xml",f'<workbook xmlns="{MAIN}" xmlns:r="{DOC}"><sheets>{"".join(entries)}</sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",f'<Relationships xmlns="{REL}">{"".join(rels)}<Relationship Id="styles" Type="{DOC}/styles" Target="styles.xml"/></Relationships>')
        z.writestr("[Content_Types].xml",'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/>'
                   f'<Override PartName="/xl/workbook.xml" ContentType="{CONTENT}sheet.main+xml"/>'
                   f'<Override PartName="/xl/styles.xml" ContentType="{CONTENT}styles+xml"/>{"".join(types)}</Types>')
    filename=("Alder-reports" if choice=="all" else choice)+"-"+p["end"]+".xlsx"
    return {"name":filename,"bytes":base64.b64encode(out.getvalue()).decode("ascii")}

