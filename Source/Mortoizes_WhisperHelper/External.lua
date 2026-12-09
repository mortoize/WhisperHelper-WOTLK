local H=MortoizesWhisperHelper
local W=H.W
if not W then return end
local function version(addon) return GetAddOnMetadata and GetAddOnMetadata(addon,"Version") end
local function loaded(addon) return IsAddOnLoaded and IsAddOnLoaded(addon) end
local dbm={apiVersion=1,id="dbm",module="DBM",version=version("DBM-Core"),
    title={enUS="Boss status",huHU="Bossstátusz"},helpWhenUnavailable=true}
dbm.visible=function(ctx) return ctx.localOnly or W:KnownSender(ctx.sender) end
dbm.status=function()
    if not loaded("DBM-Core") or not DBM then return "unavailable" end
    if type(DBM.CHAT_MSG_WHISPER)~="function" or type(DBM.Options)~="table" then return "unknown","MISSING_CAPABILITY" end
    return DBM.Options and DBM.Options.AutoRespond and "ready" or "inactive"
end
dbm.topics={"conditions"}
dbm.help=function(ctx,topic)
    if topic and topic~="conditions" and topic~="status" then return {W:T("Topic not found. Use ?help dbm.","Nincs ilyen téma. Használd: ?help dbm.",ctx.language)} end
    return {W:T("status - DBM boss status during an active boss fight.","status - DBM bossstátusz aktív bossfight közben.",ctx.language),
        W:T("DBM checks the sender and its AutoRespond setting; the raid leader can disable status whispers.","A DBM ellenőrzi a küldőt és az AutoRespond beállítást; az RL tilthatja a status whispert.",ctx.language)}
end
dbm.stamp=function() return tostring(DBM and DBM.Options and DBM.Options.AutoRespond).."/"..tostring(DBM and DBM.CHAT_MSG_WHISPER) end
if dbm.version then W:RegisterProvider(dbm) end
local cell={apiVersion=1,id="cell",module="Cell",version=version("Cell"),
    title={enUS="Spell Request",huHU="Spell Request"},helpWhenUnavailable=true}
cell.visible=function(ctx)
    return ctx.localOnly or ctx.character and (UnitInRaid and UnitInRaid(ctx.character) or UnitInParty and UnitInParty(ctx.character)) and true or false
end
cell.status=function()
    if not loaded("Cell") or type(CellDB)~="table" then return "unavailable" end
    if type(CellDB.spellRequest)~="table" then return "unknown","MISSING_CAPABILITY" end
    local p=CellDB.spellRequest
    return type(p)=="table" and p.enabled and p.responseType=="whisper" and "ready" or "inactive"
end
cell.topics={"conditions"}
cell.stamp=function()
    local p=CellDB and CellDB.spellRequest
    if type(p)~="table" then return "missing" end
    local parts={}
    local function add(value)local v=tostring(value);parts[#parts+1]=#v..":"..v end
    for _,key in ipairs({"enabled","responseType","checkIfExists","knownSpellsOnly","freeCooldownOnly","replyCooldown","timeout","replyAfterCast"}) do add(p[key]) end
    local rows={}
    for _,row in pairs(type(p.spells)=="table" and p.spells or {}) do
        if type(row)=="table" then local key=tostring(row.spellId)..":"..tostring(row.keywords);rows[#rows+1]=#key..":"..key end
    end
    table.sort(rows);for _,row in ipairs(rows) do add(row) end
    return table.concat(parts,"/")
end
cell.help=function(ctx,topic)
    if topic and topic~="conditions" and topic~="spells" then return {W:T("Topic not found. Use ?help cell.","Nincs ilyen téma. Használd: ?help cell.",ctx.language)} end
    if topic=="conditions" then return {
        W:T("Cell shows a Spell Request on an available group unit; it does not cast the Spell.","A Cell elérhető csoporttagon jeleníti meg a Spell Requestet; nem castolja a Spellt.",ctx.language),
        W:T("Native settings can require a known Spell, a free Cooldown and absence of the requested Buff. A Cooldown reply is not a cast confirmation.","A natív beállítás előírhat ismert Spellt, szabad Cooldownt és a kért Buff hiányát. A Cooldown-válasz nem cast-visszaigazolás.",ctx.language),
        W:T("Keywords are case-insensitive Lua patterns. The original Cell sender, visible-unit and request conditions still apply.","A kulcsszavak kis- és nagybetűtől független Lua-minták. A Cell eredeti küldő-, látható-unit- és kérési feltételei érvényesek.",ctx.language)} end
    local lines={}
    local p=CellDB and CellDB.spellRequest
    if cell.status()~="ready" then return {
        W:T("Cell Spell Request is not active here. Ask the receiver about their settings; no Spell was requested.","A Cell Spell Request nálam nem aktív. A fogadótól kérdezz a beállításairól; nem indult Spell Request.",ctx.language),
        "?help cell conditions"} end
    for _,row in pairs(p and p.spells or {}) do
        if type(row)=="table" and type(row.keywords)=="string" and row.keywords~="" and type(row.spellId)=="number" then
            local label=row.spellId==10060 and "Power Infusion" or row.spellId==29166 and "Innervate" or GetSpellInfo and GetSpellInfo(row.spellId) or tostring(row.spellId)
            lines[#lines+1]=label..": "..row.keywords
        end
    end
    table.sort(lines)
    if #lines==0 then lines[1]=W:T("No configured Spell Request keyword.","Nincs beállított Spell Request kulcsszó.",ctx.language) end
    table.insert(lines,1,W:T("Cell keyword patterns; no automatic cast. Conditions: ?help cell conditions.","Cell kulcsszóminták; nincs automatikus cast. Feltételek: ?help cell conditions.",ctx.language))
    return lines
end
if cell.version then W:RegisterProvider(cell) end
