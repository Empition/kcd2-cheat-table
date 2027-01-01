import uuid,zipfile,sys,os
NS=uuid.UUID('6b1c2f0e-4d52-4a55-9a0b-0f2d77a1c0de')
plain={
'god':'imm=1,upr=1,hlh=0,slh=0,hin=0,fdm=0,sco=0,wac=0,srg*100',
'inf_health':'hlh=0,health+100/s','inf_stamina':'sco=0,wac=0,slh=0,sls=0,src=0,srg*100',
'inf_energy':'exh=0','inf_food':'dig=0','no_injuries':'hin=0,lip+1','no_fall':'fdm=0',
'zero_weight':'caw=0,eqw=0,cap+100000','durability':'wud=0,edm=0','no_spoil':'itd=0','no_dirt':'cds=0,drt=0',
'speech':'prs+30,imp+30,drd+30,crc+30,dmt+30,mgt+30','easy_lock':'lpb=0,lpn=0','easy_pick':'uva=1,uab*10',
'fix_food':'dig=0','fix_energy':'exh=0',
'no_noise':'noi=0,nbi=0,fsm=0','no_consp':'con=0','no_vis':'vib=-10,ors=-1',
'dice':'dtf=1,dbf=1','one_hit':'wat*1000','max_rep':'grm*10000',
'inf_stat_xp':'xst*10000,xag*10000,xvi*10000,xsp*10000','inf_skill_xp':'xcr*10000,xhw*10000,xma*10000,xsc*10000,xsu*10000,xsw*10000',
'horse_stamina':'sco=0,src=0,srg*100','horse_sprint':'StaminaSprint*0',
}
M=[1.5,2,3,4,5,6,7,8,9,10,20,50,100]; P=[25,50,75,100,150,200,300,400,500]
step={
'stat_xp_x':(M,lambda v:f'xst*{v},xag*{v},xvi*{v},xsp*{v}'),'skill_xp_x':(M,lambda v:f'xcr*{v},xhw*{v},xma*{v},xsc*{v},xsu*{v},xsw*{v}'),
'rep_x':(M,lambda v:f'grm*{v}'),'dmg_x':(M,lambda v:f'wat*{v},rat*{v}'),
'speed_x':([0.5,1.25,1.5,1.75,2,2.5,3,4,5],lambda v:f'rms*{v}'),
'enemy_dmg':(P,lambda v:f'hlh*{1+v/100}'),'less_dmg':([10,20,30,40,50,60,70,80,90],lambda v:f'wat*{round(1-v/100,2)}'),
'more_stamina':(P,lambda v:f'sco*{1+v/100},wac*{1+v/100}'),'more_weight':(P,lambda v:f'caw*{1+v/100}'),
}
rows=[];lua=['GMH_BUFFS = {']
def add(n,p):
    g=str(uuid.uuid5(NS,n))
    rows.append(f'\t\t<buff buff_class_id="1" buff_exclusivity_id="1" buff_id="{g}" buff_lifetime_id="0" buff_name="gmh_{n}" buff_params="{p}" duration="-1" icon_id="0" implementation="Cpp:Constant" is_persistent="false" />')
    return g
for n,p in plain.items(): lua.append(f'  {n} = "{add(n,p)}",')
for n,(vs,f) in step.items():
    lua.append(f'  {n} = {{ '+', '.join(f'{{{v}, "{add(n+"_"+str(v).replace(".","_"),f(v))}"}}' for v in vs)+' },')
lua.append('}')
# hidden perks that raise the number of perk points in every skill (the game's own rule values: 5 at level 6, 13 at the top level)
PP=[15,20,25,30,40,50]; pr=[];po=[];pl=[]
for v in PP:
    g=str(uuid.uuid5(NS,f'perk_points_{v}'))
    pr.append(f'\t\t<perk autolearnable="false" icon_id="star" perk_id="{g}" perk_name="gmh_points_{v}" perk_ui_name="ui_nm_gmh" visibility="0" />')
    po+=[f'\t\t<perk_rpg_param_override perk_id="{g}" rpg_param_key="{k}" rpg_param_value="{v}" />' for k in ('MaxPerkPoints','MinPerkPoints')]
    pl.append(f'{{{v}, "{g}"}}')
lua.append('GMH_PERKS = { '+', '.join(pl)+' }')
def perk(n):
    g=str(uuid.uuid5(NS,n)); pr.append(f'\t\t<perk autolearnable="false" icon_id="star" perk_id="{g}" perk_name="gmh_{n}" perk_ui_name="ui_nm_gmh" visibility="0" />'); return g
# hidden perks that change rule values while an entry is on
RULES={'lock':{'LockPickingToleranceBaseCoef':5,'ControllerLockPickingToleranceBaseCoef':5,'LockPickingAppropriateTolerance':0.5,'ControllerLockPickingAppropriateTolerance':0.5,
 'LockPickingCursorShakeRangeMax':0,'LockPickingCursorShakeRangeMin':0},
 'pick':{'PickpocketingMisstargetingTolerance':100000,'PickpocketingItemUncoverTimePerWeight':0.0001}}
lua.append('GMH_RULES = {')
for n,d in RULES.items():
    g=perk('rules_'+n); lua.append(f'  {n} = {{ "{g}" }},')
    po+=[f'\t\t<perk_rpg_param_override perk_id="{g}" rpg_param_key="{k}" rpg_param_value="{v}" />' for k,v in d.items()]
lua.append('}')
# skills that exclude each other in the game (table perk2perk_exclusivity), and a hidden mark for each side
PAIRS='''5ebc0272-8ffe-4fc9-b6e7-34ea88d07d26 2b9f3c56-d5f4-49b0-a259-8a89a67c8f0d
69d3ea69-8c0e-47fe-a2cb-d5ad856bf6a8 5488b9c9-f2dc-4475-81d9-6d7ef3c81773
95eedb8a-64ba-4269-b5ce-a7e420a6febb 361a6a2c-ccd2-460c-be8d-a8bb9111fe2a
9f7534a0-dd8d-49fc-8471-be4673b893a0 5315b6ae-74cd-4a37-b147-08df52e3c643
ca293053-bcd4-49cc-9432-68d651b2b114 f9de0477-2f59-4eec-b522-fa943f542277
dc580c15-f72c-431a-93cd-f1026cc8c21d 5ede4471-40c6-4af5-a4e8-71898bf64923
e0e64fa4-2655-4375-a4a2-3cd07faa8644 1d2e4036-e1a0-4679-b472-f5b59e886a8e
ed3244fe-e663-4a34-ab1f-15d13b825ec5 92f35342-63d7-4d11-80ea-6ab7f5a3c3bc'''
lua.append('GMH_PAIRS = {')
for i,l in enumerate(PAIRS.split('\n'),1):
    a,b=l.split(); lua.append(f'  {{ "{a}", "{b}", "{perk(f"mark_{i}a")}", "{perk(f"mark_{i}b")}" }},')
lua.append('}')
good=[l.split() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'good_effects.txt'))]
lua.append('GMH_GOOD = {'); lua+=[f'  {{"{g}", {sec}, "{k}"'+(', 1' if w=='w' else '')+'},' for g,sec,k,w,*_ in good]; lua.append('}')
lua.append('GMH_NIGHT = { '+', '.join(f'"{x[0]}"' for x in good if x[-1]=='night')+' }')
def table(tag,rows): return f'<?xml version="1.0" encoding="us-ascii"?>\n<database xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" name="barbora" xsi:noNamespaceSchemaLocation="../database.xsd">\n\t<{tag} version="1">\n'+'\n'.join(rows)+f'\n\t</{tag}>\n</database>\n'
xml='<?xml version="1.0" encoding="us-ascii"?>\n<database xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" name="barbora" xsi:noNamespaceSchemaLocation="../database.xsd">\n\t<buffs version="1">\n'+'\n'.join(rows)+'\n\t</buffs>\n</database>\n'
src=open(os.path.join(os.path.dirname(__file__),'game_mod_helper.lua')).read()
for x in sys.argv[2:]: src+='\n'+open(x).read()
out=sys.argv[1]; os.makedirs(out+'/Data',exist_ok=True)
man='''<?xml version="1.0" encoding="utf-8"?>
<kcd_mod>
  <info>
    <name>Game Mod Helper cheats</name>
    <description>Cheats for single player, switched on and off from a Cheat Engine table.</description>
    <author>Empition</author>
    <version>0.2.0</version>
    <created_on>28.12.2026</created_on>
    <modid>game_mod_helper</modid>
    <modifies_level>false</modifies_level>
  </info>
</kcd_mod>
'''
open(out+'/mod.manifest','w').write(man)
with zipfile.ZipFile(out+'/Data/game_mod_helper.pak','w',zipfile.ZIP_DEFLATED) as z:
    def w(n,t):
        i=zipfile.ZipInfo(n,(2027,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,t)
    w('Scripts/Mods/game_mod_helper.lua','\n'.join(lua)+'\n'+src); w('Libs/Tables/rpg/buff__game_mod_helper.xml',xml); w('Libs/Tables/rpg/perk__game_mod_helper.xml',table('perks',pr)); w('Libs/Tables/rpg/perk_rpg_param_override__game_mod_helper.xml',table('perk_rpg_param_overrides',po))
print(len(rows),'buffs')
