"""T4127 rate tables. Append-only local versions with explicit effective windows.
HTML and CSV are parsed as data only. An unknown formula edition requires an engine review.
"""
import csv,io,json,re,secrets,subprocess,sys,threading,time
from pathlib import Path
from copy import deepcopy
from datetime import date
from decimal import Decimal as D
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from .core import Problem,day,digest,field,pack,require,choice

BASE=json.loads(Path(__file__).with_name("t4127.json").read_text(encoding="utf8"))
INDEX="https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas.html"
ACTIONS={"installRates","ratePreference"}
READ={"checkRates","ratePoll","rateImport","rateRestore","rateExport"}
JOBS={}
LOCK=threading.Lock()


def fingerprint(r):
    return digest(pack(r).encode())


def versions(events):
    active={n:(r,0) for n,r in BASE.items()}
    for e in sorted(events,key=lambda x:x["id"]):
        if e["kind"]=="CRA tables":
            d=e["data"]
            active[str(d["rates"]["edition"])]=(d["rates"],e["id"])
    return active


def select(events,when):
    day(when)
    for r,revision in versions(events).values():
        if r["day"]<=when<=r["until"]:
            return r,fingerprint(r),revision
    raise Problem("No supported CRA formulas for this pay date. Check for an update or use independently verified manual payroll.")


def info(events):
    prefs=[x for x in events if x["kind"]=="CRA preference"]
    data=[]
    for edition,(t,revision) in versions(events).items():
        data.append(dict(edition=edition,day=t["day"],until=t["until"],revision=revision,hash=fingerprint(t),url=t["url"],
                         cpp=t["cpp"],ei=t["ei"],cea=t["cea"],amounts=t["amounts"],federal=t["federal"],tax=t["tax"]))
    return dict(auto=bool(prefs and max(prefs,key=lambda x:x["id"])["data"]["enabled"]),editions=data)


def validate(r):
    require(isinstance(r,dict),"Choose a complete Alder table set.")
    base=BASE.get(str(r.get("edition")))
    require(base is not None and set(r)==set(base),"Unknown CRA edition. Update the calculation engine before using it.")
    for k in ("day","until","edition","url","federal","ontario","cpp","ei","bc","cea"):
        require(pack(r[k])==pack(base[k]),"A formula or statutory constant changed. This edition needs an engine review.")
    require(type(r["tax"]) is dict and set(r["tax"])==set(base["tax"]) and type(r["amounts"]) is dict
            and set(r["amounts"])==set(base["amounts"]),"Check the federal and provincial table coverage.")
    for k,rows in r["tax"].items():
        expected=base["tax"][k]
        require(type(rows) is list and len(rows)==len(expected),"Tax bracket count changed. Review the formulas first.")
        for i,row in enumerate(rows):
            require(type(row) is list and len(row)==3 and all(type(x) is int for x in row),"Check tax brackets and precision.")
            x,b,v=row
            require(0<=x<=2000000 and 100<=b<=6000 and 0<=v<=500000,"Rate, threshold or constant outside the supported range.")
            if i==0:
                require(x==0 and v==0 and b==expected[0][1],"A basic credit rate changed. Review the formula first.")
            else:
                last,prior,old=rows[i-1]
                require(x>last and b>prior and abs((v-old)*10000-(b-prior)*x)<=20000,"Inconsistent rate, threshold or tax constant for "+k+".")
            if k=="CA" and i>=len(rows)-2 or k=="AB" and i==1:
                require(x==expected[i][0],"A personal credit boundary changed. Check the formula edition.")
    for k,n in r["amounts"].items():
        require(type(n) is int and 0<n<=100000,"Invalid personal amount for "+k+".")
    return r


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.tables=[]
        self.text=[]
        self.row=None
        self.cell=None

    def handle_starttag(self,tag,attrs):
        if tag=="a":
            self.links.append(dict(attrs).get("href") or "")
        if tag=="table":
            self.tables.append([])
        if tag=="tr":
            self.row=[]
        if tag in ("td","th") and self.row is not None:
            self.cell=[]

    def handle_data(self,s):
        self.text.append(s)
        if self.cell is not None:
            self.cell.append(s)

    def handle_endtag(self,tag):
        if tag in ("td","th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell=None
        if tag=="tr" and self.row is not None:
            if self.tables:
                self.tables[-1].append(self.row)
            self.row=None


def amount(s):
    s=re.sub(r"[,$\s*]","",s)
    require(bool(re.fullmatch(r"\d{1,9}(\.\d{1,7})?",s)),"Unrecognized CRA number. Check that the file is the English edition.")
    return D(s)


def integer(n):
    require(n==int(n),"Unexpected entry precision in the CRA table.")
    return int(n)


def key(s):
    s=s.strip().upper().strip("*")
    return "CA" if s=="FEDERAL" else s


def parse_brackets(rows,base):
    out={}
    region=None
    for row in rows:
        if not row:
            continue
        if key(row[0]) in base["tax"]:
            region=key(row[0])
        for i,cell in enumerate(row[:2]):
            label=cell.strip().upper()
            if label not in ("A","R","V","K","KP") or not region:
                continue
            component={"A":0,"R":1,"V":1,"K":2,"KP":2}[label]
            values=[integer(amount(x)*(10000 if component==1 else 1)) for x in row[i+1:] if x.strip() not in ("","-","–")]
            record=out.setdefault(region,[])
            require(component==len(record) and len(values)==len(base["tax"][region]),"Incomplete or repeated brackets for "+region+".")
            record.append(values)
            break
    require(set(out)==set(base["tax"]) and all(len(v)==3 for v in out.values()),"The CRA file needs all 13 federal, provincial and territorial rows in Table 8.1.")
    return {k:[list(t) for t in zip(*v)] for k,v in out.items()}


def number_sequence(rows):
    for row in rows:
        if row and "canada except" in row[0].lower():
            yield [amount(v) for v in row[1:] if v.strip()]


def parse_guide(raw,edition=None):
    parser=Tables()
    parser.feed(raw)
    text=" ".join(" ".join(parser.text).split())
    match=re.search(r"(\d{3})\s*(?:th|rd|nd|st)\s+Edition.{0,20}Effective\s+(January|July)\s+1,\s*(20\d\d)",text,re.I)
    require(match,"Could not identify the English T4127 guide. Choose the full HTML publication.")
    n=match[1]
    require(n in BASE,"CRA published edition "+n+". New formulas need review before automatic payroll can use it.")
    require(not edition or n==edition,"Selected edition and file do not match.")
    r=deepcopy(BASE[n])
    require(r["day"]==match[3]+("-01-01" if match[2].lower()=="january" else "-07-01"),"Effective date mismatch.")
    titles=lambda rows:" ".join(x.lower() for row in rows[:4] for x in row)
    tables=parser.tables
    rows=next((x for x in tables if any(len(z)>1 and key(z[0])=="CA" and z[1].strip()=="A" for z in x)),None)
    require(rows,"Missing Chapter 8 income brackets. The CRA page layout may have changed.")
    r["tax"]=parse_brackets(rows,r)
    other=next((x for x in tables if "basic amount" in titles(x) and "cea" in titles(x)),None)
    require(other,"Missing Table 8.2 personal amounts.")
    r["amounts"]={key(row[0]):integer(amount(row[1])) for row in other if len(row)>1 and key(row[0]) in r["amounts"]}
    fed=next((x for x in other if x and key(x[0])=="CA"),[])
    bc=next((x for x in other if x and key(x[0])=="BC"),[])
    on=next((x for x in other if x and key(x[0])=="ON"),[])
    require(len(fed)>5 and len(bc)>6 and len(on)>6 and amount(fed[5])==r["cea"] and amount(bc[6])==r["bc"][0]
            and amount(on[6])==r["ontario"][0],"Employment credit or provincial reductions changed. Review the formulas.")
    if n!="123":
        rows=[nums for table in tables for nums in number_sequence(table)]
        ympe,yampe,exemption,combined,base,cppcap,basecap,c2cap=r["cpp"]
        mie,rate,maxei,firm=r["ei"]
        expected=[[ympe,exemption,ympe-exemption,D(combined)/10000,D(cppcap)/100],
                  [ympe,D(base)/10000,D(basecap)/100],[ympe,yampe,yampe-ympe,D("0.04"),D(c2cap)/100],
                  [mie,D(rate)/10000,D(rate)*14/100000,D(maxei)/100,D(firm)/100]]
        for values in expected:
            require(any(nums[:len(values)]==values for nums in rows),"CPP or EI data changed or could not be validated. Review the formula edition.")
    return validate(r)


def decode(raw,n):
    require(n in BASE and isinstance(raw,str) and len(raw)<=3000000,"Choose a supported rate file up to 3 MB.")
    raw=raw.lstrip("\ufeff \r\n\t")
    if raw.startswith("{"):
        content=json.loads(raw)
        require(isinstance(content,dict) and content.get("format")=="alder-t4127-v1","Choose a table export from Alder.")
        r=validate(content["rates"])
        require(str(r["edition"])==n and fingerprint(r)==content["hash"],"File checksum or edition mismatch.")
        return r
    if raw.startswith("<"):
        return parse_guide(raw,n)
    r=deepcopy(BASE[n])
    r["tax"]=parse_brackets(list(csv.reader(io.StringIO(raw))),r)
    return validate(r)


def differences(old,new):
    result=[]
    for k,rows in new["tax"].items():
        for i,row in enumerate(rows):
            for j,label in enumerate(["Threshold","Rate (basis points)","Constant"]):
                if old["tax"][k][i][j]!=row[j]:
                    result.append([k+" · "+str(i+1)+" · "+label,old["tax"][k][i][j],row[j]])
    for k,v in new["amounts"].items():
        if old["amounts"][k]!=v:
            result.append([k+" · Basic amount",old["amounts"][k],v])
    return result


def safe_url(url):
    parsed=urlsplit(url)
    require(parsed.scheme=="https" and parsed.netloc=="www.canada.ca" and parsed.path.startswith("/en/revenue-agency/services/forms-publications/payroll/")
            and "t4127" in parsed.path and parsed.path.endswith(".html") and ".." not in parsed.path and not parsed.query and not parsed.fragment,
            "Only CRA T4127 public guides are accepted.")
    return url


def fetch(url):
    safe_url(url)
    helper=Path(__file__).resolve().parent.parent/"Launcher"/"RateReader.exe"
    try:
        if sys.platform=="win32" and helper.exists():
            proc=subprocess.run([str(helper),url],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                                timeout=19,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
            raw=proc.stdout
        else:
            import urllib.request
            class NoRedirect(urllib.request.HTTPRedirectHandler):
                def redirect_request(self,*args):
                    return None
            with urllib.request.build_opener(NoRedirect()).open(url,timeout=12) as response:
                require(response.status==200 and response.geturl()==url,"The CRA page moved. Review the official guide.")
                raw=response.read(3000001)
        require(0<len(raw)<=3000000,"Unexpected size of the CRA guide.")
        return raw.decode("utf-8-sig")
    except (OSError,ValueError,subprocess.SubprocessError,ImportError):
        raise Problem("Could not reach the CRA over HTTPS. Check your connection or import a saved guide. Installed data is unchanged.")


def online(reader=fetch):
    url=INDEX
    for step in range(3):
        document=reader(safe_url(url))
        page=Tables()
        page.feed(document)
        if any("Federal" in row and "A" in row for table in page.tables for row in table) or step==2:
            return parse_guide(document)
        urls=[urljoin(url,link) for link in page.links]
        urls=[x for x in urls if "/t4127-" in x and x.endswith(".html") and ("-jan" in x or "-jul" in x)]
        if not urls:
            return parse_guide(document)
        url=next((x for x in urls if "formulas-computer-programs" in x or x.endswith("payroll-deductions-formulas.html")),urls[0])
    raise Problem("Cannot find the current CRA edition.")


def describe(job,events):
    if job.get("pending") or job.get("error"):
        return {k:job[k] for k in ("pending","error","token") if k in job}
    r=job["rates"]
    old,rev=versions(events)[str(r["edition"])]
    return dict(token=job["token"],source=job["source"],hash=fingerprint(r),edition=r["edition"],day=r["day"],until=r["until"],
                changes=differences(old,r),previous=rev)


def stage(c,p):
    require(c.info["country"]=="CA","Choose a Canadian company.")
    c.allow("Owner","Reviewer","Bookkeeper")
    k=(c.id,c.user)
    a=p["action"]
    n=p.get("edition")
    if a=="rateExport":
        require(n in BASE,"Choose a supported edition.")
        t=versions(c.events())[n][0]
        return dict(format="alder-t4127-v1",rates=deepcopy(t),hash=fingerprint(t))
    with LOCK:
        now=time.time()
        for old in [key for key,j in JOBS.items() if now-j["start"]>1800]:
            del JOBS[old]
        if a=="ratePoll":
            job=JOBS.get(k)
            require(job and p.get("token")==job["token"],"This review expired. Check the source again.")
        elif a=="checkRates":
            existing=JOBS.get(k)
            if existing and existing["source"]=="CRA HTTPS" and (existing.get("pending") or now-existing["start"]<10):
                job=existing
            else:
                job=dict(start=now,token=secrets.token_hex(16),source="CRA HTTPS",pending=True)
                JOBS[k]=job
                def worker():
                    try:
                        update={"rates":online()}
                    except Problem as exc:
                        update={"error":str(exc)}
                    except Exception:
                        update={"error":"Unexpected CRA format. Check the publication manually. Your installed rates are unchanged."}
                    with LOCK:
                        job.update(update,pending=False)
                threading.Thread(target=worker,daemon=True).start()
        else:
            require(n in BASE,"Choose the correct effective window first.")
            restore=a=="rateRestore"
            r=BASE[n] if restore else decode(p.get("content"),n)
            job=dict(start=now,token=secrets.token_hex(16),source="Bundled" if restore else "Local import",rates=r)
            JOBS[k]=job
        return describe(job,c.events())


def dispatch(c,p):
    require(c.info["country"]=="CA","Choose a Canadian company.")
    c.allow("Owner","Reviewer")
    today=date.today().isoformat()
    if p["action"]=="ratePreference":
        return dict(event=c.event("CRA preference",today,dict(enabled=choice(p.get("enabled"),["yes","no"])=="yes")))
    with LOCK:
        job=JOBS.get((c.id,c.user))
        require(job and job.get("rates") and job["token"]==p.get("token") and time.time()-job["start"]<1800,
                "This update review expired. Check the source again.")
        r=validate(job["rates"])
        old,rev=versions(c.events())[str(r["edition"])]
        require(p.get("previous")==rev and p.get("hash")==fingerprint(r),"The reviewed version changed. Check again.")
        require(p.get("confirm")=="yes","Check the official values and effective dates first.")
        data=dict(source=job["source"],rates=r,hash=fingerprint(r),previous=rev,changes=differences(old,r))
        return dict(event=c.event("CRA tables",today,data))

