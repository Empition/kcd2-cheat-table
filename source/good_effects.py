#!/usr/bin/env python3
"""Lists the good timed effects of the game: good_effects.py TABLES/Libs/Tables/rpg/buff*.xml ... > good_effects.txt
Only needed again when the game gets new effects. One line: guid, seconds, kind, w = counts in game time, name."""
import sys,re,xml.etree.ElementTree as E
# injuries, poison, drunkenness and the like are no good effects; healing that is over at once cannot last
BAD_CLASS={'0','5','7','14','16','17','20','21','22'}
LEAVE=re.compile(r'(^test_|autotest|_heal(_|$)|^healthEat|haggle_denial|penalty|_debuff|_cooldown|jail_|one_way|hard_to_kill|basic_theology|eagle_eye|perk_painkiller|^potion_antidote$|alcoTeleport|_watcher$|^alcohol_desc|^food_test|Antidote$)')
seen={}
for f in sys.argv[1:]:
    for b in E.parse(f).getroot().iter('buff'):
        a=b.attrib; n=a['buff_name']; sec=float(a.get('duration','0')); night='owl' in a.get('buff_params','')
        if sec<=0 or a.get('buff_ui_type_id') not in ('1','4') or a['buff_class_id'] in BAD_CLASS or LEAVE.search(n): continue
        if not a.get('buff_params'): continue
        fam=a.get('buff_family_id')
        kind='f'+fam+('ld' if n.startswith('ldpotion') else '') if fam else 'c'+a['buff_class_id'] if a['buff_exclusivity_id']=='3' else 'i'+a['buff_id'][:8]
        seen.setdefault(a['buff_id'],(a['buff_id'],int(sec),kind,'w' if 'WorldTime' in a['implementation'] else '-',n+(' night' if night else '')))
for x in sorted(seen.values(),key=lambda x:x[4]): print(*x)
