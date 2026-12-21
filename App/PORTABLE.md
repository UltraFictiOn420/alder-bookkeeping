# Alder Books Portable

Windows x64 local evaluation edition, prepared 20 December 2026 from Alder Bookkeeping 0.4.1. This folder contains the application source. The ledger uses format 3. Opening a format 1 or 2 copy first creates a verified, separate checkpoint beside it. The conversion preserves old matches and existing file identities and adds receipt checks. A failed migration rolls back the schema changes. Versions through 0.3.3 refuse it. Version 0.4.0 already uses format 3. There is no new claim of professional, tax, payroll or security readiness.

## Runtime

Double-click the executable at the top of the extracted folder. It uses the Windows .NET Framework GUI and starts App/Runtime/python.exe in isolated mode with Python user configuration and bytecode writes disabled. python312._pth restricts module lookup to the supplied standard library, private runtime and App. The server binds to 127.0.0.1 on a dynamically selected port. The default browser displays the interface and is not bundled. A browser extension or an untrusted host could observe the session. This is not a zero-trace system.

The desktop window controls the server using anonymous process pipes. An exclusive OS file lock prevents two instances of this copy. If the launcher exits unexpectedly, end of input also requests orderly shutdown. On startup and shutdown active sessions are cleared and the database is verified. On closing, the server stops accepting work, completes the current request and verifies a new backup before replacing the day's automatic copy. Save copy also offers a separate destination using the Windows file picker. Never disconnect the drive during these operations. A power loss or removal during a write cannot be made risk-free.

The local files remain readable outside the app by people with access to the drive. Use the supplied evaluation build with fictional information. Data file paths are derived from the portable folder, not from the current directory or the user's home directory. Browser exports, saved passwords, OS traces, page history and print jobs can remain on a PC. The display locale in this edition is scoped to the tab.

## Canadian deductions and cheque printing

See PAYROLL.md for supported pay dates, formulas, sources and limitations. The program works offline. The optional CRA check uses Launcher/RateReader.exe, built from RateReader.cs using Rebuild.cmd, to retrieve public T4127 guides over Windows HTTPS. Online checking defaults to off. No cloud account, subscription, online activation, API key or proprietary tax provider is required.

Use a current browser with CSS Letter printing support. Test alignment on plain paper, at actual size without headers and footers. The cheque panel fills fields on existing stock. It does not produce a magnetic bank line or a signature. A print request cannot verify physical output. Browser or printer history can contain sensitive data.

## Hands-on practice

Every new scenario contains linked fictional payroll, trading, inventory, financing, banking and evidence records. The prepared practice period starts on the first of the creation month, with a simulated payday on the 15th even if the real calendar is earlier. Review the next waiting shift before preparing a second run. Later periods can go beyond the current date. Use Custom run for employees you add manually.

Alder uses the bundled calculation for eligible Canadian examples, and a fixed fictional register for other examples. The 5% sales example is invented for arithmetic practice. A single-company cash exercise intentionally includes an erroneous duplicate journal, one missing receipt and a missing bank charge in the previous month. Complete all five checks in Practice. Never copy a practice book into a client ledger.

## Source and verification

The C# launcher is in Launcher/Launcher.cs. Rebuild.cmd uses the system Framework64 compiler and the included Alder.ico. Build only in a development copy. Runtime/ contains a reduced CPython 3.12.14 distribution with an unmodified interpreter and selected standard library components. Launcher/build_runtime.py documents the selection from an existing 64-bit Windows CPython 3.12 installation. Use a clean build tree and review updated dependencies and notices before a new distribution. The application has no pip dependencies.

From App on a development copy, run the Python tests with the supplied interpreter.

~~~cmd
Runtime\python.exe -I -B -S -X utf8 -m unittest discover -v
~~~

The executable also supports a developer-only --check switch that verifies startup, a local HTTP read, backup and shutdown. Run that command only on an extracted disposable copy. It creates the test copy's database and backup files. The optional browser test in tests/browser.cjs uses Node, Playwright and Chrome for development. Those tools are not needed for normal use.

The developer portability test, tests/portable_test.py, takes the path of a pristine extracted copy or the original ZIP and requires a separate developer Python with normal Windows standard libraries. It makes its own disposable working copies. Do not run it against any folder with existing books or on an untrusted archive.

## Test boundary

The packaged application was exercised on a single Windows 11 x64 system with Python deliberately absent from the subprocess search path. Checks included the native launcher diagnostic, verified backups, saved account and attachment, copy to a different path containing spaces and Unicode, fresh sign-in, duplicate-instance denial and missing-ledger refusal. The browser walkthrough also used an instrumented test copy of the launcher that sends its URL to Playwright instead of invoking the desktop browser. Windows 10, other PCs, physical media, sudden removal, managed-device policies, antivirus trust and the user's actual default browser association were not independently tested.

## Licence and dependencies

Alder's application and launcher source carry the existing AGPL-3.0-or-later notice in LICENSE. Its final distribution review is outstanding. The Lucide icon paths have separate terms in licenses/Lucide.txt. This application is independent of and not endorsed by the suppliers of its dependencies.

The CPython runtime and standard library retain the Python Software Foundation notices and Windows binary distribution conditions in Runtime/LICENSE.txt. Review the Microsoft Distributable Code conditions before use or further distribution. Those terms cover the included Microsoft components only. SQLite is used under its public domain dedication. Python uses OpenSSL libcrypto for hashing. See Runtime/OpenSSL-Apache-2.0.txt, Runtime/zlib.txt and the bundled Python notices for library terms. No external service, Python installation, online activation or payment is needed to run the program.

The application source includes all local changes in portable.py, the launcher, web/drive.js and the portable web interface. Recheck dependency licences, distribution permissions and source obligations before any public distribution.


## Maintenance release verification

The current format is 3. The first saved unfinished document creates an additional table for work in progress keyed by company, user and draft. The company database and all drafts travel together. Keep the old installation and a backup separate. Earlier applications do not understand the newer payroll and draft behaviour.

The folder tests/regression includes the eight scenarios first reproduced against 0.3.0 and additional browser, restart, keyboard and multi-page PDF checks. In a disposable developer copy from the App directory, with a developer Python, pypdf, Node, Playwright and Chrome available, use these commands.

~~~cmd
python -B tests\regression\check.py . --browser
python -B tests\regression\extended.py
python -B tests\regression\controls.py
python -B tests\regression\journey.py
python -B tests\regression\phase_a.py
python -B tests\regression\practice.py
python -B tests\upgrade_041.py ZIP_040 ZIP_041
python -B tests\regression\five_years.py
python -B tests\upgrade_040.py ZIP_033 ZIP_040
python -B tests\upgrade_current.py ZIP_031 ZIP_032 ZIP_040
python -B tests\upgrade.py PATH_TO_OLD_ZIP PATH_TO_NEW_ZIP
~~~

These dependencies are solely for development testing. The portable application uses its own runtime. The full application licence is in COPYING. The source for that text is the SPDX license-list-data file text/AGPL-3.0-or-later.txt. Third-party components keep their own terms.

The 0.4.1 tests cover software behaviour with synthetic data. They cannot verify a particular physical drive, bank stock, printer, live CRA lookup or the correctness of every tax situation. The separate source file PAYROLL.md describes calculation scope and upgrade assumptions.
