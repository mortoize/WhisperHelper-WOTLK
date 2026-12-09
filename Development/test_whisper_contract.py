"""Shared ABI1 motor and external help regressions; real Lua 5.1, no network."""
import os
from pathlib import Path
import unittest
import zipfile
from lupa.lua51 import LuaRuntime
ROOT=Path(__file__).resolve().parents[1]
ADDON='Mortoizes_WhisperHelper'
LIB='Libs/LibMortoizeWhisper-1.0/LibMortoizeWhisper-1.0.lua'
def source(name):
    archive=os.environ.get('WHISPER_TEST_ARCHIVE')
    if archive:
        with zipfile.ZipFile(archive) as z:return z.read(ADDON+'/'+name).decode('utf-8-sig')
    return (ROOT/'Source'/ADDON/name).read_text('utf-8-sig')
def runtime():
    v=LuaRuntime(unpack_returned_tuples=True)
    v.execute((ROOT/'Development/Fixtures/mock335.lua').read_text('utf-8-sig'))
    v.execute((ROOT/'Development/Fixtures/LibStub.lua').read_text('utf-8-sig'))
    v.execute(source(LIB));v.execute("W=LibStub('LibMortoizeWhisper-1.0');W.settings.language='huHU';W.ready=true")
    return v
class WhisperContractTests(unittest.TestCase):
    def test_outcome_burst_completes_only_after_successful_send(self):
        v=runtime();v.execute("done=0;W.nextSend=Now+1;for i=1,20 do assert(W:Outcome('User'..string.char(64+i),'CONFIRMED',function(ok)assert(ok);done=done+1 end))end;assert(done==0);Drain()")
        self.assertEqual(20,v.eval('done'));self.assertEqual(20,len(v.globals().Sent));self.assertEqual(0,v.eval('#W.queue'))
    def test_failed_send_never_reports_notification_success(self):
        v=runtime();v.execute("calls=0;function SendChatMessage()calls=calls+1;error('offline')end;completed=nil;assert(W:Outcome('Hunter','CONFIRMED',function(ok)completed=ok end));Drain()")
        self.assertFalse(v.eval('completed'));self.assertEqual(3,v.eval('calls'));self.assertEqual(1,v.eval('W.stats.failed'));self.assertEqual(0,v.eval('#W.queue'))
    def test_outcomes_displace_help_but_capacity_stays_bounded(self):
        v=runtime();v.execute("W.nextSend=Now+1;for i=1,32 do W:Reply('Help'..i,{'help'},'help')end;assert(W:Outcome('Hunter','CONFIRMED'));assert(#W.queue==32);Drain()")
        self.assertTrue(any('CONFIRMED' in row.text for row in v.globals().Sent.values()))
        v=runtime();v.execute("W.nextSend=Now+1;for i=1,32 do assert(W:Outcome('User'..string.char(64+i),'CONFIRMED'))end")
        self.assertFalse(v.eval("W:Outcome('Another','CONFIRMED')"));self.assertEqual(32,v.eval('#W.queue'))
    def test_expired_and_invalidated_output_are_counted(self):
        v=runtime();v.execute("W.nextSend=Now+1;W:Reply('Hunter',{'expired'},'help');W.queue[1].expires=Now;W:Pump();W:Reply('Other',{'stale'},'help',function()return false end);Drain()")
        self.assertEqual(1,v.eval('W.stats.expired'));self.assertEqual(1,v.eval('W.stats.invalidated'));self.assertEqual(2,v.eval('W.stats.dropped'));self.assertEqual(0,len(v.globals().Sent))
    def test_catalogue_keeps_visible_blocked_providers(self):
        v=runtime();v.execute("p={id='grm',apiVersion=1,module='GRM',status=function()return 'pending','ROSTER_PENDING'end,help=function()return {'syntax'}end};assert(W:RegisterProvider(p))")
        self.assertIn('GRM',v.eval("W:Preview('','huHU')"));self.assertIn('névsor',v.eval("W:Preview('','huHU')"))
        v.execute("p.status=function()return 'restricted','NATIVE_RIGHTS'end")
        self.assertIn('GRM',v.eval("W:Preview('','huHU')"));v.execute('p.visible=function()return false end')
        self.assertNotIn('GRM',v.eval("table.concat(W:BuildHelp('',W:Context('Hunter','huHU')),' ')"))
    def test_provider_errors_recover_without_stale_diagnostics(self):
        for phase in ('help','stamp','execute'):
            with self.subTest(phase=phase):
                v=runtime();v.execute("p={id='grm',apiVersion=1,module='GRM',roots={'?grm'},status=function()return 'ready'end,help=function()return {'syntax'}end,execute=function()end,stamp=function()return 'stable'end};assert(W:RegisterProvider(p))")
                v.globals().phase=phase;v.execute("saved=p[phase];p[phase]=function()error('broken')end")
                if phase=='execute':v.execute("Event('CHAT_MSG_WHISPER','?grm main Main','Hunter');Drain()")
                else:v.execute("W:Preview('grm','huHU')")
                self.assertEqual('PROVIDER_'+phase.upper(),v.eval('W.errors.grm'))
                if phase!='execute':self.assertIn('provider',v.eval("W:Preview('grm','huHU')"))
                v.execute('p[phase]=saved;Advance(6)')
                if phase=='execute':v.execute("Event('CHAT_MSG_WHISPER','?grm main Main','Hunter');Drain()")
                else:v.execute("W:Preview('grm','huHU')")
                self.assertIsNone(v.eval('W.errors.grm'))
    def test_help_class_arguments_pages_and_language_are_read_only(self):
        v=runtime();v.execute("executed=0;p={id='grm',apiVersion=1,module='GRM',helpArguments=true,status=function()return 'ready'end,help=function(ctx,topic,arg)captured={ctx.language,topic,arg};return {'első','második','harmadik','negyedik','ötödik'}end,execute=function()executed=executed+1 end};assert(W:RegisterProvider(p))")
        first=v.eval("W:Preview('grm spec druid 1 enUS','huHU')");second=v.eval("W:Preview('grm spec druid 2 enUS','huHU')")
        self.assertIn('első',first);self.assertIn('harmadik',second);self.assertEqual(['enUS','spec','druid'],list(v.globals().captured.values()))
        self.assertEqual(0,v.eval('executed'));self.assertEqual(0,len(v.globals().Sent))
    def test_full_local_catalogue_includes_every_topic_and_page(self):
        v=runtime();v.execute("p={id='grm',apiVersion=1,module='GRM',topics={'spec','prof'},status=function()return 'ready'end,help=function(ctx,topic)return topic=='spec'and {'spec-one','spec-two','spec-three','spec-four','spec-five'}or topic=='prof'and {'prof-tail'}or {'overview'}end};assert(W:RegisterProvider(p))")
        text=v.eval("W:Catalogue('grm','huHU')")
        for expected in ('overview','spec-one','spec-five','prof-tail'):self.assertIn(expected,text)
        self.assertEqual(0,len(v.globals().Sent))
    def test_cell_keyword_change_invalidates_queued_help(self):
        v=runtime();v.execute("MortoizesWhisperHelper={W=W};Metadata={Cell='independent'};function IsAddOnLoaded()return true end;function UnitInRaid()return true end;CellDB={spellRequest={enabled=true,responseType='whisper',spells={{spellId=10060,keywords='old-word'}}}}")
        v.execute(source('External.lua'));v.execute("W.nextSend=Now+1;Event('CHAT_MSG_WHISPER','?help cell','Hunter');CellDB.spellRequest.spells[1].keywords='new-word';Drain()")
        self.assertFalse(any('old-word' in row.text for row in v.globals().Sent.values()))
        v.execute("Event('CHAT_MSG_WHISPER','?help cell','Hunter');Drain()")
        self.assertTrue(any('new-word' in row.text for row in v.globals().Sent.values()))
    def test_multichunk_completion_waits_for_last_chunk_and_reports_failure(self):
        v=runtime();v.execute("complete=nil;W.nextSend=Now+1;assert(W:Outcome('Hunter',string.rep('x',500),function(ok)complete=ok end));Advance(1);assert(complete==nil);Advance(1);assert(complete==nil);Advance(1)")
        self.assertTrue(v.eval('complete'));self.assertEqual(3,len(v.globals().Sent))
        v=runtime();v.execute("complete=nil;calls=0;function SendChatMessage()calls=calls+1;if calls>1 then return false end end;W:Outcome('Hunter',string.rep('x',300),function(ok)complete=ok end);Drain()")
        self.assertFalse(v.eval('complete'));self.assertEqual(4,v.eval('calls'))
    def test_logout_cancels_pending_completion_without_false_success(self):
        v=runtime();v.execute("complete=nil;W.nextSend=Now+1;W:Outcome('Hunter','done',function(ok)complete=ok end);Event('PLAYER_LOGOUT');Drain()")
        self.assertFalse(v.eval('complete'));self.assertEqual(0,len(v.globals().Sent));self.assertEqual(0,v.eval('#W.queue'))
    def test_late_stamp_failure_is_diagnosed_and_recovers(self):
        v=runtime();v.execute("p={id='grm',apiVersion=1,status=function()return 'ready'end,help=function()return {'help'}end,stamp=function()return 'ok'end};assert(W:RegisterProvider(p));W.nextSend=Now+1;Event('CHAT_MSG_WHISPER','?help grm','Hunter');p.stamp=function()error('late')end;Drain()")
        self.assertEqual('PROVIDER_STAMP',v.eval('W.errors.grm'));self.assertEqual(0,len(v.globals().Sent))
        v.execute("p.stamp=function()return 'ok'end;Event('CHAT_MSG_WHISPER','?help grm','Hunter');Drain()")
        self.assertIsNone(v.eval('W.errors.grm'));self.assertEqual(1,len(v.globals().Sent))
    def test_legacy_guide_fallback_uses_capabilities_without_joint_update_requirement(self):
        v=runtime();v.execute('SlashCmdList={}');v.execute(source('Core.lua'),'Mortoizes_WhisperHelper')
        text=v.eval('MortoizesWhisperHelper:Guide(4)')
        self.assertIn('ABI1',text);self.assertNotIn('együtt frissítendő',text);self.assertNotIn('update together',text.lower())
    def test_external_help_explains_native_conditions_and_unknown_topics(self):
        v=runtime();v.execute("MortoizesWhisperHelper={W=W};Metadata={Cell='independent',['DBM-Core']='independent'};function IsAddOnLoaded()return true end;DBM={Options={AutoRespond=true},CHAT_MSG_WHISPER=function()end};CellDB={spellRequest={enabled=true,responseType='whisper',spells={}}}")
        v.execute(source('External.lua'))
        self.assertIn('Cooldown',v.eval("W:Catalogue('cell','huHU')"));self.assertIn('AutoRespond',v.eval("W:Catalogue('dbm','huHU')"))
        self.assertIn('téma',v.eval("W:Preview('cell nonsense','huHU')"));self.assertEqual(0,len(v.globals().Sent))
if __name__=='__main__':unittest.main(verbosity=2)
