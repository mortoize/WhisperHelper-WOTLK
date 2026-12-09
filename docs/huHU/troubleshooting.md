# Állapotok és hibaelhárítás

A nyitó `?help` külön jelöli a működő szolgáltatást és a puszta parancsleírást. A `?help grm`, `?help grm prof` és `?help grm spec druid` hiányzó bridge vagy várakozó roster mellett is olvasható. A leírás nem vesz át végrehajtást: minden kérelemhez a natív addon és a saját jogosultsági/jóváhagyási ellenőrzése kell. A privát meghívási szó és a Cell beállított kulcsszavai továbbra csak a natív adapter szabályai szerint láthatók.

A `/mwh` a teljes helyi katalógust és a providerdiagnosztikát mutatja. Whisperküldés nélkül tartalmaz minden témát és Classt. A távoli témasúgó oldalanként legfeljebb három, UTF-8-biztos üzenet, a folytatóparanccsal együtt. Új helpkérés vagy művelet megszünteti az elavult, el nem küldött súgót.

A végső eredmények elsőbbséget kapnak az értesítések és a help előtt. A válaszsor legfeljebb 32 üzenet; a végeredmény 60 másodpercig várhat és legfeljebb három sikertelen küldési próbája lehet. A sikeres küldési API-hívás nem szerveres kézbesítési visszaigazolás. A DKP csak sikeres küldés után jelöli értesítettnek a kérelmet; sikertelen vagy elutasított sorba állítás nem teszi ezt meg. A lejárt, érvénytelenített és hibás kimenet számlálva van. A hiteles állapot a provider saját kérelemkezelőjében található.

A kompatibilitást a provider ABI1 és az opcionális képességek adják, nem azonos addon-RC címkék. Minden termék külön frissíthető. A kiválasztott embedded LibStub minor egy közös figyelőt működtet; új addonfájlok telepítése után teljes kliensrestart kell. A Helper opcionális; a GRM, GuildDKP és MRC saját tárat, jogokat és natív műveleteket kezel. Privát whispernaplót nem mentünk.

Az új, részletes részek magyarul és angolul készültek. A meglévő fordítások megmaradnak; az új, még nem fordított mondatok angol fallbacket használnak. Ez nem változtat játékosnevet, parancsot, mentett adatot vagy kliensnyelvet.


A nyitó ?help modulonként külön sort ad, legfeljebb öt üzenetben. A GRM tagolt témasúgója legfeljebb 16 üzenet; a kifejezetten kért oldalak legfeljebb három üzenetesek. A ?grm és az üres ?grm profile használati útmutató; nem kérelem. A saját Class specjei és mind a 11 szakma az első oldalon látható. A /mwh status közvetlenül az áttekintést nyitja: ott külön látszik a kliens Guild Note- és Officer Note-írási válasza, a GRM kérelemkezelési joga és a roster állapota. A küldő tagságának elutasítása nem a fogadó note-jogának hiánya.


Új rövid parancsok: ?grm spec Fury, ?grm gs 6400, ?grm prof Eng JC. Ezek csak a megnevezett mezőről küldenek jóváhagyandó profilkérelmet; teljes profil törlésére nem használhatók. Mezők együtt: ?grm profile Fury 6400 (Eng, JC); a spec és GS között szóköz vagy vessző is lehet. A saját Classod értékeit használd. A ?grm spec és a ?grm spec warrior/all súgó, a ?grm spec Fury értékbeküldés. Az új GRM-súgó címmel, külön értéksorokkal, beküldési példákkal és eredménymagyarázattal érkezik. A teljes kért spec-/szakmalista több üzenetben automatikusan kijön; a régi explicit oldalszám továbbra működik.
