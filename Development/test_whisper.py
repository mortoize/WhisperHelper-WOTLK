"""Real Lua 5.1 library/providers and request handlers; no game or network operations."""
from pathlib import Path
import argparse, itertools, json, zipfile, importlib.util, sys
from lupa.lua51 import LuaRuntime

DEV=Path(__file__).resolve().parent
ROOT=DEV.parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--bundle',type=Path)
parser.add_argument('--native',action='store_true')
args=parser.parse_args()
archive=zipfile.ZipFile(args.bundle) if args.bundle else None

def source(addon,name):
    if archive:return archive.read(addon+'/'+name.replace('\\','/')).decode('utf-8-sig')
    return (ROOT/addon/'Source'/addon/name).read_text(encoding='utf-8-sig')

LIB='Libs/LibMortoizeWhisper-1.0/LibMortoizeWhisper-1.0.lua'
stub=(DEV/'Fixtures/LibStub.lua').read_text(encoding='utf-8-sig')
checks=[]

def check(name,code,lua):
    lua.execute(code)
    checks.append(name)

def vm(order=('ElvUI_GuildDKP','ElvUI_GRM','Mortoizes_RaidCooldowns')):
    v=LuaRuntime(unpack_returned_tuples=True)
    v.execute((DEV/'Fixtures/mock335.lua').read_text(encoding='utf-8'))
    v.execute(stub)
    v.execute(source('ElvUI_GuildDKP','Queries.lua'),'ElvUI_GuildDKP',v.globals().A)
    v.execute(source('ElvUI_GRM','Modules/Requests.lua'))
    v.execute(source('ElvUI_GRM','Modules/SpecModel.lua'))
    v.execute(source('Mortoizes_RaidCooldowns','Invitations.lua'))
    # Keep real invite message/permission entry points; mock only external group effects.
    v.execute('''local M=MortoizesRaidCooldowns
function M:QueuePlayerInvite(name) Invites=(Invites or 0)+1;return true end
function M:InviteSenderAllowed()return true end
''')
    for addon in order:
        v.execute(source(addon,LIB))
        v.execute(source(addon,'WhisperProvider.lua'),addon,v.globals().A)
    # The standalone addon must upgrade libraries from older pinned providers.
    v.execute(source('Mortoizes_WhisperHelper',LIB))
    v.execute('W=LibStub("LibMortoizeWhisper-1.0");W.settings.language="huHU"')
    return v

def run():
    # Real published v0.1.0-RC2 library minor1, not a synthetic stub.
    legacy=(DEV/'Fixtures/libmortoizewhisper_v1.lua').read_text('utf-8-sig')
    for legacy_first,name in [(True,'shared_library_upgrade_preserves_providers_queue_settings_and_frame'),
                              (False,'older_copy_cannot_replace_the_new_language_api')]:
        upgrade=LuaRuntime(unpack_returned_tuples=True)
        upgrade.execute((DEV/'Fixtures/mock335.lua').read_text('utf-8'))
        upgrade.execute(stub)
        current=source('Mortoizes_WhisperHelper',LIB)
        upgrade.execute(legacy if legacy_first else current)
        upgrade.execute('''
Saved=LibStub('LibMortoizeWhisper-1.0');SavedFrame=Saved.frame
SavedQueue=Saved.queue;SavedSettings=Saved.settings;SavedLanguage=Saved.Language
Saved.settings.language='ruRU';Saved.settings.publishInviteWord=true
SavedProvider={id='legacy',apiVersion=1,module='Legacy',
 status=function()return 'ready'end,help=function()return {'retained provider'}end}
assert(Saved:RegisterProvider(SavedProvider))
Saved.queue[1]={target='Requester',text='retained queue'}
''')
        upgrade.execute(current if legacy_first else legacy)
        check(name,'''
local W=LibStub('LibMortoizeWhisper-1.0')
assert(W==Saved and W.frame==SavedFrame and #Frames==1)
assert(W.settings==SavedSettings and W.settings.language=='ruRU' and W.settings.publishInviteWord==true)
assert(W.queue==SavedQueue and #W.queue==1 and W.queue[1].text=='retained queue')
assert(W.providers.legacy==SavedProvider and W:Preview('legacy','frFR')=='retained provider')
assert(W:Language('enGB')=='enUS' and W:Context('Requester','frFR').language=='frFR')
if SavedLanguage then assert(W.Language==SavedLanguage)end
assert(#Sent==0 and Count(Book.linkRequests)==0 and Count(Guild.requestsV2)==0 and not Invites)
''',upgrade)
    v=vm()
    check('all original locale suffixes select help without executing commands',"""
local native=GetLocale;function GetLocale()return 'frFR'end
W.settings.language='auto';assert(W:Language()=='frFR')
W.settings.language='huHU';assert(W:Language()=='huHU')
local provider=W.providers.dkp;local old=provider.help
provider.help=function(ctx)Captured=ctx.language;return {'example'}end
for _,code in ipairs({'enUS','huHU','deDE','frFR','esES','esMX','ruRU','koKR','zhCN','zhTW'})do
 W:BuildHelp('dkp '..code,W:Context('Requester'));assert(Captured==code)
end
W:BuildHelp('dkp enGB',W:Context('Requester'));assert(Captured=='enUS')
assert(Count(Book.linkRequests)==0 and Count(Guild.requestsV2)==0 and not Invites)
provider.help=old;GetLocale=native
""",v)
    v=vm()
    check('one library/frame for all load orders',"""
assert(Count(W.providers)==3 and #Frames==1)
assert(A.whisperProvider and GRM335.WhisperProvider and MortoizesRaidCooldowns.whisperProvider)
""",v)
    for order in itertools.permutations(('ElvUI_GuildDKP','ElvUI_GRM','Mortoizes_RaidCooldowns')):
        o=vm(order)
        check('load order: '+','.join(order),'assert(Count(W.providers)==3 and #Frames==1)',o)
    check('legacy main is non-mutating and produces one clarification',"""
Event('CHAT_MSG_WHISPER','?main Mortoize','Requester');Drain()
assert(Count(Book.linkRequests)==0 and Count(Guild.requestsV2)==0)
assert(#Sent==1 and Sent[1].text:find('?grm main Mortoize',1,true))
assert(Sent[1].text:find('?dkp link Mortoize',1,true))
""",v)
    v=vm()
    check('help then scoped help can navigate immediately',"""
Event('CHAT_MSG_WHISPER','?help','Requester')
Event('CHAT_MSG_WHISPER','?help dkp','Requester');Drain()
assert(#Sent<=4)
for i=2,#Sent do assert(not Sent[i].text:find('?grm',1,true) and not Sent[i].text:find('invite',1,true)) end
assert(Count(Book.linkRequests)==0 and Count(Guild.requestsV2)==0 and not Invites)
""",v)
    v=vm()
    check('old bidder balance reply remains byte-compatible',"""
Event('CHAT_MSG_WHISPER','?dkp','Requester')
assert(#Sent==1 and Sent[1].text=='Main/DKP bank: Mortoize, Nettó: 120, Bruttó: 450')
""",v)
    v=vm()
    check('qualified DKP request only creates a DKP request',"""
Event('CHAT_MSG_WHISPER','?dkp link Mortoize','Requester')
assert(Count(Book.linkRequests)==1 and Count(Guild.requestsV2)==0)
for _,req in pairs(Book.linkRequests)do assert(req.whisperNotify=='Requester') end
""",v)
    check('DKP completion notification waits for actual note acknowledgement',"""
local id=next(Book.linkRequests);DeferNote=true
local r,err=A.ApproveMain(id,'Approved');assert(not r and err=='WAIT_ACK')
assert(#Sent==1)
Advance(9);DeferNote=false
r,err=A.ApproveMain(id,'Approved');assert(r and r.state=='APPROVED',err)
Drain();assert(#Sent==2 and Sent[2].text:find('jóváhagyták',1,true))
A.ApproveMain(id,'Approved');Drain();assert(#Sent==2)
""",v)
    v=vm()
    check('DKP rejection is neutral and singular',"""
Event('CHAT_MSG_WHISPER','?dkp link Mortoize','Requester')
local id=next(Book.linkRequests);A.RejectMain(id,'PRIVATE_REASON');Drain()
assert(#Sent==2 and not Sent[2].text:find('PRIVATE_REASON',1,true))
""",v)
    v=vm()
    check('qualified GRM request only creates a GRM request',"""
Event('CHAT_MSG_WHISPER','?grm main Mortoize','Requester');Drain()
assert(Count(Guild.requestsV2)==1 and Count(Book.linkRequests)==0)
local id=next(Guild.requestsV2)
GRM335.Requests.Reject(id,'PRIVATE_REASON');Drain()
assert(#Sent==2 and not Sent[2].text:find('PRIVATE_REASON',1,true))
""",v)
    v=vm()
    check('profile alias retained and duplicate is not new work',"""
Event('CHAT_MSG_WHISPER','?profile clear','Requester');Drain()
assert(Count(Guild.requestsV2)==1)
Event('CHAT_MSG_WHISPER','?grm profile clear','Requester');Drain()
assert(Count(Guild.requestsV2)==1 and Sent[#Sent].text:find('már rögzítve',1,true))
""",v)
    v=vm()
    check('malformed commands do not become requests',"""
for _,s in ipairs({'?dkp link Mortoize extra','?grm main','?grm x Mortoize','?dkp link ?help'})do
 Event('CHAT_MSG_WHISPER',s,'Requester');Advance(6)
end
assert(Count(Book.linkRequests)==0 and Count(Guild.requestsV2)==0)
""",v)
    v=vm()
    check('public command help never reveals private invite word or submits a request',"""
MortoizesRaidCooldowns.db.raidManagement.invites.password='PRIVATE_WORD'
Event('CHAT_MSG_WHISPER','?help grm','Stranger');Drain()
Event('CHAT_MSG_WHISPER','?help invite','Stranger');Drain()
for _,s in ipairs(Sent)do assert(not s.text:find('PRIVATE_WORD',1,true))end
assert(Count(Guild.requestsV2)==0)
""",v)
    v=vm()
    check('stopped invitation is explained and never replayed',"""
Event('CHAT_MSG_WHISPER','+','Requester');Drain();assert(not Invites and #Sent==1)
MortoizesRaidCooldowns.autoInviteEnabled=true;Advance(20);assert(not Invites)
Event('CHAT_MSG_WHISPER','+','Requester');assert(Invites==1)
Event('CHAT_MSG_WHISPER','+ please','Requester');assert(Invites==1)
""",v)
    v=vm()
    check('reserved invite words cannot be activated or dispatched',"""
local M=MortoizesRaidCooldowns
for _,word in ipairs({'?help','?help dkp','?MAIN Mortoize','?dkp link Mortoize'})do
 M.db.raidManagement.invites.password=word;assert(not M:SetAutoInvite(true))
 M.autoInviteEnabled=true;M:HandleInviteChat('WHISPER',word,'Requester')
end
assert(not Invites)
""",v)
    v=vm()
    check('help does not create/migrate management saved tables',"""
MortoizesRaidCooldowns.db.raidManagement=nil
local before=Count(Book);W:Preview('invite');W:Preview('dkp')
assert(MortoizesRaidCooldowns.db.raidManagement==nil and Count(Book)==before)
assert(#Sent==0 and Count(Guild.requestsV2)==0)
""",v)
    v=vm()
    check('privacy-sensitive queued help is invalidated on configuration change',"""
local M=MortoizesRaidCooldowns;M.autoInviteEnabled=true
M.db.raidManagement.invites.password='PRIVATE_WORD';W.settings.publishInviteWord=true;W.nextSend=Now+2
Event('CHAT_MSG_WHISPER','?help invite','Requester')
W.settings.publishInviteWord=false;Drain()
for _,s in ipairs(Sent)do assert(not s.text:find('PRIVATE_WORD',1,true))end
""",v)
    v=vm()
    check('help and action permissions are reevaluated',"""
CanWrite=false;GRMCan=false
Event('CHAT_MSG_WHISPER','?grm main Mortoize','Requester');Drain()
Event('CHAT_MSG_WHISPER','?dkp link Mortoize','Requester');Drain()
assert(Count(Book.linkRequests)==0 and Count(Guild.requestsV2)==0)
""",v)
    v=vm()
    check('transport channels, self and bot echoes do not execute commands',"""
assert(not W:Handle('CHAT_MSG_ADDON','?dkp link Mortoize','Requester'))
assert(not W:Handle('CHAT_MSG_WHISPER_INFORM','?dkp link Mortoize','Requester'))
assert(not W:Handle('CHAT_MSG_WHISPER','?help','Officer'))
assert(not W:Handle('CHAT_MSG_WHISPER','[Mortoize] ?help','Requester'))
assert(Count(Book.linkRequests)==0 and #Sent==0)
""",v)
    check('bounded sender state, output queue and idle OnUpdate',"""
for i=1,1000 do Event('CHAT_MSG_WHISPER','?help','Peer'..i)end
assert(Count(W.buckets)<=128 and #W.queue<=32)
Drain();assert(#W.queue==0 and not W.frame:GetScript('OnUpdate'))
""",v)
    v=vm()
    check('UTF-8 byte splitting preserves valid character boundaries',"""
local s=string.rep('árvíztűrő ',100)
local parts=W:Split(s,240);assert(#parts>1)
for _,p in ipairs(parts)do local b=p:byte(1);assert(#p<=240 and (b<128 or b>191))end
W:Reply('Requester',s);Drain()
for _,row in ipairs(Sent)do assert(#row.text<=255)end
""",v)
    count=int(v.eval('#Frames'))
    v.execute(source('Mortoizes_WhisperHelper',LIB).replace('NewLibrary("LibMortoizeWhisper-1.0", 1)','NewLibrary("LibMortoizeWhisper-1.0", 2)'))
    check('library upgrade preserves providers and one frame',f'assert(#Frames=={count} and Count(W.providers)==3 and LibStub("LibMortoizeWhisper-1.0")==W)',v)
    check('duplicate provider is diagnosed without replacement',"""
local old=W.providers.dkp
assert(not W:RegisterProvider({apiVersion=1,id='dkp',status=function()end,help=function()end}))
assert(W.providers.dkp==old and W.errors.dkp=='DUPLICATE_PROVIDER')
""",v)
    v=vm()
    check('future provider roots are registered, and conflicting roots fail closed',"""
local calls=0
assert(W:RegisterProvider({apiVersion=1,id='future',roots={'?future'},status=function()return 'ready'end,help=function()return {'?future'}end,execute=function()calls=calls+1 end}))
Event('CHAT_MSG_WHISPER','?future','Requester');assert(calls==1)
assert(W:RegisterProvider({apiVersion=1,id='other',roots={'?future'},status=function()return 'ready'end,help=function()return {'?future'}end,execute=function()calls=calls+100 end}))
Event('CHAT_MSG_WHISPER','?future','Requester');assert(calls==1)
assert(not W:RegisterProvider({apiVersion=1,id='bad',roots={'?help'},status=function()end,help=function()end}))
""",v)
    v=vm()
    check('pagination keeps every help line and UTF-8 output within its byte limit',"""
W:RegisterProvider({apiVersion=1,id='long',status=function()return 'ready'end,help=function()return {string.rep('árvíztűrő ',40),'two','three','four'}end})
Event('CHAT_MSG_WHISPER','?help long','Requester');Drain();assert(#Sent==3)
local nextPage=false
for _,row in ipairs(Sent)do assert(#row.text<=255);if row.text:find('?help long 2',1,true)then nextPage=true end end
assert(nextPage)
""",v)
    v=vm()
    check('known DBM status cannot become an AutoInvite password',"""
Metadata['DBM-Core']='independent-build';DBM={CHAT_MSG_WHISPER=function()end};function IsAddOnLoaded(a)return a=='DBM-Core'end
assert(W:TokenConflict('status'))
""",v)
    v=vm()
    check('active invite reaches the original authorization wait path even before help visibility is known',"""
GuildNames={};local M=MortoizesRaidCooldowns;M.autoInviteEnabled=true
local reached=0
function M:InviteSenderAllowed() reached=reached+1;return false,'guild_unknown'end
function M:WaitInviteAuthorization() AuthWait=true;return true end
Event('CHAT_MSG_WHISPER','+','Requester');assert(reached==1 and AuthWait and not Invites)
""",v)
    v=vm()
    check('DKP duplicate remains one pending request and has an explicit reply',"""
Event('CHAT_MSG_WHISPER','?dkp link Mortoize','Requester');Advance(6)
Event('CHAT_MSG_WHISPER','?dkp link Mortoize','Requester')
assert(Count(Book.linkRequests)==1 and Sent[#Sent].text:find('már',1,true))
""",v)
    v=vm()
    check('completion is not lost behind fast pending and duplicate notifications',"""
Event('CHAT_MSG_WHISPER','?profile clear','Requester')
W:Notice('Requester','Duplicate')
GRM335.WhisperReply('Requester','Your profile request was approved.');Drain()
local approved=false;for _,row in ipairs(Sent)do if row.text:find('jóváhagyták',1,true)then approved=true end end;assert(approved)
""",v)
    v=vm()
    check('sender rotation and critical output survive a saturated help queue',"""
W.nextSend=Now+1
W:Reply('Requester',{'a','b','c'},'help');W:Reply('Second',{'d','e'},'help')
Advance(1);Advance(1);assert(Sent[1].target~=Sent[2].target)
for i=1,20 do W:Reply('Peer'..i,{'a','b','c'},'help')end
assert(W:Outcome('Requester','CONFIRMED'));Drain()
local found=false;for _,s in ipairs(Sent)do if s.text:find('CONFIRMED',1,true)then found=true end end;assert(found)
""",v)
    v=vm()
    check('a corrected command cancels stale unsent help',"""
Event('CHAT_MSG_WHISPER','?help grm','Requester')
assert(#W.queue>0)
Event('CHAT_MSG_WHISPER','?grm main Mortoize','Requester')
for _,row in ipairs(W.queue)do assert(row.kind~='help')end
Drain();assert(Count(Guild.requestsV2)==1)
""",v)
    v=vm()
    v.execute('Metadata={["DBM-Core"]="10.1.13_alpha",Cell="r279-beta"};DBM={Options={AutoRespond=true},CHAT_MSG_WHISPER=function()end};CellDB={spellRequest={enabled=true,responseType="whisper",spells={{spellId=10060,keywords="Power Infusion"}}}};function IsAddOnLoaded()return true end;function UnitInRaid()return true end;MortoizesWhisperHelper={W=W}')
    v.execute(source('Mortoizes_WhisperHelper','External.lua'))
    check('known DBM and Cell are read-only help adapters',"""
Event('CHAT_MSG_WHISPER','?help dbm','Requester');Drain()
Event('CHAT_MSG_WHISPER','?help cell','Requester');Drain()
assert(Count(W.providers)==5 and not Invites and Count(Book.linkRequests)==0)
local found=false;for _,r in ipairs(Sent)do if r.text:find('Power Infusion',1,true)then found=true end end;assert(found)
Metadata.Cell='future';local before=#Sent
Event('CHAT_MSG_WHISPER','?help cell','Requester');Drain()
assert(#Sent>before and Sent[#Sent].text:find('Power Infusion',1,true))
CellDB.spellRequest=nil;before=#Sent
Event('CHAT_MSG_WHISPER','?help cell','Requester');Drain()
assert(#Sent>before and #Sent<=before+3)
for i=before+1,#Sent do assert(not Sent[i].text:find('Power Infusion',1,true))end
""",v)
    # Reading every actual sent Lua string as UTF-8 would throw on a broken split.
    for _,row in v.globals().Sent.items():assert len(row['text'].encode('utf-8'))<=255
    if args.native:native()
    report={'checks':len(checks),'passed':checks,'lua':'5.1','archive':str(args.bundle) if args.bundle else None,
            'live_client_tested':False,'wow_launched':False}
    out=DEV/'Release_20261204'/('ZIP_TEST_RESULTS.json' if args.bundle else 'TEST_RESULTS.json')
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='passed'},ensure_ascii=False))

def native():
    helper=ROOT/'Mortoizes_Auctions/Development/test_input_focus.py'
    sys.path.insert(0,str(helper.parent))
    spec=importlib.util.spec_from_file_location('mwh_native',helper);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    v=m.client()
    v.execute("function MOCK_FRAME:GetTexture()return self.texture end;GameFontHighlightSmall=CreateFrame('FontString',nil,UIParent)")
    label=Path('E:/world of warcraft 3.3.5a hd/Interface/AddOns/ElvUI_OptionsUI/Libraries/Ace3/AceGUI-3.0/widgets/AceGUIWidget-Label.lua')
    v.execute(label.read_text(encoding='utf-8-sig'))
    v.execute('function IsLoggedIn()return true end')
    for name in [LIB,'Core.lua','Options.lua','External.lua']:
        v.execute(source('Mortoizes_WhisperHelper',name),'Mortoizes_WhisperHelper',v.table())
    check('native AceGUI own input focus, pool and RGBA restore',"""
local H=MortoizesWhisperHelper
H:Initialize();assert(H:Widgets())
local gui=LibStub('AceGUI-3.0')
local host=CreateFrame('Frame',nil,UIParent);host:SetSize(700,800);host:Show()
local w=gui:Create('MWHInput');w:SetParent({content=host});w:SetWidth(280);w.frame:Show()
local e,b=w.editbox,w.editbox.backdrop
b:SetBackdropBorderColor(.1,.2,.3,.4);e:SetFocus();H:Focus(e)
local r,g,bb,a=b:GetBackdropBorderColor();assert(math.abs(r-118/255)<.00001 and e.blinkSpeed==.5)
b:SetBackdropBorderColor(.2,.3,.4,.5);w:SetDisabled(true)
r,g,bb,a=b:GetBackdropBorderColor();assert(not e:HasFocus() and r==.2 and a==.5)
w:SetDisabled(false);e:SetFocus();gui:Release(w)
r,g,bb,a=b:GetBackdropBorderColor();assert(not e:HasFocus() and r==.2 and a==.5)
local reused=gui:Create('MWHInput');assert(reused==w and not e:HasFocus());gui:Release(reused)
assert(ElvUI[1].Options.args.mortoizesWhisperHelper.args.help.args.reader)
local surface=CreateFrame('Frame',nil,host);surface:SetTemplate();surface:SetBackdropBorderColor(.1,.2,.3,.4)
local content=CreateFrame('Frame',nil,surface)
local section=gui:Create('MWHSection');section:SetParent({content=content});section.frame:Hide();section.frame:Show()
surface:SetBackdropBorderColor(.2,.3,.4,.5)
local x=surface:GetBackdropBorderColor();assert(math.abs(x-215/255)<.00001)
gui:Release(section);local a,b,c,d=surface:GetBackdropBorderColor();assert(a==.2 and d==.5)
""",v)
    # Reuse the native-reader C-widget fixture, then execute the real fork libraries.
    import ast
    fixture=ast.parse((ROOT/'Mortoizes_AutoFlood/Development/test_config.py').read_text(encoding='utf-8'))
    main=next(n for n in fixture.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    setup=next(n for n in main.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and getattr(n.value.func,'attr','')=='execute')
    v.execute(ast.literal_eval(setup.value.args[0]))
    client=Path('E:/world of warcraft 3.3.5a hd/Interface/AddOns')
    for name in ['AceConfigRegistry','AceConfigDialog']:
        p=client/f'ElvUI_OptionsUI/Libraries/Ace3/AceConfig-3.0/{name}-3.0/{name}-3.0.lua'
        v.execute(p.read_text(encoding='utf-8-sig'))
    check('actual fork Registry and FeedGroup render parent, chapters, catalogue and both languages',"""
local H=MortoizesWhisperHelper;local E=ElvUI[1]
E.Libs.AceConfigRegistry=HELP_REGISTRY;E.Libs.AceConfigDialog=HELP_DIALOG
E.Options.type='group';E.Options.name='ElvUI'
HELP_REGISTRY:RegisterOptionsTable('ElvUI',E.Options)
local f=HELP_GUI:Create('Frame');HELP_DIALOG.OpenFrames.ElvUI=f
local paths={{'help'},{'help','start'},{'help','requests'},{'help','invite'},{'help','compatibility'},{'catalogue'},{'general'}}
for _,lang in ipairs({'huHU','enUS'})do
 H.db.language=lang;H.W.settings.language=lang
 for _,path in ipairs(paths)do
  local route={'mortoizesWhisperHelper'};for _,x in ipairs(path)do route[#route+1]=x end
  HELP_LABELS={};HELP_DIALOG:FeedGroup('ElvUI',E.Options,HELP_GUI:Create('SimpleGroup'),f,route)
  local size=0;for _,label in ipairs(HELP_LABELS)do if type(label.text)=='string'then size=size+#label.text end end
  assert(size>(path[1]=='help' and 100 or 30),lang..':'..table.concat(route,'/')..':'..size)
 end
end
local before=H.W.stats.sent;local root=E.Options.args.mortoizesWhisperHelper
root.args.catalogue.args.preview.args.query.set(nil,'?help dkp')
assert(H.previewQuery=='dkp' and H.W.stats.sent==before)
root.args.help.args.reading.args.search.set(nil,'no-such-guide')
assert(H:Guide():find('No matches',1,true))
local original=MortoizesWhisperHelperDB
original.schema=99;H.initialized=false;H:Initialize()
assert(H.readOnly and MortoizesWhisperHelperDB==original and original.schema==99)
""",v)

if __name__=='__main__':run()
