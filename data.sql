DROP TABLE IF EXISTS hodnoceni;
DROP TABLE IF EXISTS hra;

CREATE TABLE IF NOT EXISTS "hodnoceni" (
	"id" INTEGER UNIQUE,
	"hra_id" INTEGER,
	"doporucuje" INTEGER CHECK(doporucuje==1 or doporucuje==0),
	"pocet_hodin" INTEGER DEFAULT Null CHECK(pocet_hodin>0),
	"obsahuje_text" INTEGER DEFAULT 0 CHECK(obsahuje_text==1 or obsahuje_text==0),
	PRIMARY KEY("id"),
	FOREIGN KEY ("hra_id") REFERENCES "hra"("id")
	ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS "hra" (
	"id" INTEGER UNIQUE,
	"nazev" TEXT UNIQUE,
	"zanr" TEXT,
	"dostupna" INTEGER DEFAULT 1 CHECK(dostupna==1 or dostupna==0),
	"demo" INTEGER DEFAULT 0 CHECK(demo==0 or demo==1 or demo IS NULL),
	PRIMARY KEY("id")
);
