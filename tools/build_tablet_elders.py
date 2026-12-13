from pathlib import Path
root=Path(__file__).resolve().parents[1]
en={
'npc.legend_elder':'Tablet-keeper',
'gilgamesh_tablet.guide_greet':'I have heard the old poem of Gilgamesh, and know where its first tablet lies. Ask me, and I will tell you.',
'gilgamesh_tablet.ask_first':'Where is the first tablet?',
'gilgamesh_tablet.first_hint':'Go to the sacred precinct in Uruk. The first tablet lies between the terrace of Anu and the stepped tower of Ishtar.',
'gilgamesh_tablet.referral_greet':'I know the old stories, but the keeper of Gilgamesh’s tablets lives by the first house in our village. He can tell you where to begin.',
'gilgamesh_tablet.visit_keeper':'Show me where I can find the keeper.',
'gilgamesh_tablet.referral':'Go to the first house in the village square and speak with its old man.',
'gilgamesh_tablet.ask_next':'I found the tablet. Where is the next one?',
'gilgamesh_tablet.waiting':'I keep watch over this place. Read the tablet here, and I may be able to tell you where the next one lies.',
'quest.tablets.title':'The Twelve Tablets',
'quest.tablets.search':'Find and read the twelve tablets of the Epic of Gilgamesh.',
'gilgamesh_tablet.leave':'I will go.',
}
cs={
'npc.legend_elder':'Strážce tabulek',
'gilgamesh_tablet.guide_greet':'Znám starou píseň o Gilgamešovi a vím, kde leží její první tabulka. Zeptej se a povím ti to.',
'gilgamesh_tablet.ask_first':'Kde leží první tabulka?',
'gilgamesh_tablet.first_hint':'Vydej se do posvátného okrsku v Uruku. První tabulka leží mezi terasou Anua a stupňovitou věží Ištar.',
'gilgamesh_tablet.referral_greet':'Znám staré příběhy, ale strážce Gilgamešových tabulek bydlí u prvního domu v naší vesnici. Poradí ti, kde začít.',
'gilgamesh_tablet.visit_keeper':'Ukaž mi, kde najdu strážce.',
'gilgamesh_tablet.referral':'Jdi k prvnímu domu na návsi a promluv si se starcem, který tam bydlí.',
'gilgamesh_tablet.ask_next':'Našel jsem tabulku. Kde je další?',
'gilgamesh_tablet.waiting':'Hlídám toto místo. Přečti si zdejší tabulku a možná ti budu moci prozradit, kde leží další.',
'quest.tablets.title':'Dvanáct tabulek',
'quest.tablets.search':'Najdi a přečti všech dvanáct tabulek eposu o Gilgamešovi.',
'gilgamesh_tablet.leave':'Půjdu.',
}
hints_en = {2:'on the other side of the sacred court between Anu’s terrace and Ishtar’s stepped tower in Uruk',3:'beside the palace of Uruk',4:'in the Cedar Forest, near the forest path',5:'beside Humbaba’s lair in the Cedar Forest',6:'beside Ishtar’s temple in Uruk',7:'beside the palace of Uruk',8:'near the Eanna temple in Uruk',9:'beside the Scorpion Gate',10:'at the Waters of Death',11:'beside Utnapishtim’s dwelling',12:'at the pasture outside Uruk’s walls'}
hints_cs = {2:'na opačné straně posvátného nádvoří mezi Anuovou terasou a stupňovitou věží Ištar v Uruku',3:'u paláce v Uruku',4:'v Cedrovém lese, nedaleko lesní stezky',5:'u Chumbabova doupěte v Cedrovém lese',6:'u chrámu Ištar v Uruku',7:'u paláce v Uruku',8:'u chrámu Eanna v Uruku',9:'u Škorpioní brány',10:'u Vod smrti',11:'u příbytku Utnapištima',12:'na pastvině za hradbami Uruku'}
for n in range(1,13):
    en[f'gilgamesh_tablet.elder_{n}']=f'I see you have found tablet {n}. I have walked these lands for many years. Ask where the next tablet lies.' if n<12 else 'You have found the twelfth tablet. The tale is complete; I have nothing more to reveal.'
    cs[f'gilgamesh_tablet.elder_{n}']=f'Vidím, že jsi našel tabulku číslo {n}. Prošel jsem tyto kraje mnohokrát. Zeptej se, kde leží další tabulka.' if n<12 else 'Našel jsi dvanáctou tabulku. Příběh je úplný; nemám už co prozradit.'
    en[f'gilgamesh_tablet.waiting_{n}']=f'I watch over the place where tablet {n} lies. Read it, and I may tell you where the next one can be found.'
    cs[f'gilgamesh_tablet.waiting_{n}']=f'Hlídám místo, kde leží tabulka číslo {n}. Přečti si ji a možná ti prozradím, kde najdeš další.'
    if n<12:
        en[f'gilgamesh_tablet.hint_{n+1}']=f'The next tablet, number {n+1}, lies {hints_en[n+1]}. I will mark its exact place on your map.'
        cs[f'gilgamesh_tablet.hint_{n+1}']=f'Další, {n+1}. tabulka leží {hints_cs[n+1]}. Její přesné místo ti označím na mapě.'

# Dialogues: one village guide, referral dialogue, and the twelve tablet keepers.
(root/'dialogues/gilgamesh_tablet_guide.yaml').write_text('''id: gilgamesh_tablet_guide\nstatus: reviewed\nstart: greet\nnodes:\n  greet:\n    text_key: gilgamesh_tablet.guide_greet\n    choices:\n      - {text_key: gilgamesh_tablet.ask_first, goto: first}\n      - {text_key: gilgamesh_tablet.leave}\n  first:\n    text_key: gilgamesh_tablet.first_hint\n    effects:\n      - {reveal_places: [gilgamesh_epic_tablet_1]}\n      - {set_stage: {quest: gilgamesh_tablets, stage: collecting}}\n    choices:\n      - {text_key: gilgamesh_tablet.leave}\n''')
(root/'dialogues/gilgamesh_elder_referral.yaml').write_text('''id: gilgamesh_elder_referral\nstatus: reviewed\nstart: greet\nnodes:\n  greet:\n    text_key: gilgamesh_tablet.referral_greet\n    choices:\n      - {text_key: gilgamesh_tablet.visit_keeper, goto: keeper}\n      - {text_key: gilgamesh_tablet.leave}\n  keeper:\n    text_key: gilgamesh_tablet.referral\n    effects:\n      - {reveal_places: [hunter_home_01]}\n    choices:\n      - {text_key: gilgamesh_tablet.leave}\n''')
for n in range(1,13):
    tablet=f'gilgamesh_epic_tablet_{n}'
    choices=[]
    if n<12:
        choices.append(f'      - {{text_key: gilgamesh_tablet.ask_next, goto: next, if: {{read_place: {tablet}}}}}')
    choices.append('      - {text_key: gilgamesh_tablet.leave}')
    body=f'''id: gilgamesh_tablet_elder_{n}\nstatus: reviewed\nstart: greet\nnodes:\n  greet:\n    branch:\n      - {{if: {{read_place: {tablet}}}, goto: found}}\n      - {{goto: waiting}}\n  found:\n    text_key: gilgamesh_tablet.elder_{n}\n    choices:\n'''+ '\n'.join(choices)+'\n'
    body+=f'''  waiting:\n    text_key: gilgamesh_tablet.waiting_{n}\n    choices:\n      - {{text_key: gilgamesh_tablet.leave}}\n'''
    if n<12:
        body+=f'''  next:\n    text_key: gilgamesh_tablet.hint_{n+1}\n    effects:\n      - {{reveal_places: [gilgamesh_epic_tablet_{n+1}]}}\n    choices:\n      - {{text_key: gilgamesh_tablet.leave}}\n'''
    (root/f'dialogues/gilgamesh_tablet_elder_{n}.yaml').write_text(body)

npcs=['# Elders who walk near the Gilgamesh tablets; generated by tools/build_tablet_elders.py.\n']
for n in range(1,13):
    npcs.append(f'''\n- id: gilgamesh_tablet_elder_{n}\n  name_key: npc.legend_elder\n  place: gilgamesh_epic_tablet_{n}\n  character: {{pack: retro, skin: humanMaleA, model: media/models/crowd_old_man.glb}}\n  portrait: media/portraits/crowd_old_man.jpg\n  dialogue: gilgamesh_tablet_elder_{n}\n  bio_key: npc.village_old_man.bio\n  movement: {{kind: wander, radius_m: 25, speed_m_s: 0.48, pause_s: 6}}\n  tags: [elder, tablet_keeper]\n''')
(root/'npcs/gilgamesh_tablet_elders.yaml').write_text(''.join(npcs))
for lang,vals in [('en',en),('cs',cs)]:
    path=root/f'i18n/{lang}.yaml'
    old=path.read_text()
    begin='# BEGIN Gilgamesh tablet trail (written by tools/build_tablet_elders.py; do not edit)'
    end='# END Gilgamesh tablet trail'
    if begin in old and end in old:
        old=old[:old.index(begin)].rstrip()+'\n\n'+old[old.index(end)+len(end):].lstrip('\n')
    old=old.rstrip()+'\n\n'
    block=[begin]
    import json
    for k,v in sorted(vals.items()): block.append(f'{k}: {json.dumps(v,ensure_ascii=False)}')
    block.append('# END Gilgamesh tablet trail')
    path.write_text(old+'\n'.join(block)+'\n')

# Generated village NPC data: just change their dialogue assignment, retaining existing user/source data.
p=root/'npcs/hunter_village_folk.yaml'
s=p.read_text()
import re
blocks=re.split(r'(?m)^(?=- id: )',s)
out=[]
for b in blocks:
    m=re.search(r'^- id: hv_h(\d+)_(old_man|old_woman)\n',b,re.M)
    if m:
        home,role=m.groups()
        dialogue='gilgamesh_tablet_guide' if home=='01' and role=='old_man' else 'gilgamesh_elder_referral'
        b=re.sub(r'(?m)^  dialogue: .*$',f'  dialogue: {dialogue}',b,count=1)
    out.append(b)
p.write_text(''.join(out))
