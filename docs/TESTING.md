# Build and verify Alder 0.3.3

## Verification record

Tests ran on Windows x64 with disposable ledgers and fictional people. The results below are software checks. They do not certify bookkeeping, payroll, security or tax compliance.

| Check | Result |
|---|---|
| Application suite | 114 tests passed in the imported source and again in a fresh build using the bundled interpreter. |
| Independent acceptance suite | 30 checks passed against the current source. The separately supplied reviewer script stays outside this repository. |
| Banking | 501 equal amounts required an explicit choice. A $40 receipt and a $60 receipt less a $3 fee matched $97. An incorrect balance rolled the match back. |
| Closing | A separate session recording a $999 sale invalidated the approval. Rechecking a different period left the earlier review usable. |
| Employee and company cases | Six Alberta exercises, employment dates, pay changes, approval and leave decisions passed. |
| Browser and document output | Draft recovery, permission checks, keyboard sorting, a 390-pixel sales view and a three-page invoice with all 60 lines passed. |
| Previous files | A 0.3.2 copy migrated to format 2. Versions 0.3.1 and 0.3.2 refused it without changing the file. |
| Desktop and portable | Tested the launcher, browser session, backup and exit, second folder with spaces and accented characters, new sign-in, attachments, unfinished work, duplicate launch and missing-ledger refusal. |
| Guide | 383 unique articles, working internal links, searches, reset and narrow viewport passed. The generator reproduced the shipped HTML digest. |
| Release | The 134 ZIP entries passed the file checks. The original archive SHA-256 appears in [SHA256SUMS.txt](../SHA256SUMS.txt). |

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
~~~

From the repository root, `python -B tools/manual.py` regenerates the offline handbook in `docs` from the help index and report definitions. Run `node tools/manual-test.cjs` to test the handbook.

## Verify a downloaded ZIP

Start in the repository root. Replace the sample paths with the location of the trusted, pristine Windows package. The first check reads the archive without extracting it. The next two commands run the software in temporary working folders.

~~~powershell
$zip = 'C:\AlderTest\Alder-Bookkeeping-0.3.3-Portable-Windows-x64.zip'
python -B tools/portable.py --verify $zip
python -B App/tests/portable_test.py $zip
python -B tools/ui-test.py $zip
~~~

To repeat the format upgrade tests, use separately preserved 0.3.1 and 0.3.2 packages with [matching archive hashes](HISTORY.md). These commands are for disposable trusted ZIPs only. A working ledger or backup is never a test fixture.

~~~powershell
$v31 = 'C:\AlderTest\Alder-Bookkeeping-0.3.1-Portable-Windows-x64.zip'
$v32 = 'C:\AlderTest\Alder-Bookkeeping-0.3.2-Portable-Windows-x64.zip'
python -B App/tests/upgrade_current.py $v31 $v32 $zip
~~~

## Build a Windows package

Use a clean 64-bit Windows CPython 3.12.14 installation with its normal standard library, SQLite and the Framework64 .NET Framework C# compiler. The [runtime builder](../App/Launcher/build_runtime.py) lists the DLLs it expects. The portable download already includes these runtime components.

~~~powershell
python -B tools/portable.py --build
~~~

The builder copies only the [release list](../packaging/release-files.json) to a temporary directory, builds the runtime and C# executables, checks the archive, runs the Python and portability suites, then writes a new `-local.zip` in `dist`. It refuses to overwrite a previous build. Review file additions in the release list before building changes. Build timestamps and toolchain details can change the ZIP digest. Only the original 0.3.3 release should match the published ZIP digest.

The original [portable notes](../App/PORTABLE.md) include historical maintenance instructions for schema 1. **0.3.3 writes schema 2.** Follow [Start Here](../packaging/Start-Here.txt) for the current upgrade procedure.
