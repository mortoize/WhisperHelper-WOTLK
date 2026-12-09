-- Generated help index. Body strings are in the optional documentation addon.
local L=_G["Mortoizes_WhisperHelper_DocumentationLocale"]
L.guide={order={"installation","chapter-1","chapter-2","chapter-3","chapter-4","localization","commands-grm","commands-providers","troubleshooting"},locales={}}
L.guideDataAddon="Mortoizes_WhisperHelper_Documentation"
L.guideState="not-ready"
function L:EnsureGuide()
 if self.guideDataReady then self.guideState="ready";return true end
 if self.guideState=="loading"or self.guideState=="error"then return false end
 if InCombatLockdown and InCombatLockdown()then return false end
 self.guideState="loading"
 local ok,reason
 if LoadAddOn then
  local success,value,err=pcall(LoadAddOn,self.guideDataAddon)
  ok=success and value;reason=success and err or value
 end
 if ok and self.guideDataReady then self.guideState="ready";self.guideError=nil;return true end
 self.guideState="error";self.guideError=tostring(reason or"MISSING");return false
end
local function page(code,id,title)
 return setmetatable({title=title},{__index=function(t,key)
  if key~="text"then return end
  if not L:EnsureGuide()then
   return (L.TextID and L:TextID("HELP")or"Help")..": "..L.guideDataAddon.." ("..tostring(L.guideError or"combat")..")"
  end
  local selected=L.guideBodies[code]or{}
  local value=selected[id]or(L.guideBodies.enUS or{})[id]or""
  rawset(t,"text",value);return value
 end})
end
L.guide.locales["enUS"]={
 ["installation"]=page("enUS","installation","Installation and updates"),
 ["chapter-1"]=page("enUS","chapter-1","Getting started"),
 ["chapter-2"]=page("enUS","chapter-2","Requests and results"),
 ["chapter-3"]=page("enUS","chapter-3","Invitations and interruptions"),
 ["chapter-4"]=page("enUS","chapter-4","Compatibility and privacy"),
 ["localization"]=page("enUS","localization","Languages and the EC guide"),
 ["commands-grm"]=page("enUS","commands-grm","GRM commands and selectable values"),
 ["commands-providers"]=page("enUS","commands-providers","DKP, invitations, DBM and Cell"),
 ["troubleshooting"]=page("enUS","troubleshooting","States and troubleshooting"),
}
L.guide.locales["huHU"]={
 ["installation"]=page("huHU","installation","Telepítés és frissítés"),
 ["chapter-1"]=page("huHU","chapter-1","Kezdés"),
 ["chapter-2"]=page("huHU","chapter-2","Kérelmek és eredmények"),
 ["chapter-3"]=page("huHU","chapter-3","Meghívás és megszakítás"),
 ["chapter-4"]=page("huHU","chapter-4","Kompatibilitás és adatvédelem"),
 ["localization"]=page("huHU","localization","Nyelvek és az EC súgó"),
 ["commands-grm"]=page("huHU","commands-grm","GRM-parancsok és választható értékek"),
 ["commands-providers"]=page("huHU","commands-providers","DKP, meghívások, DBM és Cell"),
 ["troubleshooting"]=page("huHU","troubleshooting","Állapotok és hibaelhárítás"),
}
L.guide.locales["deDE"]={
 ["installation"]=page("deDE","installation","Installation und Aktualisierungen"),
 ["chapter-1"]=page("deDE","chapter-1","Angefangen haben"),
 ["chapter-2"]=page("deDE","chapter-2","Anfragen und Ergebnisse"),
 ["chapter-3"]=page("deDE","chapter-3","Einladungen und Unterbrechungen"),
 ["chapter-4"]=page("deDE","chapter-4","Kompatibilität und Privatsphäre"),
 ["localization"]=page("deDE","localization","Sprachen und der EG-Leitfaden"),
 ["commands-grm"]=page("deDE","commands-grm","GRM commands and selectable values"),
 ["commands-providers"]=page("deDE","commands-providers","DKP, invitations, DBM and Cell"),
 ["troubleshooting"]=page("deDE","troubleshooting","States and troubleshooting"),
}
L.guide.locales["frFR"]={
 ["installation"]=page("frFR","installation","Installation et mises à jour"),
 ["chapter-1"]=page("frFR","chapter-1","Commencer"),
 ["chapter-2"]=page("frFR","chapter-2","Demandes et résultats"),
 ["chapter-3"]=page("frFR","chapter-3","Invitations et interruptions"),
 ["chapter-4"]=page("frFR","chapter-4","Compatibilité et confidentialité"),
 ["localization"]=page("frFR","localization","Les langues et le guide de la CE"),
 ["commands-grm"]=page("frFR","commands-grm","GRM commands and selectable values"),
 ["commands-providers"]=page("frFR","commands-providers","DKP, invitations, DBM and Cell"),
 ["troubleshooting"]=page("frFR","troubleshooting","States and troubleshooting"),
}
L.guide.locales["esES"]={
 ["installation"]=page("esES","installation","Instalación y actualizaciones"),
 ["chapter-1"]=page("esES","chapter-1","Comenzar"),
 ["chapter-2"]=page("esES","chapter-2","Solicitudes y resultados"),
 ["chapter-3"]=page("esES","chapter-3","Invitaciones e interrupciones"),
 ["chapter-4"]=page("esES","chapter-4","Compatibilidad y privacidad"),
 ["localization"]=page("esES","localization","Idiomas y guía de la CE"),
 ["commands-grm"]=page("esES","commands-grm","GRM commands and selectable values"),
 ["commands-providers"]=page("esES","commands-providers","DKP, invitations, DBM and Cell"),
 ["troubleshooting"]=page("esES","troubleshooting","States and troubleshooting"),
}
L.guide.locales["esMX"]={
 ["installation"]=page("esMX","installation","Instalación y actualizaciones"),
 ["chapter-1"]=page("esMX","chapter-1","Comenzar"),
 ["chapter-2"]=page("esMX","chapter-2","Solicitudes y resultados"),
 ["chapter-3"]=page("esMX","chapter-3","Invitaciones e interrupciones"),
 ["chapter-4"]=page("esMX","chapter-4","Compatibilidad y privacidad"),
 ["localization"]=page("esMX","localization","Idiomas y guía de la CE"),
 ["commands-grm"]=page("esMX","commands-grm","GRM commands and selectable values"),
 ["commands-providers"]=page("esMX","commands-providers","DKP, invitations, DBM and Cell"),
 ["troubleshooting"]=page("esMX","troubleshooting","States and troubleshooting"),
}
L.guide.locales["ruRU"]={
 ["installation"]=page("ruRU","installation","Установка и обновления"),
 ["chapter-1"]=page("ruRU","chapter-1","Начало работы"),
 ["chapter-2"]=page("ruRU","chapter-2","Запросы и результаты"),
 ["chapter-3"]=page("ruRU","chapter-3","Приглашения и перерывы"),
 ["chapter-4"]=page("ruRU","chapter-4","Совместимость и конфиденциальность"),
 ["localization"]=page("ruRU","localization","Языки и руководство ЕС"),
 ["commands-grm"]=page("ruRU","commands-grm","GRM commands and selectable values"),
 ["commands-providers"]=page("ruRU","commands-providers","DKP, invitations, DBM and Cell"),
 ["troubleshooting"]=page("ruRU","troubleshooting","States and troubleshooting"),
}
L.guide.locales["koKR"]={
 ["installation"]=page("koKR","installation","설치 및 업데이트"),
 ["chapter-1"]=page("koKR","chapter-1","시작하기"),
 ["chapter-2"]=page("koKR","chapter-2","요청 및 결과"),
 ["chapter-3"]=page("koKR","chapter-3","초대 및 중단"),
 ["chapter-4"]=page("koKR","chapter-4","호환성 및 개인 정보"),
 ["localization"]=page("koKR","localization","언어 및 EC 가이드"),
 ["commands-grm"]=page("koKR","commands-grm","GRM commands and selectable values"),
 ["commands-providers"]=page("koKR","commands-providers","DKP, invitations, DBM and Cell"),
 ["troubleshooting"]=page("koKR","troubleshooting","States and troubleshooting"),
}
L.guide.locales["zhCN"]={
 ["installation"]=page("zhCN","installation","安装和更新"),
 ["chapter-1"]=page("zhCN","chapter-1","开始"),
 ["chapter-2"]=page("zhCN","chapter-2","要求和结果"),
 ["chapter-3"]=page("zhCN","chapter-3","邀请和中断"),
 ["chapter-4"]=page("zhCN","chapter-4","兼容性和隐私"),
 ["localization"]=page("zhCN","localization","语文和欧共体指南"),
 ["commands-grm"]=page("zhCN","commands-grm","GRM commands and selectable values"),
 ["commands-providers"]=page("zhCN","commands-providers","DKP, invitations, DBM and Cell"),
 ["troubleshooting"]=page("zhCN","troubleshooting","States and troubleshooting"),
}
L.guide.locales["zhTW"]={
 ["installation"]=page("zhTW","installation","安裝和更新"),
 ["chapter-1"]=page("zhTW","chapter-1","開始"),
 ["chapter-2"]=page("zhTW","chapter-2","要求和結果"),
 ["chapter-3"]=page("zhTW","chapter-3","邀請和中斷"),
 ["chapter-4"]=page("zhTW","chapter-4","相容性和隱私"),
 ["localization"]=page("zhTW","localization","語文和歐共體指南"),
 ["commands-grm"]=page("zhTW","commands-grm","GRM commands and selectable values"),
 ["commands-providers"]=page("zhTW","commands-providers","DKP, invitations, DBM and Cell"),
 ["troubleshooting"]=page("zhTW","troubleshooting","States and troubleshooting"),
}
