BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS users(
 id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE COLLATE NOCASE, password TEXT NOT NULL,
 mfa TEXT, counter INTEGER NOT NULL DEFAULT -1);
CREATE TABLE sessions(
 token TEXT PRIMARY KEY, actor INTEGER NOT NULL REFERENCES users(id), expires INTEGER NOT NULL);
CREATE TABLE failures(login TEXT NOT NULL, at INTEGER NOT NULL);
CREATE INDEX recent ON failures(at);
CREATE TABLE books(
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, practice INTEGER NOT NULL CHECK(practice IN (0,1)),
 country TEXT NOT NULL CHECK(country IN ('CA','US')), region TEXT NOT NULL, currency TEXT NOT NULL,
 config TEXT NOT NULL CHECK(json_valid(config)), locked TEXT NOT NULL DEFAULT '',
 archived INTEGER NOT NULL DEFAULT 0);
CREATE TABLE members(
 book INTEGER REFERENCES books(id), actor INTEGER REFERENCES users(id),
 role TEXT NOT NULL CHECK(role IN('Owner','Reviewer','Bookkeeper','Viewer')), PRIMARY KEY(book,actor));
CREATE TABLE accounts(
 book INTEGER REFERENCES books(id), code TEXT NOT NULL, name TEXT NOT NULL,
 kind TEXT NOT NULL CHECK(kind IN('Asset','Liability','Equity','Revenue','Expense')),
 control TEXT NOT NULL DEFAULT '', PRIMARY KEY(book,code));
CREATE TABLE journals(
 id INTEGER PRIMARY KEY, book INTEGER NOT NULL REFERENCES books(id), day TEXT NOT NULL,
 memo TEXT NOT NULL, kind TEXT NOT NULL, actor INTEGER NOT NULL REFERENCES users(id), stamp TEXT NOT NULL,
 reversal INTEGER UNIQUE, sealed INTEGER NOT NULL DEFAULT 0 CHECK(sealed IN (0,1)),
 UNIQUE(book,id), FOREIGN KEY(book,reversal) REFERENCES journals(book,id),
 CHECK(day GLOB '????-??-??' AND date(day,'+0 days') IS NOT NULL AND date(day,'+0 days')=day));
CREATE INDEX by_date ON journals(book,day,id);
CREATE TABLE lines(
 id INTEGER PRIMARY KEY, book INTEGER NOT NULL, journal INTEGER NOT NULL, code TEXT NOT NULL,
 amount INTEGER NOT NULL CHECK(typeof(amount)='integer' AND amount<>0 AND amount BETWEEN -999999999999 AND 999999999999),
 tag TEXT NOT NULL DEFAULT '', UNIQUE(book,id),
 FOREIGN KEY(book,journal) REFERENCES journals(book,id), FOREIGN KEY(book,code) REFERENCES accounts(book,code));
CREATE INDEX account_activity ON lines(book,code,journal);
CREATE INDEX entry_lines ON lines(book,journal);
CREATE TABLE events(
 id INTEGER PRIMARY KEY, book INTEGER NOT NULL REFERENCES books(id), kind TEXT NOT NULL, day TEXT NOT NULL,
 ref TEXT COLLATE NOCASE, journal INTEGER, parent INTEGER, data TEXT NOT NULL CHECK(json_valid(data)),
 actor INTEGER NOT NULL REFERENCES users(id), stamp TEXT NOT NULL,
 UNIQUE(book,id), UNIQUE(book,kind,ref), FOREIGN KEY(book,journal) REFERENCES journals(book,id),
 FOREIGN KEY(book,parent) REFERENCES events(book,id));
CREATE INDEX event_types ON events(book,kind,day);
CREATE INDEX event_links ON events(book,parent);
CREATE TABLE matches(
 book INTEGER NOT NULL, bankrow INTEGER NOT NULL, line INTEGER NOT NULL, closing INTEGER NOT NULL,
 PRIMARY KEY(book,bankrow), UNIQUE(book,line),
 FOREIGN KEY(book,bankrow) REFERENCES events(book,id), FOREIGN KEY(book,line) REFERENCES lines(book,id),
 FOREIGN KEY(book,closing) REFERENCES events(book,id));
CREATE TABLE files(
 event INTEGER PRIMARY KEY REFERENCES events(id), content BLOB NOT NULL CHECK(length(content) BETWEEN 1 AND 4194304));
CREATE TABLE audit(
 id INTEGER PRIMARY KEY, book INTEGER NOT NULL REFERENCES books(id), actor INTEGER NOT NULL REFERENCES users(id),
 stamp TEXT NOT NULL, action TEXT NOT NULL, detail TEXT NOT NULL);
CREATE INDEX audit_book ON audit(book,id);
CREATE TABLE receipts(
 actor INTEGER REFERENCES users(id), book INTEGER NOT NULL, request TEXT NOT NULL, digest TEXT NOT NULL, result TEXT NOT NULL,
 PRIMARY KEY(actor,book,request));
CREATE TRIGGER new_journal BEFORE INSERT ON journals BEGIN
 SELECT CASE WHEN NEW.sealed<>0 OR NEW.day <= (SELECT locked FROM books WHERE id=NEW.book)
 THEN RAISE(ABORT,'Posting period is locked or journal was already sealed') END;
END;
CREATE TRIGGER add_line BEFORE INSERT ON lines BEGIN
 SELECT CASE WHEN (SELECT sealed FROM journals WHERE id=NEW.journal)<>0 THEN RAISE(ABORT,'Sealed journal') END;
END;
CREATE TRIGGER seal BEFORE UPDATE ON journals BEGIN
 SELECT CASE WHEN OLD.sealed=1 OR NEW.sealed<>1 OR NEW.id<>OLD.id OR NEW.book<>OLD.book OR NEW.day<>OLD.day
 OR NEW.actor<>OLD.actor OR NEW.kind<>OLD.kind OR NEW.memo<>OLD.memo OR NEW.stamp<>OLD.stamp OR NEW.reversal IS NOT OLD.reversal
 THEN RAISE(ABORT,'Journal is immutable') END;
 SELECT CASE WHEN NEW.day <= (SELECT locked FROM books WHERE id=NEW.book) THEN RAISE(ABORT,'Period locked') END;
 SELECT CASE WHEN (SELECT count(DISTINCT code) FROM lines WHERE journal=NEW.id)<2
 OR (SELECT sum(amount) FROM lines WHERE journal=NEW.id)<>0 THEN RAISE(ABORT,'Unbalanced journal') END;
END;
CREATE TRIGGER keep_entry BEFORE DELETE ON journals BEGIN SELECT RAISE(ABORT,'Use a reversal'); END;
CREATE TRIGGER lock_forward BEFORE UPDATE OF locked ON books WHEN NEW.locked<OLD.locked
 BEGIN SELECT RAISE(ABORT,'Cannot move lock backwards'); END;
CREATE TRIGGER verify_event BEFORE INSERT ON events WHEN NEW.journal IS NOT NULL AND
 (SELECT sealed FROM journals WHERE id=NEW.journal)<>1 BEGIN SELECT RAISE(ABORT,'Unsealed journal'); END;
CREATE TRIGGER lines_UPDATE BEFORE UPDATE ON lines BEGIN SELECT RAISE(ABORT,'Immutable lines'); END;
CREATE TRIGGER lines_DELETE BEFORE DELETE ON lines BEGIN SELECT RAISE(ABORT,'Immutable lines'); END;
CREATE TRIGGER events_UPDATE BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'Immutable events'); END;
CREATE TRIGGER events_DELETE BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'Immutable events'); END;
CREATE TRIGGER accounts_UPDATE BEFORE UPDATE ON accounts BEGIN SELECT RAISE(ABORT,'Immutable accounts'); END;
CREATE TRIGGER accounts_DELETE BEFORE DELETE ON accounts BEGIN SELECT RAISE(ABORT,'Immutable accounts'); END;
CREATE TRIGGER files_UPDATE BEFORE UPDATE ON files BEGIN SELECT RAISE(ABORT,'Immutable files'); END;
CREATE TRIGGER files_DELETE BEFORE DELETE ON files BEGIN SELECT RAISE(ABORT,'Immutable files'); END;
CREATE TRIGGER matches_UPDATE BEFORE UPDATE ON matches BEGIN SELECT RAISE(ABORT,'Immutable matches'); END;
CREATE TRIGGER matches_DELETE BEFORE DELETE ON matches BEGIN SELECT RAISE(ABORT,'Immutable matches'); END;
CREATE TRIGGER audit_UPDATE BEFORE UPDATE ON audit BEGIN SELECT RAISE(ABORT,'Immutable audit'); END;
CREATE TRIGGER audit_DELETE BEFORE DELETE ON audit BEGIN SELECT RAISE(ABORT,'Immutable audit'); END;
CREATE TRIGGER receipts_UPDATE BEFORE UPDATE ON receipts BEGIN SELECT RAISE(ABORT,'Immutable receipts'); END;
CREATE TRIGGER receipts_DELETE BEFORE DELETE ON receipts BEGIN SELECT RAISE(ABORT,'Immutable receipts'); END;
PRAGMA user_version=1;
COMMIT;
