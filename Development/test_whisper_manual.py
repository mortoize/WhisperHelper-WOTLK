"""Public command documentation remains usable without an execution provider."""
import unittest
from test_whisper_contract import runtime, source

def manual():
    v=runtime()
    v.execute(source('WhisperHelp.lua'))
    return v

class WhisperManualTests(unittest.TestCase):
    def test_exact_reported_help_transcript_without_grm_provider(self):
        v=manual()
        for query,expected in [('grm prof','Engineering'),('grm','?help grm prof'),('grm?','?help grm')]:
            with self.subTest(query=query):
                # All pages prove content; first-page recovery must never loop.
                text=v.eval("table.concat(W:BuildHelp(...,W:Context('Outsider','huHU'),true),'\\n')",query)
                self.assertIn(expected,text)
                self.assertNotIn('Talán ?help grm?',text)
        self.assertIsNone(v.eval('W.providers.grm'))
        self.assertFalse(v.eval("W:Owns('grm')"))

    def test_documentation_never_owns_or_executes_business_commands(self):
        v=manual()
        v.execute("Event('CHAT_MSG_WHISPER','?grm main Main','Requester');Drain()")
        self.assertIsNone(v.eval("W:Owner('?grm')"))
        self.assertEqual(0,v.eval('W.stats.commands'))
        self.assertTrue(any('nem elérhető' in r.text for r in v.globals().Sent.values()))
        self.assertFalse(v.eval("W:RegisterHelp({id='bad',help=function()return {}end,execute=function()end})" )[0])

    def test_all_documented_modules_are_distinguished_from_live_services(self):
        v=manual()
        text=v.eval("W:Preview('','huHU')")
        for module in ('grm','dkp','invite','dbm','cell'):
            self.assertIn('?help '+module,text)
            self.assertFalse(v.eval('W:Owns(...)',module))
        self.assertIn('csak súgó',text)
        self.assertIn('GRM',v.eval('W:Diagnostics()'))
        self.assertIn('bridge',v.eval('W:Diagnostics()'))

    def test_all_classes_professions_and_pages_are_available_offline(self):
        v=manual()
        text=v.eval("W:Catalogue('grm','huHU')")
        for expected in ('Death Knight','Druid','Hunter','Mage','Paladin','Priest','Rogue','Shaman','Warlock','Warrior','Alchemy','Blacksmithing','Enchanting','Engineering','Herbalism','Inscription','Jewelcrafting','Leatherworking','Mining','Skinning','Tailoring'):
            self.assertIn(expected,text)
        for query,expected in [('grm spec druid','Feral Bear'),('grm spec dk','Unholy'),('profile','?grm profile'),('guildrostermanager prof','Engineering')]:
            self.assertIn(expected,v.eval("table.concat(W:BuildHelp(...,W:Context('Outsider','enUS'),true),'\\n')",query))
        first=v.eval("W:Preview('grm prof huHU','enUS')")
        self.assertIn('Engineering',first)
        self.assertIn('Tailoring',first)
        self.assertIn('?grm prof Eng JC',first)
        self.assertNotIn('Tovább:',first)
        self.assertEqual(0,len(v.globals().Sent))

    def test_native_help_takes_over_and_invalidates_queued_manual(self):
        v=manual()
        v.execute("W.nextSend=Now+1;Event('CHAT_MSG_WHISPER','?help grm','Requester');p={id='grm',apiVersion=1,module='GRM',roots={'?grm'},status=function()return 'ready'end,help=function()return {'NATIVE HELP'}end,execute=function()executed=(executed or 0)+1 end};assert(W:RegisterProvider(p));Drain()")
        self.assertEqual(0,len(v.globals().Sent))
        self.assertGreater(v.eval('W.stats.invalidated'),0)
        self.assertEqual('NATIVE HELP',v.eval("W:Preview('grm','huHU')"))
        v.execute("Event('CHAT_MSG_WHISPER','?grm main Main','Requester')")
        self.assertEqual(1,v.eval('executed'))
        v.execute("W.providers.grm=nil")
        self.assertIn('?help grm prof',v.eval("W:Catalogue('grm','huHU')"))

    def test_hidden_native_provider_uses_public_manual_without_private_keywords(self):
        v=manual()
        v.execute("assert(W:RegisterProvider({id='invite',apiVersion=1,status=function()return 'ready'end,visible=function()return false end,token=function()return 'SECRET WORD'end,help=function()return {'SECRET WORD'}end}))")
        text=v.eval("table.concat(W:BuildHelp('invite',W:Context('Outsider','huHU'),true),'\\n')")
        self.assertNotIn('SECRET WORD',text)
        self.assertIn('szervező',text)
        self.assertIsNone(v.eval("W:Owner('+')"))

    def test_unknown_module_never_suggests_itself_with_a_question_mark(self):
        v=runtime()
        self.assertNotIn('Talán',v.eval("W:Preview('grm','huHU')"))
        self.assertIn('?help grm',v.eval("W:Preview('grm?','huHU')"))
        self.assertNotIn('?help grm?',v.eval("W:Preview('grm?','huHU')"))

    def test_local_catalogue_includes_manuals_without_sending_or_writing(self):
        v=manual();v.execute('SlashCmdList={}')
        v.execute(source('Core.lua'),'Mortoizes_WhisperHelper')
        v.execute("MortoizesWhisperHelper.db={language='huHU'}")
        text=v.eval('MortoizesWhisperHelper:Catalogue()')
        for expected in ('Engineering','?dkp link','status','Spell Request'):
            self.assertIn(expected,text)
        self.assertEqual(0,len(v.globals().Sent))
        self.assertEqual(0,v.eval('W.stats.commands'))

if __name__=='__main__':unittest.main(verbosity=2)
