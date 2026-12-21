BEGIN IMMEDIATE;
CREATE TABLE reader_floor (id INTEGER PRIMARY KEY CHECK(id=1), minimum TEXT NOT NULL);
INSERT INTO reader_floor VALUES(1,'0.5.0');
CREATE INDEX IF NOT EXISTS by_journal ON lines(journal);
INSERT OR IGNORE INTO accounts(book,code,name,kind,control)
 SELECT id,'1160','Supplier credits receivable','Asset','suppliercredit' FROM books;
CREATE TABLE transfers (fingerprint TEXT NOT NULL, book INTEGER PRIMARY KEY REFERENCES books(id), owner INTEGER NOT NULL REFERENCES users(id), stamp TEXT NOT NULL, summary TEXT NOT NULL CHECK(json_valid(summary)), undone TEXT);
CREATE UNIQUE INDEX transfer_once ON transfers(owner,fingerprint) WHERE undone IS NULL;
PRAGMA user_version=4;
COMMIT;
