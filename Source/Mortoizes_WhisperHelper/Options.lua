-- Select only at the native constructor boundary; base retains its semantic kind.
local function MortoizeNativeWidget(gui,kind)
 if gui and gui.GetWidgetVersion and gui:GetWidgetVersion(kind..'-ElvUI')then return kind..'-ElvUI'end
 return kind
end
local H=MortoizesWhisperHelper
local inputs=setmetatable({},{__mode="k"})
local leases=setmetatable({},{__mode="k"})
local owners=setmetatable({},{__mode="k"})
function H:Focus(edit,off)
    local r=inputs[edit];if not r or not r.border then return end
    local active=not off and r.acquired and not r.disabled and edit:IsVisible() and edit:HasFocus()
    if not active and r.active then
        r.painting=true;r.border:SetBackdropBorderColor(unpack(r.rest));r.painting=nil;r.active=nil
        if r.blink~=nil and edit.SetBlinkSpeed then edit:SetBlinkSpeed(r.blink) end
    elseif active then
        if not r.active then r.rest={r.border:GetBackdropBorderColor()};r.active=true;r.blink=edit.GetBlinkSpeed and edit:GetBlinkSpeed() end
        r.painting=true;r.border:SetBackdropBorderColor(unpack(self.blue));r.painting=nil
        if edit.SetBlinkSpeed then edit:SetBlinkSpeed(.5) end
    end
end
function H:ReleaseSection(owner)
    local surface=owners[owner];if not surface then return end
    owners[owner]=nil;local lease=leases[surface];lease.count=lease.count-1
    if lease.count==0 then lease.painting=true;surface:SetBackdropBorderColor(unpack(lease.color));lease.painting=nil;leases[surface]=nil end
end
function H:Widgets()
    local gui=LibStub("AceGUI-3.0",true);if not gui then return end
    if not gui:GetWidgetVersion("MWHInput") then
        gui:RegisterWidgetType("MWHInput",function()
            local w=gui:Create(MortoizeNativeWidget(gui,"EditBox"));w.type="MWHInput"
            local r={};inputs[w.editbox]=r
            local acquire,release,disabled=w.OnAcquire,w.OnRelease,w.SetDisabled
            local function style()
                local border=w.editbox.backdrop
                if r.border~=border then H:Focus(w.editbox,true);r.border=border end
                if border and hooksecurefunc and not r.hooked then
                    r.hooked=true
                    hooksecurefunc(border,"SetBackdropBorderColor",function(_,a,b,c,d)
                        if r.active and not r.painting then
                            if a~=H.blue[1] or b~=H.blue[2] or c~=H.blue[3] then r.rest={a,b,c,d or 1} end
                            r.painting=true;border:SetBackdropBorderColor(unpack(H.blue));r.painting=nil
                        end
                    end)
                end
                H:Focus(w.editbox)
            end
            w.editbox:HookScript("OnEditFocusGained",style)
            w.editbox:HookScript("OnEditFocusLost",function() H:Focus(w.editbox,true) end)
            w.frame:HookScript("OnShow",style)
            w.frame:HookScript("OnHide",function() w.editbox:ClearFocus();H:Focus(w.editbox,true) end)
            w.OnAcquire=function(self) acquire(self);r.acquired=true;r.disabled=false;style() end
            w.OnRelease=function(self) w.editbox:ClearFocus();H:Focus(w.editbox,true);r.acquired=false;if release then release(self) end end
            w.SetDisabled=function(self,value) r.disabled=value;disabled(self,value);if value then w.editbox:ClearFocus() end;style() end
            return w
        end,1)
    end
    if not gui:GetWidgetVersion("MWHSection") then
        gui:RegisterWidgetType("MWHSection",function()
            local w=gui:Create("Label");w.type="MWHSection";local release=w.OnRelease
            w.frame:EnableMouse(false)
            w.frame:HookScript("OnShow",function()
                local p=w.parent;local surface=p and p.content and p.content:GetParent()
                if not surface or not surface.GetBackdropBorderColor then return end
                if owners[w]~=surface then
                    H:ReleaseSection(w);local lease=leases[surface]
                    if not lease then lease={count=0,color={surface:GetBackdropBorderColor()}};leases[surface]=lease end
                    lease.count=lease.count+1;owners[w]=surface
                end
                if hooksecurefunc and not surface.mwhSectionHook then
                    surface.mwhSectionHook=true
                    hooksecurefunc(surface,"SetBackdropBorderColor",function(_,a,b,c,d)
                        local lease=leases[surface]
                        if lease and lease.count>0 and not lease.painting then
                            if a~=H.gold[1] or b~=H.gold[2] or c~=H.gold[3] then lease.color={a,b,c,d or 1} end
                            lease.painting=true;surface:SetBackdropBorderColor(unpack(H.gold));lease.painting=nil
                        end
                    end)
                end
                local lease=leases[surface];lease.painting=true;surface:SetBackdropBorderColor(unpack(H.gold));lease.painting=nil
            end)
            w.frame:HookScript("OnHide",function() H:ReleaseSection(w) end)
            w.OnRelease=function(self) H:ReleaseSection(self);if release then release(self) end end
            return w
        end,1)
    end
    return true
end
function H:InstallOptions()
    if not self.initialized or not self.E then return end
    local function install()
        local E=H.E;if not E.Options or not E.Options.args then return end
        if E.Options.args.mortoizesWhisperHelper then return end
        local widgets=H:Widgets()
        local function name(en,hu) return function() return H:T(en,hu) end end
        local function section(en,hu,n,args)
            if widgets then args.border={type="description",name=" ",order=-100,width="full",dialogControl="MWHSection"} end
            return {type="group",inline=true,order=n,name=function() return "|cffd7b56d"..H:T(en,hu).."|r" end,args=args}
        end
        local function reading()
            return section("Reading","Olvasás",1,{
                language={type="select",order=1,name=name("Language","Nyelv"),values={huHU="Magyar",enUS="English"},disabled=function() return H.readOnly end,
                    get=function() return H.db.language end,set=function(_,v) H.db.language=v;H.W.settings.language=v;H:Changed() end},
                search={type="input",order=2,width="double",name=name("Search","Keresés"),dialogControl=widgets and "MWHInput" or nil,
                    get=function() return H.search or "" end,set=function(_,v) H.search=v;H:Changed() end}
            })
        end
        local function helpPage(chapter)
            return {reading=reading(),reader=section("Guide","Útmutató",2,{
                text={type="description",order=1,width="full",fontSize="medium",name=function() return H:Guide(chapter) end}
            })}
        end
        local help={type="group",order=3,name=name("Help","Súgó"),childGroups="tree",args=helpPage()}
        local names={{"start","Getting started","Kezdés"},{"requests","Requests","Kérelmek"},{"invite","Invitations","Meghívás"},{"compatibility","Compatibility","Kompatibilitás"}}
        for i,row in ipairs(names) do local n=i;help.args[row[1]]={type="group",order=10+i,name=name(row[2],row[3]),args=helpPage(n)} end
        E.Options.args.mortoizesWhisperHelper={type="group",name=H.title,order=118,childGroups="tree",args={
            general={type="group",order=1,name=name("Overview","Áttekintés"),args={
                state=section("Available services","Elérhető szolgáltatások",1,{
                    status={type="description",order=1,width="full",name=function() return H.W:Diagnostics() end},
                    note={type="description",order=2,width="full",name=name("Commands use the original addon permissions. Manage requests in GRM or GuildDKP; start invitations in MRC.","A parancsok az eredeti addon jogosultságait követik. Kérelmeket a GRM-ben vagy GuildDKP-ban intézz; meghívást az MRC-ben indíts.")}
                }),
                publishing=section("Invitation word","Meghívási szó",2,{
                    share={type="toggle",order=1,width="full",name=name("Share a custom word with eligible requesters","Egyedi szó megosztása az engedett kérdezőkkel"),disabled=function() return H.readOnly end,
                        get=function() return H.db.publishInviteWord end,set=function(_,v) H.db.publishInviteWord=v;H.W.settings.publishInviteWord=v;H:Changed() end},
                    note={type="description",order=2,width="full",name=name("Off by default. This does not start AutoInvite or change sender permissions. The default + is shown to eligible requesters.","Alapból kikapcsolt. Nem indít AutoInvite-ot és nem módosít küldői jogosultságot. Az alap + az engedett kérdezőknek megjelenik.")}
                })
            }},
            catalogue={type="group",order=2,name=name("Commands and preview","Parancsok és előnézet"),args={
                reading=reading(),
                commands=section("Commands","Parancsok",2,{text={type="description",order=1,width="full",fontSize="medium",name=function() return H:Catalogue() end}}),
                preview=section("Local preview; no chat is sent","Helyi előnézet; nem küld chatet",3,{
                    query={type="input",order=1,width="full",name=name("Help topic, for example dkp or grm profile","Súgótéma, például dkp vagy grm profile"),dialogControl=widgets and "MWHInput" or nil,
                        get=function() return H.previewQuery or "" end,set=function(_,v) H.previewQuery=H.W:Trim(v):gsub("^%?help%s*","");H:Changed() end},
                    output={type="description",order=2,width="full",fontSize="medium",name=function() return H.W:Preview(H.previewQuery or "",H.DocumentationLocale and H.DocumentationLocale:Language()or H.db.language) end}
                })
            }},help=help
        }}
    end
    if not self.pluginRegistered then
        local plugin=LibStub("LibElvUIPlugin-1.0",true)
        if plugin then plugin:RegisterPlugin(self.name,install);self.pluginRegistered=true end
    end
    install()
end
