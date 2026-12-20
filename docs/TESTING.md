# Build and verify Alder 0.4.0

## Verification record

Tests ran on Windows x64 with disposable ledgers and fictional people. The results below are software checks. They do not certify bookkeeping, payroll, security or tax compliance.

| Check | Result |
|---|---|
| Application suite | 124 passed during packaging and again in the extracted ZIP using the bundled interpreter. |
| Independent acceptance suite | All 19 baseline checks and 11 proposed cases passed against the extracted ZIP. The separately supplied reviewer script stays outside this repository. |
| Banking | 501 equal amounts required an explicit choice. A $40 receipt and a $60 receipt less a $3 fee matched $97. An incorrect balance rolled the match back. |
| Closing | A separate session recording a $999 sale invalidated the approval. Rechecking a different period left the earlier review usable. |
| Employee and company cases | Six Alberta exercises, employment dates, pay changes, approval and leave decisions passed. |
| Browser and document output | Draft recovery, permission checks, keyboard sorting, a 390-pixel sales view and a three-page invoice with all 60 lines passed. |
| Previous files | All six historical ZIPs upgraded on copies. Versions 0.3.1, 0.3.2 and 0.3.3 refused format 3 without changing the file. The failure test rolled back a partial migration. |
| Desktop and portable | Tested the launcher, browser session, backup and exit, second folder with spaces and accented characters, new sign-in, attachments, unfinished work, duplicate launch and missing-ledger refusal. |
| Guide | 383 unique articles, working internal links, searches, reset and narrow viewport passed. The generator reproduced the shipped HTML digest. |
| Release | The 141 ZIP entries passed the file checks. The original archive SHA-256 appears in [SHA256SUMS.txt](../SHA256SUMS.txt). |

See the [six accounting results and remaining tests](RELEASE-CHECKLIST.md). Independent browser contexts simulated the two roles. An older portable writer was run on each disposable upgraded copy. These were automated tests.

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
python -B tests/regression/five_years.py monthly-results.csv
~~~

From the repository root, `python -B tools/manual.py` regenerates the offline handbook in `docs` from the help index and report definitions. Run `node tools/manual-test.cjs` to test the handbook.

## Verify a downloaded ZIP

Start in the repository root. Replace the sample paths with the location of the trusted, pristine Windows package. The first check reads the archive without extracting it. The next two commands run the software in temporary working folders.

~~~powershell
$zip = 'C:\AlderTest\Alder-Bookkeeping-0.4.0-Portable-Windows-x64.zip'
python -B tools/portable.py --verify $zip
python -B App/tests/portable_test.py $zip
python -B tools/ui-test.py $zip
~~~

To repeat the format upgrade tests, use separately preserved 0.3.1, 0.3.2 and 0.3.3 packages with [matching archive hashes](HISTORY.md). These commands are for disposable trusted ZIPs only. A working ledger or backup is never a test fixture.

~~~powershell
$v31 = 'C:\AlderTest\Alder-Bookkeeping-0.3.1-Portable-Windows-x64.zip'
$v32 = 'C:\AlderTest\Alder-Bookkeeping-0.3.2-Portable-Windows-x64.zip'
$v33 = 'C:\AlderTest\Alder-Bookkeeping-0.3.3-Portable-Windows-x64.zip'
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

The builder copies only the [release list](../packaging/release-files.json) to a temporary directory, builds the runtime and C# executables, checks the archive, runs the Python and portability suites, then writes a new `-local.zip` in `dist`. It refuses to overwrite a previous build. Review file additions in the release list before building changes. Build timestamps and toolchain details can change the ZIP digest. Only the tested 0.4.0 ZIP should match the published ZIP digest.

The [portable notes](../App/PORTABLE.md) explain the local runtime. **0.4.0 writes schema 3.** Follow [Start Here](../packaging/Start-Here.txt) for the current upgrade procedure.
