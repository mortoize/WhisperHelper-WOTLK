"""Bounded structured help, explicit page compatibility and queue priorities."""
import unittest
from test_whisper_contract import runtime

def stream():
    v=runtime();v.execute("p={id='grm',apiVersion=1,roots={'?grm'},helpMode='stream',status=function()return 'ready'end,help=function()local lines={'GRM - Spec-lista'};for i=1,12 do lines[#lines+1]='Class '..i end;return lines end};assert(W:RegisterProvider(p))")
    return v

class StructuredHelpTests(unittest.TestCase):
    def test_requested_topic_sends_all_sections_in_order_without_silent_truncation(self):
        v=stream();v.execute("Event('CHAT_MSG_WHISPER','?help grm','Hunter');Drain()")
        self.assertEqual(['[Mortoize] GRM - Spec-lista']+['[Mortoize] Class '+str(i)for i in range(1,13)],[r.text for r in v.globals().Sent.values()])
        self.assertEqual(0,v.eval('#W.queue'));self.assertEqual(0,v.eval('W.stats.expired'))

    def test_explicit_pages_and_legacy_providers_keep_the_three_message_contract(self):
        v=stream();v.execute("Event('CHAT_MSG_WHISPER','?help grm 2 huHU','Hunter');Drain()")
        self.assertEqual(3,len(v.globals().Sent));self.assertIn('Tovább:',v.globals().Sent[3].text)
        v=stream();v.execute("p.helpMode=nil;Event('CHAT_MSG_WHISPER','?help grm','Hunter');Drain()")
        self.assertEqual(3,len(v.globals().Sent));self.assertIn('Tovább:',v.globals().Sent[3].text)

    def test_outcomes_preempt_a_long_help_batch_and_queue_remains_bounded(self):
        v=stream();v.execute("W.nextSend=Now+1;Event('CHAT_MSG_WHISPER','?help grm','Hunter');assert(W:Outcome('Other','APPROVED'));assert(#W.queue<=32);Advance(1)")
        self.assertEqual('[Mortoize] APPROVED',v.globals().Sent[1].text)
        v.execute('Drain()');self.assertEqual(14,len(v.globals().Sent));self.assertEqual(0,v.eval('#W.queue'))

    def test_privacy_guard_invalidates_every_unsent_stream_section(self):
        v=stream();v.execute("stamp='old';p.stamp=function()return stamp end;W.nextSend=Now+1;Event('CHAT_MSG_WHISPER','?help grm','Hunter');stamp='new';Drain()")
        self.assertEqual(0,len(v.globals().Sent));self.assertEqual(13,v.eval('W.stats.invalidated'))

    def test_oversized_topics_have_consistent_explicit_continuation_instead_of_truncation(self):
        v=stream();v.execute("p.help=function()local lines={};for i=1,17 do lines[i]='Section '..i end;return lines end;Event('CHAT_MSG_WHISPER','?help grm','Hunter');Drain()")
        self.assertEqual(['[Mortoize] Section 1','[Mortoize] Section 2'],[v.globals().Sent[i].text for i in [1,2]])
        self.assertIn('?help grm 2 huHU',v.globals().Sent[3].text)
        v.execute("Sent={};Event('CHAT_MSG_WHISPER','?help grm 2 huHU','Hunter');Drain()")
        self.assertEqual(['[Mortoize] Section 3','[Mortoize] Section 4'],[v.globals().Sent[i].text for i in [1,2]])

if __name__=='__main__':unittest.main(verbosity=2)
