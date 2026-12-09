"""Readable chat structure and read-only command help dispatch."""
import unittest
from test_whisper_contract import runtime

class WhisperClarityTests(unittest.TestCase):
    def test_root_help_sends_one_described_module_per_line(self):
        v=runtime();v.execute("for _,id in ipairs({'dkp','grm','invite','dbm','cell'})do assert(W:RegisterProvider({id=id,apiVersion=1,module=id:upper(),title={enUS='Description',huHU='Rövid leírás'},status=function()return 'ready'end,help=function()return {'help'}end}))end;Event('CHAT_MSG_WHISPER','?help','Hunter');Drain()")
        self.assertEqual(5,len(v.globals().Sent))
        for row in v.globals().Sent.values():
            self.assertEqual(1,row.text.count('?help '))
            self.assertIn('Rövid leírás',row.text)
            self.assertLessEqual(len(row.text.encode('utf-8')),255)

    def test_chat_sanitizing_preserves_visible_command_separators(self):
        v=runtime()
        result=v.eval("table.concat(W:Split('Spec: ?help grm spec | szakmák: ?help grm prof'),'')")
        self.assertEqual('Spec: ?help grm spec ; szakmák: ?help grm prof',result)
        self.assertEqual('safe',v.eval("table.concat(W:Split('|cffffffffsafe|r'),'')"))

    def test_readonly_command_help_precedes_restricted_execution(self):
        v=runtime();v.execute("executed=0;assert(W:RegisterProvider({id='grm',apiVersion=1,roots={'?grm'},helpWhenUnavailable=true,helpStatusAtEnd=true,status=function()return 'restricted','NATIVE_RIGHTS'end,help=function()return {'USAGE EXAMPLE'}end,helpQuery=function(ctx,root,arg)if arg==''then return 'grm'end end,execute=function()executed=executed+1 end}));Event('CHAT_MSG_WHISPER','?grm','Hunter');Drain()")
        self.assertIn('USAGE EXAMPLE',v.globals().Sent[1].text)
        self.assertNotIn('EXAMPLEGRM',v.globals().Sent[1].text)
        self.assertEqual(0,v.eval('executed'))
        self.assertEqual(0,v.eval('W.stats.commands'))

    def test_legacy_provider_without_command_help_keeps_native_action(self):
        v=runtime();v.execute("executed=0;assert(W:RegisterProvider({id='grm',apiVersion=1,roots={'?grm'},status=function()return 'ready'end,help=function()return {'help'}end,execute=function()executed=executed+1 end}));Event('CHAT_MSG_WHISPER','?grm main Main','Hunter')")
        self.assertEqual(1,v.eval('executed'))

    def test_provider_diagnostics_are_local_only_and_cannot_leak_into_help(self):
        v=runtime();v.execute("diagnosticCalls=0;assert(W:RegisterProvider({id='grm',apiVersion=1,status=function()return 'ready'end,help=function()return {'PUBLIC HELP'}end,diagnostics=function()diagnosticCalls=diagnosticCalls+1;return {'LOCAL DETAILS'}end}));Event('CHAT_MSG_WHISPER','?help grm','Hunter');Drain()")
        self.assertEqual(0,v.eval('diagnosticCalls'))
        self.assertNotIn('LOCAL DETAILS','\n'.join(r.text for r in v.globals().Sent.values()))
        self.assertIn('LOCAL DETAILS',v.eval('W:Diagnostics()'))
        self.assertEqual(1,v.eval('diagnosticCalls'))

    def test_command_help_callback_error_is_bounded_and_recovers(self):
        v=runtime();v.execute("executed=0;p={id='grm',apiVersion=1,roots={'?grm'},status=function()return 'ready'end,help=function()return {'PUBLIC HELP'}end,helpQuery=function()error('broken')end,execute=function()executed=executed+1 end};assert(W:RegisterProvider(p));Event('CHAT_MSG_WHISPER','?grm','Hunter');Drain()")
        self.assertEqual('PROVIDER_HELP_QUERY',v.eval('W.errors.grm'))
        self.assertEqual(0,v.eval('executed'))
        v.execute("p.helpQuery=function()return 'grm'end;Event('CHAT_MSG_WHISPER','?grm','Hunter');Drain()")
        self.assertIsNone(v.eval('W.errors.grm'))
        self.assertIn('PUBLIC HELP',v.globals().Sent[len(v.globals().Sent)].text)
        self.assertEqual(0,v.eval('executed'))

if __name__=='__main__':unittest.main(verbosity=2)
