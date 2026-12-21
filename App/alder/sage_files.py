"""Canadian Sage 50 record files and explicitly named Alder opening schedules."""
import csv
import io
import re
from datetime import date
from .core import Problem,require,day,decimal_text,money,digest,pack,field

NATIVE={"Accounts":6,"Customers":15,"Vendors":15,"Employees":13,"Inventory":10,"Project":2}
SUPPLEMENTS={
    "Trial balance":"account,debit,credit",
    "Open items":"type,party,reference,issued,due,outstanding",
    "Stock balances":"item,units,value",
    "Pay setup":"employee,code,basis,rate,overtime,cycle,hire,province,job,category,method,vacation,sick",
    "Payroll history":"employee,pay date,reference,gross,deductions,employer,net",
    "Journal history":"reference,date,kind,description,account,debit,credit,dimension",
    "Bank statement":"date,description,amount,reference",
}
SAMPLE={
"Accounts":"""20001,1,Accounts
1000,Assets,H
1020,Prairie Credit Union,G,Bank,CAD
1155,Customer balances,G,Accounts Receivable,CAD
1220,Bicycle parts,G,Inventory,CAD
2011,Trade bills,G,Accounts Payable,CAD
2188,Sales tax payable,G,Sales Tax Payable,CAD
2230,Payroll liabilities,G,Payroll Tax Payable,CAD
3010,Owner capital,G,Equity,CAD
4150,Service calls,G,Operating Revenue,CAD
5620,Small tools,G,Operating Expense,CAD""",
"Customers":"""20001,1,Customers
"Birch, Bell & Co.",Ann Yu,24 Alpine Way,,Edmonton,AB,Canada,A0A 0A0,780-555-0140,,,ann@birch.example,,CAD,Preferred
Aspen Cycle Club,Eli Tran,5 Bow Street,,Calgary,AB,Canada,A0A 0A0,403-555-0134,,,eli@aspen.example,,CAD,Regular""",
"Vendors":"""20001,1,Vendors
Saddle Parts Co.,Liam Park,20 Red Road,,Red Deer,AB,Canada,A0A 0A0,403-555-0112,,,parts@saddle.example,,CAD""",
"Employees":"""20001,1,Employees
"Singh, Mira",72 Training Way,,Edmonton,AB,A0A 0A0,780-555-0141,,,,2024-05-06,Alberta,24
Noah Tremblay,92 Alpine Way,,Edmonton,AB,A0A 0A0,780-555-0142,,,,2025-02-14,Alberta,24""",
"Inventory":"""20001,1,Inventory
BR-02,Brake shoe set,Inventory,set,32,29,1220,4150,5620
TUNE,Tune-up,Service,hour,69,64,,4150""",
"Project":"""20001,1,Project
Winter overhaul,2026-10-01""",
"Trial balance":"""1020,8150,
1155,420,
1220,250,
2011,,175
2188,,45
2230,,350
3010,,7500
4150,,1000
5620,250,""",
"Open items":"""Invoice,"Birch, Bell & Co.",INV-181,2026-11-02,2026-12-02,300
Invoice,Aspen Cycle Club,INV-189,2026-11-25,2026-12-25,120
Bill,Saddle Parts Co.,SUP-72,2026-11-24,2026-12-24,175""",
"Stock balances":"BR-02,10,250",
"Pay setup":""""Singh, Mira",WR-01,Hourly,27,40.50,Twice monthly,2024-05-06,AB,Mechanic,Full-time,Cheque,22,8
Noah Tremblay,WR-02,Salary,48000,0,Twice monthly,2025-02-14,AB,Manager,Full-time,Direct deposit,28,12""",
"Payroll history":""""Singh, Mira",2026-11-15,NOV-A,1944,400,165,1544
Noah Tremblay,2026-11-15,NOV-A,2000,415,167,1585
"Singh, Mira",2026-11-30,NOV-B,2160,430,172,1730
Noah Tremblay,2026-11-30,NOV-B,2000,415,167,1585""",
"Journal history":"""OB-1,2026-11-01,Opening,Prior equity,1020,7500,,
OB-1,2026-11-01,Opening,Prior equity,3010,,7500,
J-21,2026-11-30,Journal,November summary,1020,650,,Winter overhaul
J-21,2026-11-30,Journal,November summary,1155,420,,
J-21,2026-11-30,Journal,November summary,1220,250,,
J-21,2026-11-30,Journal,November summary,2011,,175,
J-21,2026-11-30,Journal,November summary,2188,,45,
J-21,2026-11-30,Journal,November summary,2230,,350,
J-21,2026-11-30,Journal,November summary,4150,,1000,Winter overhaul
J-21,2026-11-30,Journal,November summary,5620,250,,""",
"Bank statement":"2026-11-30,November balance,8150,STMT-NOV"
}


def examples():
    return [{"name":k+".csv","text":(SUPPLEMENTS[k]+"\n" if k in SUPPLEMENTS else "")+v+"\n"} for k,v in SAMPLE.items()]


def asdate(s,style="ymd"):
    if re.fullmatch(r"\d{8}",s):s=s[:4]+"-"+s[4:6]+"-"+s[6:]
    parts=re.split(r"[/.-]",s)
    if len(parts)==3 and all(v.isdigit() for v in parts):
        if len(parts[0])==4:y,m,d=parts
        else:
            require(style in ("mdy","dmy") and len(parts[2])==4,"Choose the source date order or use YYYY-MM-DD.")
            m,d,y=parts if style=="mdy" else [parts[1],parts[0],parts[2]]
        return day(y+"-"+m.zfill(2)+"-"+d.zfill(2))
    raise Problem("Use complete dates with a four-digit year.")


def amount(s,zero=False,signed=False):
    s=s.strip().removeprefix("$")
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d{1,2})?",s):s=s.replace(",","")
    return money(s or "0",zero=zero,signed=signed)


def parse(p):
    files=p.get("files")
    require(isinstance(files,list) and 0<len(files)<=25,"Choose one to 25 record or schedule files.")
    require(len(pack(files))<=5400000,"Choose up to 5 MB of source records for a transfer.")
    data={}
    sources=[]
    for f in files:
        require(isinstance(f,dict),"Choose a text export.")
        label=field(f,"name",140)
        body=f.get("text")
        require(label.lower().endswith((".csv",".txt")) and isinstance(body,str) and body.strip() and "\x00" not in body and "\ufffd" not in body,
                "Choose CSV or text exports. A Sage backup, .SAI, PDF or workbook cannot be read as a record file.")
        try:
            rows=[[x.strip() for x in r] for r in csv.reader(io.StringIO(body.lstrip("\ufeff")),strict=True) if any(v.strip() for v in r)]
        except csv.Error as exc:raise Problem(label+" has a malformed quoted field.") from exc
        require(len(rows)>1,label+" needs a header and data.")
        header=rows.pop(0)
        clean=[v.casefold() for v in header]
        if len(header)>=3 and header[0].isdigit():
            require(header[1]=="1" and re.fullmatch(r"\d{4,6}",header[0]) and not any(header[3:]),"Use a Canadian Sage 50 record export with country code 1.")
            key=next((k for k in NATIVE if k.lower()==clean[2]),"Project" if clean[2]=="projects" else "")
            require(key,"Unknown Canadian record type in "+label+".")
            n=NATIVE[key]
            version=header[0]
        else:
            sig=",".join(clean)
            key=next((k for k,v in SUPPLEMENTS.items() if v==sig),None)
            if sig in ("account,account name,debit,credit","account number,account name,debit,credit","account number,description,debit,credit"):
                require(all(len(r)==4 for r in rows),"Check the four trial balance columns.")
                key="Trial balance"
                rows=[[r[0],*r[2:]] for r in rows]
            require(key,"Unrecognized header in "+label+". Compare with the included templates. Remove titles, blank columns and subtotals.")
            n=len(SUPPLEMENTS[key].split(","))
            version="Schedule"
        target=data.setdefault(key,[])
        for line,r in enumerate(rows,2):
            require((len(r)==n or key in NATIVE and not any(r[n:])) and len(r)<=n+2 and r[0],
                    f"{label} row {line}. Check the number of fields and the first value.")
            r=(r+[""]*n)[:n]
            if key=="Employees":r[8]=r[9]=""  # discard government identifiers and dates of birth
            if key=="Vendors":r[14]=""
            require(all(len(t)<=240 and not re.search(r"[\x00-\x1f]",t) for t in r),
                    f"{label} row {line}. Remove control characters and keep each field within 240 characters.")
            target.append(r)
        sources.append(dict(name=label,kind=key,rows=len(rows),version=version))
    require(sum(len(v) for v in data.values())<=25000,"This version handles up to 25,000 input rows in one transfer.")
    for k in ("Customers","Vendors","Employees","Inventory","Accounts","Project","Pay setup","Stock balances","Trial balance"):
        keys=[r[0].casefold() for r in data.get(k,[])]
        require(len(keys)==len(set(keys)),f"Duplicate {k} key. Check whether a file was selected twice.")
    return data,sources

