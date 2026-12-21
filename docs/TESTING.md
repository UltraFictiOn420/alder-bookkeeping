# Alder 0.5.0 Windows evaluation

[Portable ZIP](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/download/v0.5.0/Alder-Bookkeeping-0.5.0-Portable-Windows-x64.zip) · [Digest](0.5.0.sha256) · [Selected test log](verification-0.5.0.txt) · [Release checks](RELEASE-CHECKLIST.md)

The Windows build ran from [this source revision](https://github.com/UltraFictiOn420/alder-bookkeeping/tree/b2854d4c3b1e0ca98b91805a2b0d2ef628f67ddb). The [GitHub release](https://github.com/UltraFictiOn420/alder-bookkeeping/releases/tag/v0.5.0) carries the original tested ZIP, handbook and checksums. Sign in with an account that has access to this private repository.

| Check | Observed result |
|---|---|
| [Release ZIP on Windows](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50721302776) | All 170 entries verified against the recorded archive hash and source layout. The Windows launcher, isolated runtime, backup, second copy and shutdown checks passed. |
| [Extracted runtime and guide](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50721434394) | All 145 application tests passed again using the Python runtime in the downloaded ZIP. The separate handbook is the same 164,583-byte HTML file included in the ZIP. |
| [Application suite and portable launcher](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50714959851) | 145 tests passed. An isolated launch, Save copy, duplicate-instance prevention, a second folder and missing-book protection passed. |
| Sage 50 Canada | A Windows-1252 text file imported and undo archived the rehearsal. A 13-file CAD practice company then balanced to $9,070 on both sides. Two checkpoints survived restart. Browser checks covered source search, opening-item labels and a downloaded report. |
| [Accounting, payroll and paging](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50714959851) | 17 targeted tests passed. These overlap the application suite. The cases cover every order of three remittances, split and cancelled payroll, a changing revenue answer, bank decisions and dated corrections. |
| [Corrections in Chrome](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50714966990) | Moved a payment without moving cash twice, corrected a pair of matches, processed a partial credit, refunded a supplier credit and finished Jamie’s 82 hours. Verified the final ledger. |
| Stocked company walkthroughs | 15 businesses, 14 examples each, 210 exercise postings or saves. Two prepared pay runs per company. Reopened each with 14 payrolls and 62 pay statements. |
| Practice controls | Month-end checks and reopening passed in all 15. Read 345 sample PDFs. Reset each company and verified its untouched archive and new 12-run, 52-statement dataset. |
| Report printing | 45 general ledger pages, one trial balance page, three earnings pages, five tax pages and five leave pages. The check read company, report, currency, dates and page numbers in the rendered output. |
| Longer history | 120 monthly comparisons across two five-year companies. These are synthetic book checks, with fictional rates. |
| Large-book opening | 100,000 journals and 200,000 lines. Bank and annual profit both $25,000. The first ledger page was 9,360 bytes and first audit page 12,613 bytes. Chrome reached balances in 835 ms in this run. This is one hosted Windows observation. Full workspace costs and physical USB speeds remain unmeasured. |
| [Format upgrades and desktop](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50714966990) | 0.3.3, 0.4.0 and 0.4.1 source fixtures with a common isolated runtime. Earlier readers refused converted disposable copies. The Windows controller, Chrome and Back up & exit passed. |
| [Fresh download](https://github.com/UltraFictiOn420/alder-bookkeeping/actions/runs/50716006065) | Retrieved the exact artifact on a new Windows worker. Digest, source files, launcher, backups, old reader tests and controlled exit passed. |

The [30 earlier workflow checks](earlier-workflows-0.5.0.txt) ran on a pre-package development copy. They are separate from this ZIP. Cases from the 0.4.1 PDF were recreated in App/tests/test_review_041.py. The review companion ZIP did not run here. The older readers are rebuilt from pinned private source commits. These are not the original released ZIP files.

The direct reader has only synthetic checks. A live Sage system, real payroll validation, bank stock, physical printers, device-level security and cross-device recovery remain outside the verified scope. Use fictional records.

## Check the exact download

~~~powershell
$zip = '.\Alder-Bookkeeping-0.5.0-Portable-Windows-x64.zip'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash -ne '0a7fb860291e72a5fbff6762240ddfd25735dce314430ddae9849e2db8dbd545') { throw 'Unexpected Alder archive' }
~~~

To check the archive against the source as well, use a clean checkout of **v0.5.0** with Python 3.12 and Node 22. Run these commands from the repository root in the same PowerShell session with `$zip` set to the downloaded file.

~~~powershell
python -B tools/manual.py
if ($LASTEXITCODE) { throw 'Handbook generation failed' }
python -B tools/portable.py --verify $zip
if ($LASTEXITCODE) { throw 'Release verification failed' }
~~~

## Rebuild and test on Windows

Use 64-bit Windows CPython 3.12, the .NET Framework 64-bit C# compiler, Node 22 or later, Playwright for Node, Chrome and pypdf. Install these on the build machine only. The portable edition includes its own runtime.

~~~powershell
python -B tools/portable.py --build
$archive = (Get-Item dist/*-local.zip).FullName
python -B tools/portable.py --check-build $archive
node tools/manual-test.cjs
python -B App/tests/regression/transfer.py --zip $archive
python -B App/tests/regression/practice.py --all --zip $archive
python -B tools/check-practice.py
python -B tools/ui-test.py $archive
Get-FileHash -Algorithm SHA256 $archive
~~~

The builder regenerates the handbook, validates source checksums, compiles the Windows tools, runs unit tests and exercises an unpacked copy. Null digest entries refer to generated files. Use `--check-build` to compare a local build against its sources. Build timestamps and toolchain versions can change its hash. Use `--verify` for the exact GitHub release ZIP recorded in SHA256SUMS.txt. Run the following on disposable copies with trusted prior ZIPs.

~~~powershell
python -B App/tests/upgrade_050.py $v40 $v41 $archive
python -B App/tests/upgrade_041.py $v40 $archive
python -B App/tests/upgrade_040.py $v33 $archive
python -B App/tests/upgrade_current.py $v31 $v32 $archive
~~~

Use the earlier release's additional upgrade cases, browser tests and long history comparisons below for the full evaluation. Use independent review on a fresh copy. Keep the pre-upgrade ledger separate.

---

## Historical results, limited to 0.4.1

# Build and verify Alder 0.4.1

## Verification record

Tests ran on Windows x64 with disposable ledgers and fictional people. The results below are software checks. They do not certify bookkeeping, payroll, security or tax compliance.

| Check | Result |
|---|---|
| Application suite | 128 passed during packaging and again in the extracted ZIP using the bundled interpreter. |
| Independent acceptance suite | All 19 baseline checks and 11 proposed cases passed against the extracted ZIP. The separately supplied reviewer script stays outside this repository. |
| Banking | 501 equal amounts required an explicit choice. A $40 receipt and a $60 receipt less a $3 fee matched $97. An incorrect balance rolled the match back. |
| Closing | A separate session recording a $999 sale invalidated the approval. Rechecking a different period left the earlier review usable. |
| Practice payroll | In the Windows ZIP, opened all 15 companies, reviewed and posted payroll for the five people in each, checked pay statements and reopened the ledgers. Earlier work, partial runs, new dates, leap days and year boundaries have separate regression tests. |
| Practice centre | In an expanded Chrome run, each company completed two pay periods, a time approval, customer and supplier payments, a draft invoice and the 14 prepared entries. The packaged regression script covers the full first company and a first payroll in all others. |
| Month-end and paperwork | Reopened all 15 books after payroll, all five month-end checks and a company question. Parsed all 345 linked one-page PDFs and checked their practice labels. |
| Browser and document output | Draft recovery, permission checks, keyboard sorting, a 390-pixel sales view and a three-page invoice with all 60 lines passed. |
| Previous files | Tested disposable copies from seven previous releases. Two 0.4.0 scenarios retained their history and lessons alongside a separate client ledger. The two new practice copies retained their posted payroll on restart. Versions 0.3.1, 0.3.2 and 0.3.3 refused format 3 without changing the file. The failure test rolled back a partial migration. |
| Desktop and portable | Tested the launcher, browser session, backup and exit, second folder with spaces and accented characters, new sign-in, attachments, unfinished work, duplicate launch and missing-ledger refusal. |
| Guide | 386 unique articles, working internal links, searches, reset and narrow viewport passed. The generator reproduced the shipped HTML digest. |
| Release | The 149 ZIP entries passed the file checks. The original archive SHA-256 appears in [SHA256SUMS.txt](../SHA256SUMS.txt). |

See the [six accounting results and remaining tests](RELEASE-CHECKLIST.md). Independent browser contexts simulated the two roles. The format 3 refusal tests used disposable copies for the older writers. These were automated tests.

The [monthly figures](monthly-checks-0.4.0.csv) cover one Alberta book in CAD and one Washington book in USD from 2021 through 2025. Expected values are calculated in integer cents without the application rounding functions. Both runs use the same fictional 5% arithmetic example. Each close was followed by a reopen, statement comparison and balance check. All 720 comparisons across 120 month-ends agreed. The packaged run reproduced the development CSV byte for byte.

**Outside this test run** were physical USB removal, moving between two physical computers, power loss, a live CRA request, actual printer alignment and independent security or payroll certification. The instrumented desktop test passes the local URL to Chrome. The normal default-browser association depends on the PC.

## Run the tests

Use a disposable checkout. No external Python packages are needed to run Alder or the application suite. Start at the repository root with Python 3.12.

~~~sh
python -B tools/portable.py
cd App
python -B -m unittest discover -q
~~~

The first command checks the original release's source digests. After intentionally modifying files, that check should fail until the next release is prepared. Unit tests can still be run independently.

The browser checks used Node.js 24, Playwright 1.62.1, Chrome and pypdf 6.21.4. Install development dependencies in a separate environment. Make sure Node can resolve Playwright and that `python` on PATH refers to the development interpreter. Set `PYTHON` to the interpreter path if needed for the Node launcher. Run these commands from `App`.

~~~sh
node tests/browser.cjs
python -B tests/regression/check.py . --browser
python -B tests/regression/extended.py
python -B tests/regression/controls.py
python -B tests/regression/journey.py
python -B tests/regression/phase_a.py
python -B tests/regression/practice.py
python -B tests/regression/five_years.py monthly-results.csv
~~~

From the repository root, `python -B tools/manual.py` regenerates the offline handbook in `docs` from the help index and report definitions. Run `node tools/manual-test.cjs` to test the handbook.

## Verify a downloaded ZIP

Start in the repository root. Replace the sample paths with the location of the trusted, pristine Windows package. The first check reads the archive without extracting it. The program tests use temporary working folders. The practice audit uses a disposable database.

~~~powershell
$zip = 'C:\AlderTest\Alder-Bookkeeping-0.4.1-Portable-Windows-x64.zip'
python -B tools/portable.py --verify $zip
python -B App/tests/portable_test.py $zip
python -B tools/ui-test.py $zip
python -B App/tests/regression/practice.py --zip $zip
python -B tools/check-practice.py
~~~

To repeat the format upgrade tests, use separately preserved 0.3.1, 0.3.2, 0.3.3 and 0.4.0 packages with [matching archive hashes](HISTORY.md). These commands are for disposable trusted ZIPs only. A working ledger or backup is never a test fixture.

~~~powershell
$v31 = 'C:\AlderTest\Alder-Bookkeeping-0.3.1-Portable-Windows-x64.zip'
$v32 = 'C:\AlderTest\Alder-Bookkeeping-0.3.2-Portable-Windows-x64.zip'
$v33 = 'C:\AlderTest\Alder-Bookkeeping-0.3.3-Portable-Windows-x64.zip'
$v40 = 'C:\AlderTest\Alder-Bookkeeping-0.4.0-Portable-Windows-x64.zip'
python -B App/tests/upgrade_041.py $v40 $zip
python -B App/tests/upgrade_current.py $v31 $v32 $zip
python -B App/tests/upgrade_040.py $v33 $zip
foreach ($name in @('Alder-Books','Alder-Bookkeeping-0.2.0','Alder-Bookkeeping-0.3.0','Alder-Bookkeeping-0.3.1')) {
    python -B App/tests/upgrade.py "C:\AlderTest\$name-Portable-Windows-x64.zip" $zip
    if ($LASTEXITCODE) { throw "Upgrade failed for $name" }
}
~~~

## Build a Windows package

Use a clean 64-bit Windows CPython 3.12.14 installation with its normal standard library, SQLite and the Framework64 .NET Framework C# compiler. The [runtime builder](../App/Launcher/build_runtime.py) lists the DLLs it expects. The portable download already includes these runtime components.

~~~powershell
python -B tools/portable.py --build
~~~

The builder copies only the [release list](../packaging/release-files.json) to a temporary directory, builds the runtime and C# executables, checks the archive, runs the Python and portability suites, then writes a new `-local.zip` in `dist`. It refuses to overwrite a previous build. Review file additions in the release list before building changes. Build timestamps and toolchain details can change the ZIP digest. Only the tested 0.4.1 ZIP should match the published ZIP digest.

The [portable notes](../App/PORTABLE.md) explain the local runtime. **0.4.0 and 0.4.1 write schema 3.** Follow [Start Here](../packaging/Start-Here.txt) for the current upgrade procedure.
