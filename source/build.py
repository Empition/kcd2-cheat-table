import uuid,zipfile,sys,os
NS=uuid.UUID('6b1c2f0e-4d52-4a55-9a0b-0f2d77a1c0de')
plain={
'god':'imm=1,upr=1,hlh=0,slh=0,hin=0,fdm=0,sco=0,wac=0,srg*100',
'inf_health':'hlh=0,health+100/s','inf_stamina':'sco=0,wac=0,slh=0,sls=0,src=0,srg*100',
'inf_energy':'exh=0','inf_food':'dig=0','no_injuries':'hin=0,lip+1','no_fall':'fdm=0',
'zero_weight':'caw=0,eqw=0,cap+100000','durability':'wud=0,edm=0','no_spoil':'itd=0','no_dirt':'cds=0,drt=0',
'speech':'prs+30,imp+30,drd+30,crc+30,dmt+30,mgt+30','easy_lock':'lpb=0,lpn=0,lio=2,lio&gt;2','easy_pick':'pct*20,prm=0,pqe+100',
'fix_food':'dig=0','fix_energy':'exh=0',
'no_noise':'noi=0,nbi=-0.5,fsm=0','no_consp':'con=-10','no_vis':'vib=-10,evi=-10,ors=-1',
'dice':'dtf=1,dbf=1','one_hit':'wat*1000','max_rep':'grm*10000',
'inf_stat_xp':'xst*10000,xag*10000,xvi*10000,xsp*10000','inf_skill_xp':'xcr*10000,xhw*10000,xma*10000,xsc*10000,xsu*10000,xsw*10000',
'horse_stamina':'sco=0,src=0,srg*100','horse_sprint':'StaminaSprint*0',
}
if os.environ.get('GMH_TEST'): plain.update({'t1':'lio+5','t2':'lio*10','t3':'lio&gt;2','t4':'lio=2'})
M=[1.5,2,3,4,5,6,7,8,9,10,20,50,100]; P=[25,50,75,100,150,200,300,400,500]
step={
'stat_xp_x':(M,lambda v:f'xst*{v},xag*{v},xvi*{v},xsp*{v}'),'skill_xp_x':(M,lambda v:f'xcr*{v},xhw*{v},xma*{v},xsc*{v},xsu*{v},xsw*{v}'),
'rep_x':(M,lambda v:f'grm*{v}'),'dmg_x':(M,lambda v:f'wat*{v},rat*{v}'),
'speed_x':([0.5,1.25,1.5,1.75,2,2.5,3,4,5],lambda v:f'rms*{v}'),
'enemy_dmg':(P,lambda v:f'hlh*{1+v/100}'),'fast_reload':([5,7,10],lambda v:f'rls*{v}'),
'less_dmg':([10,20,30,40,50,60,70,80,90],lambda v:f'wat*{round(1-v/100,2)}'),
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
 'pick':{'PickpocketingMaxSkillChargeTime':60,'PickpocketingItemUncoverTimePerWeight':0.0001,'PickpocketingOneTileUncoveredAtSkill':-3,'PickpocketingThreeTilesUncoveredAtSkill':-2,
 'PickpocketingAllTilesUncoveredAtSkill':-1,'PickpocketingMinChargeTime':0.1,'PickpocketingTimeChancePenaltyBest':0,'PickpocketingTimeChancePenaltyWorst':0,'PickpocketingAngleChancePenalty':0,
 'PickpocketingRobbedAngrinessChancePenalty':0},
 'smith_perfect':{'BlacksmithingMaxQualityLossFactor':0,'BlacksmithingOverheatQualityLossCoef':0},
 'smith_skip':{'BlacksmithingMaxCompletionGainFactor':1}}
if os.environ.get('GMH_TEST'): RULES.update({'ptbig':{'PickpocketingMisstargetingTolerance':100000},'ptsmall':{'PickpocketingMisstargetingTolerance':0.01},'pcap':{'PickpocketingRandomChanceRollMinCap':1},'pcap0':{'PickpocketingRandomChanceRollMinCap':0}})
SMITH=[0.03,0.04,0.05,0.06,0.07,0.08,0.09,0.1,0.12,0.14,0.16,0.18,0.2,0.25,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1]   # normal: 0.02 per stroke, 1 = finished at once
for i,v in enumerate(SMITH,1): RULES[f'smith_fast_{i}']={'BlacksmithingMaxCompletionGainFactor':v}
lua.append('GMH_SMITH = { '+', '.join(map(str,SMITH))+' }')
lua.append('GMH_RULES = {')
for n,d in RULES.items():
    g=perk('rules_'+n); lua.append(f'  {n} = {{ "{g}" }},')
    po+=[f'\t\t<perk_rpg_param_override perk_id="{g}" rpg_param_key="{k}" rpg_param_value="{v}" />' for k,v in d.items()]
lua.append('}')
good=[l.split() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'good_effects.txt'))]
lua.append('GMH_GOOD = {'); lua+=[f'  {{"{g}", {sec}, "{k}"'+(', 1' if w=='w' else '')+'},' for g,sec,k,w,*_ in good]; lua.append('}')
lua.append('GMH_NIGHT = { '+', '.join(f'"{x[0]}"' for x in good if x[-1]=='night')+' }')
# items that the game marks with the tag "poached" or "harvester", from hunted animals (item.xml, game version 1.5.6)
POACHED="""14503d71-7b97-42a2-af4e-90dbc62b5fe7 deerRump
1df1ee61-0b44-4efd-bfa4-37efbcd4be42 roeDeerMeat
45f9883e-73b1-429f-a127-34fbfd7084aa roeDeerLoin
490b5820-b717-4750-bca4-ae5e26eb7368 boarRump
537ef442-be44-4e97-85a4-cc02344d8a5e deerHeart
78dca400-f504-42ff-a02b-700018f39993 boarTenderloin
84fb8a3d-fa6d-4b01-a354-f0ac110a3536 boarKidney
95328452-30e4-46b9-a90b-195c67708e52 deerFlank
a0a6a756-e204-4943-b215-543471b5cc39 deerMeat
a1dda25f-3a35-4376-b198-4e5173c742a8 special_deerSkin
a4f0f4c8-dc3f-4cb2-be89-f0f56fbb09fa special_teethBoar
ba4b74ad-f8f1-427e-905b-1bc8c27163e7 boarMeat
c6d9387a-30de-469a-a785-3220bf0426ba roeKidney
d1d1b932-4b23-4622-bd7e-b77ad40e29cd skin_roe
e0a9faa2-46d4-4b4e-a619-9a56c1c29007 skin_boar
e8676cb3-98a9-4a71-949e-cb463e6f7732 animal_antlers
2f5c4392-46cd-4319-a710-f50edd0c2adf skin_horse
3590f22a-3fcf-441a-9774-6c3f87f6d190 cowKidney
3db25e6e-dfe2-4b06-a079-80e6064073c4 special_attire
493563fc-0d46-4ee7-a947-85d6c4063003 special_pigSkin
5a3a64c0-d3ee-4be1-b070-543de4a678f1 lambStomach
5ff91d0f-e525-4b37-9256-d8fea8be1c8d cowTongue
661cee65-b667-46d4-9cf8-8bd3dafe5fdd beefTenderloin
6932b7a6-0870-4fa0-b8cc-f7dbde0add4f animal_sheepCasings
6dc82f14-f86d-4e37-99e6-34b4f3408e12 skin_wolf
8438f1a0-18c2-4a47-89c6-bf3f00bcae67 pigTenderloin
87a65e52-dfa1-4b45-9306-0b7083f93c90 skin_hare
90bc395d-39ee-460a-a658-f434ed2df760 rabbitLiver
b979154f-5b69-45dd-848d-b56a1d3e6e0e special_lard
bc12d87c-542b-4de0-a3cf-b6fbff67a966 skin_sheep
c0dd0e15-8cb8-4342-9a4b-eb3d217421c9 skin_dog
c76db6a9-9f8c-487a-bb0b-48b16b47b75f special_bezoar
e5ac7c40-263d-4fba-8c00-343e9b112aef special_cowSkin
e9170235-1d45-465b-bdec-a5599605e15e pigLiver"""
lua.append("GMH_POACHED = {"); lua+=[f'  ["{l.split()[0]}"] = true, -- {l.split()[1]}' for l in POACHED.splitlines()]; lua.append("}")
# quest items (IsQuestItem in item.xml, game version 1.5.6) and keys, which know their own lock: "Stolen items become yours" leaves them alone
quest=[l.split()[0] for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'quest_items.txt'))]
lua.append("GMH_QUEST = {"); lua+=['  '+' '.join(f'["{g}"] = true,' for g in quest[i:i+3]) for i in range(0,len(quest),3)]; lua.append("}")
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
# separate small file, only installed when the player asks for it: no skill excludes another one
with zipfile.ZipFile(out+'/skills.pak','w',zipfile.ZIP_DEFLATED) as z:
    for n,t in (('Libs/Tables/rpg/perk2perk_exclusivity.tbl',''),('Libs/Tables/rpg/perk2perk_exclusivity.xml',table('perk2perk_exclusivitys',['\t\t<perk2perk_exclusivity first_perk_id="" second_perk_id="" />']))):
        z.writestr(zipfile.ZipInfo(n,(2027,1,1,0,0,0)),t)
print(len(rows),'buffs')
