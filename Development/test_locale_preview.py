"""The real local preview must use the selected UI locale and stay read-only."""
import unittest
from test_localization import runtime,SOURCE

class WhisperLocalePreviewTests(unittest.TestCase):
 def test_catalogue_and_preview_follow_manual_locale_without_sending(self):
  v=runtime();v.execute((SOURCE/'Core.lua').read_text('utf-8'), 'Mortoizes_WhisperHelper')
  v.execute('''
  H=MortoizesWhisperHelper;H.DocumentationLocale=L;H.initialized=true
  H.db={language='huHU'};H.search='';captured={};sent=0
  H.W={providers={dkp={module='GuildDKP'}},settings={},IDs=function()return{'dkp'}end,
   Preview=function(_,query,language)captured[#captured+1]={query,language};return 'read-only preview'end,
   Trim=function(_,s)return s end,Send=function()sent=sent+1 end}
  ''')
  v.execute((SOURCE/'Options.lua').read_text('utf-8'))
  v.execute('H:InstallOptions()')
  for code in ['enUS','huHU','deDE','frFR','esES','esMX','ruRU','koKR','zhCN','zhTW']:
   with self.subTest(locale=code):
    v.globals().code=code
    v.execute('''
    assert(L:SetSelection(code));H:Catalogue()
    ElvUI[1].Options.args.mortoizesWhisperHelper.args.catalogue.args.preview.args.output.name()
    ''')
    self.assertEqual(v.eval('captured[#captured][2]'),code)
    self.assertEqual(v.eval('captured[#captured-1][2]'),code)
    self.assertEqual(v.eval('sent'),0)
    self.assertEqual(v.eval('H.db.language'),'huHU')

if __name__=='__main__':unittest.main()
