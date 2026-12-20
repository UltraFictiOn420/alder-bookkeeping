-- A document receipt must point to the purchase and its original journal.
-- Older unparented journal files stay untouched.
BEGIN IMMEDIATE;
CREATE UNIQUE INDEX receipt_content ON events(book,parent,json_extract(data,'$.sha256'))
 WHERE kind='File' AND parent IS NOT NULL;
CREATE TRIGGER purchase_receipt BEFORE INSERT ON events
 WHEN NEW.kind='File' AND NEW.parent IS NOT NULL BEGIN
 SELECT CASE WHEN NOT EXISTS(
  SELECT 1 FROM events e WHERE e.book=NEW.book AND e.id=NEW.parent
  AND e.kind IN ('Bill','Expense') AND e.journal=NEW.journal
 ) THEN RAISE(ABORT,'Receipt does not match the purchase journal') END;
END;
PRAGMA user_version=3;
COMMIT;
