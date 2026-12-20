BEGIN IMMEDIATE;
ALTER TABLE matches RENAME TO original_matches;
CREATE TABLE matches(
 book INTEGER NOT NULL, bankrow INTEGER NOT NULL, line INTEGER NOT NULL, closing INTEGER NOT NULL,
 PRIMARY KEY(book,bankrow,line), UNIQUE(book,line),
 FOREIGN KEY(book,bankrow) REFERENCES events(book,id), FOREIGN KEY(book,line) REFERENCES lines(book,id),
 FOREIGN KEY(book,closing) REFERENCES events(book,id));
INSERT INTO matches SELECT book,bankrow,line,closing FROM original_matches;
DROP TABLE original_matches;
CREATE TRIGGER matches_UPDATE BEFORE UPDATE ON matches BEGIN SELECT RAISE(ABORT,'Immutable matches'); END;
CREATE TRIGGER matches_DELETE BEFORE DELETE ON matches BEGIN SELECT RAISE(ABORT,'Immutable matches'); END;
CREATE TABLE origin(identity TEXT PRIMARY KEY,started TEXT NOT NULL);
INSERT INTO origin SELECT lower(hex(randomblob(16))),datetime('now');
PRAGMA user_version=2;
COMMIT;
