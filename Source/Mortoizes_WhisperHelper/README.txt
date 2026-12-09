Mortoize's WhisperHelper 0.1.0-RC1
Original WoW 3.3.5a / build 12340 / Interface 30300 / Lua 5.1.
Requires ElvUI WotLK fork. /mwh opens its native ElvUI configuration.

HU
?help: az adott fogadó parancsai. ?help dkp / grm / invite: modulonkénti súgó.
?help grm profile: profilpéldák. ?help main: a két külön kapcsolat magyarázata.
?help dkp en / hu: a kérés nyelve. A kérdezőnél nem szükséges addon.
?main csak pontosít; nem hoz létre kérelmet.
?dkp és ?dkp Karakternév megmarad; ?dkp link Mainnév: DKP-bankkérelem.
?grm main Mainnév / none: main/alt-kérelem.
?profile ... és ?grm profile ...: profilkérelem.
Az eredeti officer-jóváhagyás, note-ack és invite-jogosultság érvényes.
AutoInvite továbbra külön indítandó az MRC-ben; a súgó nem indítja el.
Az egyedi meghívási szó alapból nem publikus. A + az engedett kérdezőknek látszik.
Privát chatet nem naplózunk. Az előnézet és keresés nem küld chatet.

EN
?help lists this receiver's services; ?help dkp / grm / invite scopes the help.
?help grm profile provides examples. ?help main explains the two relationships.
?main only clarifies and never creates a request.
?dkp [CharacterName] retains balance compatibility; ?dkp link MainName requests a DKP-bank link.
?grm main MainName / none requests a main/alt relationship.
?profile ... / ?grm profile ... requests a profile change.
Existing officer approvals, note acknowledgements and invite authorization apply.
AutoInvite must still be started in MRC. Help and preview never start it.
No private chat transcript is saved. Custom invitation words are private by default.

Install the matching GuildDKP 0.15.0-RC1, GRM 2.8.0-RC1 and MRC 0.1.6-RC1
together; then fully restart the client. The embedded motor works without
this optional configuration addon. Old local handlers require updating.
Read-only DBM 10.1.13_alpha / Cell r279-beta help adapters do not take over
their native handlers. Unknown versions are not advertised as supported.
Native client/server/render testing remains separate from offline checks.
