local H=MortoizesWhisperHelper
local W=H.W
if not W then return end
local function version(addon) return GetAddOnMetadata and GetAddOnMetadata(addon,"Version") end
local function loaded(addon) return IsAddOnLoaded and IsAddOnLoaded(addon) end
local dbm={apiVersion=1,id="dbm",module="DBM",version=version("DBM-Core"),
    title={enUS="Boss status",huHU="Bossstátusz"}}
dbm.visible=function(ctx) return ctx.localOnly or W:KnownSender(ctx.sender) end
dbm.status=function()
    if not loaded("DBM-Core") or not DBM then return "unavailable" end
    if version("DBM-Core")~="10.1.13_alpha" then return "unknown","UNVERIFIED_VERSION" end
    return DBM.Options and DBM.Options.AutoRespond and "ready" or "inactive"
end
dbm.help=function(ctx)
    return {W:T("status - DBM boss status during an active boss fight.","status - DBM bossstátusz aktív bossfight közben.",ctx.language),
        W:T("DBM checks the sender and its AutoRespond setting; the raid leader can disable status whispers.","A DBM ellenőrzi a küldőt és az AutoRespond beállítást; az RL tilthatja a status whispert.",ctx.language)}
end
if dbm.version then W:RegisterProvider(dbm) end
local cell={apiVersion=1,id="cell",module="Cell",version=version("Cell"),
    title={enUS="Spell Request",huHU="Spell Request"}}
cell.visible=function(ctx)
    return ctx.localOnly or ctx.character and (UnitInRaid and UnitInRaid(ctx.character) or UnitInParty and UnitInParty(ctx.character)) and true or false
end
cell.status=function()
    if not loaded("Cell") or type(CellDB)~="table" then return "unavailable" end
    if version("Cell")~="r279-beta" then return "unknown","UNVERIFIED_VERSION" end
    local p=CellDB.spellRequest
    return type(p)=="table" and p.enabled and p.responseType=="whisper" and "ready" or "inactive"
end
cell.help=function(ctx)
    local lines={}
    local p=CellDB and CellDB.spellRequest
    for _,row in pairs(p and p.spells or {}) do
        if type(row)=="table" and type(row.keywords)=="string" and row.keywords~="" and type(row.spellId)=="number" then
            local label=row.spellId==10060 and "Power Infusion" or row.spellId==29166 and "Innervate" or GetSpellInfo and GetSpellInfo(row.spellId) or tostring(row.spellId)
            lines[#lines+1]=label..": "..row.keywords
        end
    end
    table.sort(lines)
    if #lines==0 then lines[1]=W:T("No configured Spell Request keyword.","Nincs beállított Spell Request kulcsszó.",ctx.language) end
    table.insert(lines,1,W:T("Cell keyword patterns; the original conditions apply. No automatic cast.","Cell kulcsszóminták; az eredeti feltételek érvényesek. Nincs automatikus cast.",ctx.language))
    return lines
end
if cell.version then W:RegisterProvider(cell) end
