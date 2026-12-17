-- Route only this addon's ElvUI pages through the optional owned adapter.
local function MortoizeSelectGroup(dialog, app, ...)
 local engine = ElvUI and ElvUI[1]
 if app == 'ElvUI' and engine and engine.Mortoize and type(engine.Mortoize.SelectOptionsPath) == 'function' and type(engine.MortoizeOpenOptions) == 'function' then
  return engine:MortoizeOpenOptions({...})
 end
 return dialog:SelectGroup(app, ...)
end
-- End owned options route adapter.
local ADDON=...
local H={name=ADDON or "Mortoizes_WhisperHelper",version="0.2.4-RC1"}
MortoizesWhisperHelper=H
H.E=ElvUI and ElvUI[1]
H.W=type(LibStub)=="table" and LibStub.GetLibrary and LibStub:GetLibrary("LibMortoizeWhisper-1.0",true)
H.title="|cff76b8e7Mortoize's|r |cffd7b56dWhisperHelper|r"
H.gold,H.blue={215/255,181/255,109/255,1},{118/255,184/255,231/255,1}
function H:T(en,hu) return self.W:T(en,hu) end
function H:Print(text) if DEFAULT_CHAT_FRAME then DEFAULT_CHAT_FRAME:AddMessage(self.title..": "..tostring(text)) end end
function H:Initialize()
    if self.initialized or not self.W then return end
    local db=MortoizesWhisperHelperDB
    if type(db)~="table" then db={} end
    self.readOnly=type(db.schema)=="number" and db.schema>1 or false
    if self.readOnly then self.db={schema=1,language="huHU",publishInviteWord=false}
    else
        db.schema=1;db.language=db.language=="enUS" and "enUS" or "huHU"
        db.publishInviteWord=db.publishInviteWord==true
        MortoizesWhisperHelperDB=db;self.db=db
    end
    self.W.settings.language=self.db.language
    self.W.settings.publishInviteWord=self.db.publishInviteWord
    self.initialized=true
    self:InstallOptions()
end
function H:Changed()
    local E=self.E
    if E and E.Libs and E.Libs.AceConfigRegistry then E.Libs.AceConfigRegistry:NotifyChange("ElvUI") end
end
function H:Open(page)
    if not self.initialized then self:Initialize() end
    if not self.initialized or not self.E then return end
    if InCombatLockdown and InCombatLockdown() then
        self.pendingPage=page or "catalogue"
        self:Print(self:T("Configuration will open after combat.","A konfiguráció harc után nyílik meg."));return
    end
    self:InstallOptions()
    local E=self.E
    local dialog=E.Libs and E.Libs.AceConfigDialog
    if not (dialog and dialog.OpenFrames and dialog.OpenFrames.ElvUI) then E:MortoizeOpenOptions() end
    self:InstallOptions();dialog=E.Libs and E.Libs.AceConfigDialog
    if dialog and dialog.SelectGroup then MortoizeSelectGroup(dialog, "ElvUI","mortoizesWhisperHelper",page or "catalogue") end
end
function H:Catalogue()
    local text={}
    for _,id in ipairs(self.W:IDs(true)) do
        local p=self.W.HelpProvider and self.W:HelpProvider(id,self.W:Context(UnitName("player"),nil,true)) or self.W.providers[id]
        if p then
            text[#text+1]="|cffd7b56d"..(p.module or id).."|r"
            local language=self.DocumentationLocale and self.DocumentationLocale:Language()or self.db.language
            text[#text+1]=self.W.Catalogue and self.W:Catalogue(id,language) or self.W:Preview(id,language)
        end
    end
    local result=table.concat(text,"\n\n")
    local locale=self.DocumentationLocale
    local q=locale and locale:Fold(self.search or "")or(self.search or ""):lower()
    if q=="" then return result end
    local found={}
    for line in result:gmatch("[^\n]+") do if(locale and locale:Contains(line,q))or(not locale and line:lower():find(q,1,true))then found[#found+1]=line end end
    return #found>0 and table.concat(found,"\n") or self:T("No matches.","Nincs találat.")
end
function H:Guide(chapter)
    local sections={
        {self:T("Getting started","Kezdés"),self:T(
            "Whisper ?help to a player running an integrated addon. ?help dkp lists DKP commands. The sender needs no addon. Public command guides remain readable when a bridge is unavailable; execution availability is shown separately.",
            "Írj ?help whispert egy integrált addont használó játékosnak. A ?help dkp a DKP-parancsokat sorolja. A kérdezőnél nem kell addon. A parancsleírás hiányzó bridge mellett is olvasható; a végrehajtás elérhetősége külön látszik.")},
        {self:T("Requests and results","Kérelmek és eredmények"),self:T(
            "Main/alt and DKP-bank are different relationships. ?main only clarifies; ?grm main MainName and ?dkp link MainName submit different requests. Received means awaiting officer approval. No request is created by help or local preview.",
            "A main/alt és a DKP-bank külön kapcsolat. A ?main csak pontosít; a ?grm main Mainnév és ?dkp link Mainnév két külön kérelem. A beérkezett kérelem officer jóváhagyására vár. A súgó és a helyi előnézet nem indít kérelmet.")},
        {self:T("Invitations and interruptions","Meghívás és megszakítás"),self:T(
            "AutoInvite must be started in MRC. Help does not start it. A stopped invitation attempt is not saved for later. Ask the organizer for a custom word. Reserved command words cannot start AutoInvite. Commands are complete, independent messages; there is no hidden numbered menu.",
            "Az AutoInvite-ot az MRC-ben külön kell indítani. A súgó nem indítja el. Leállított állapotban a próbálkozás nem marad későbbi végrehajtásra. Egyedi meghívási szót a szervezőtől kérj. Foglalt parancsszóval az AutoInvite nem indítható. A parancsok teljes, önálló üzenetek; nincs rejtett számozott menü.")},
        {self:T("Compatibility and privacy","Kompatibilitás és adatvédelem"),self:T(
            "Compatibility uses provider ABI1 and optional capabilities, not equal addon RC labels. Products can be updated independently; restart the entire client after installing new files. The embedded motor works without Helper. DKP balance formatting is retained; DBM and Cell keep their own rules. No private chat transcript is saved.",
            "A kompatibilitást a provider ABI1 és az opcionális képességek adják, nem azonos addon-RC címkék. A termékek külön frissíthetők; új fájlok telepítése után teljes kliensrestart kell. A beágyazott motor Helper nélkül is működik. A DKP-egyenlegválasz formátuma megmarad; a DBM és Cell saját szabályait követi. Privát whispernaplót nem mentünk.")}
    }
    local result={}
    for i,section in ipairs(sections) do
        if not chapter or chapter==i or (self.search or "")~="" then
            local text=section[1].."\n"..section[2]
            if (self.search or "")=="" or text:lower():find(self.search:lower(),1,true) then result[#result+1]=text end
        end
    end
    return #result>0 and table.concat(result,"\n\n") or self:T("No matches.","Nincs találat.")
end
SLASH_MORTOIZESWHISPERHELPER1="/mwh"
SlashCmdList.MORTOIZESWHISPERHELPER=function(text)
    text=H.W and H.W:Trim(text) or ""
    if text=="status" then H:Open("general");return end
    if text~="" and text~="help" then H.previewQuery=text end
    H:Open(text=="help" and "help" or "catalogue")
end
H.frame=CreateFrame("Frame")
for _,event in ipairs({"PLAYER_LOGIN","ADDON_LOADED","PLAYER_REGEN_ENABLED"}) do H.frame:RegisterEvent(event) end
H.frame:SetScript("OnEvent",function(_,event,addon)
    if event=="PLAYER_LOGIN" or event=="ADDON_LOADED" and addon==H.name and IsLoggedIn and IsLoggedIn() then H:Initialize()
    elseif event=="ADDON_LOADED" and H.initialized then H:InstallOptions()
    elseif event=="PLAYER_REGEN_ENABLED" and H.pendingPage then local page=H.pendingPage;H.pendingPage=nil;H:Open(page) end
end)
