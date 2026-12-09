# States and troubleshooting

The root `?help` distinguishes operational services from command guides. `?help grm`, `?help grm prof` and `?help grm spec druid` remain readable when the bridge is missing or the roster is pending. Documentation cannot execute commands: requests require the native addon and its authorization/approval checks. Private invitation words and configured Cell keywords retain native adapter visibility rules.

The opening `?help` keeps visible loaded services in the list even while waiting for roster data or restricted by native rights. Follow the specific module help for its reason. Hidden/private audiences remain hidden. Missing addon, stopped operation, pending roster, restricted rights, unsupported capability and internal provider error are different states. Static GRM/DKP/MRC syntax can be read without gaining execution rights.

Use `/mwh` for the complete local catalog and provider diagnostics. It contains every topic and Class without whispering. Remote help has at most three UTF-8-safe messages per page, including its continuation command. A new help query or action cancels obsolete unsent help.

Final outcomes take priority over ordinary notices and help. The output queue stays bounded at 32 messages; outcome messages have a 60-second lifetime and at most three failed send attempts. A successful send API call is not a server delivery acknowledgement. DKP marks a request notified only after a successful send; failed or rejected enqueue does not mark it notified. Expired, invalidated and failed output are counted. The provider's own request inbox remains the source of truth.

Compatibility is based on provider ABI1 and optional capabilities, not equal addon RC labels. Each product can be updated independently. The selected embedded LibStub minor supplies one shared listener; restart the entire client after installing new addon files. Helper is optional; GRM, GuildDKP and MRC retain their own storage, permissions and native actions. No private whisper transcript is saved.

New expanded sections are authored in Hungarian and English. Existing translations remain intact; new untranslated sentences use English fallback. This does not change player names, commands, stored data or the client's language.


Root ?help sends one module per line, up to five messages. Structured GRM topics send up to 16 messages; explicitly requested pages remain limited to three messages. Bare ?grm and empty ?grm profile explain usage without submitting requests. Own-Class specs and all 11 professions are visible on the first page. /mwh status opens Overview, including separate native Guild Note and Officer Note edit API results, request permission and roster state. Sender eligibility rejection is distinct from receiver note rights.


New field shortcuts: ?grm spec Fury, ?grm gs 6400, ?grm prof Eng JC. They submit a profile request for the named field only and cannot clear the whole profile. Combined fields: ?grm profile Fury 6400 (Eng, JC); specs and GS may be separated by a space or comma. Use values valid for your own Class. Bare ?grm spec and ?grm spec warrior/all show help; ?grm spec Fury submits a value. Structured GRM help has a title, choice rows, submission examples and result explanation. The full requested spec/profession list is sent automatically in multiple messages; explicit old page numbers still work.
