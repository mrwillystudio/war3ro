"""Rebuild the RO ATLAS D02 skill catalogue from the local v63 extract.

Use this directory as a bundle with map_extract. The parser checks rawcodes and
the JASS grants before emitting any records. Captions are from ability tooltips.
"""
import json
import re
from collections import Counter
from pathlib import Path

import sys
base = Path(sys.argv[1])
source = base / 'map_extract'


def load(section):
    doc = json.loads((source / f'objects_w3{section}.json').read_text('utf8'))
    return {obj['id']: obj['fields'] for obj in doc['objects']}


units, spells, items, tech = map(load, 'uatq')
jass = (source / 'extracted/war3map.j').read_text('utf8')
jobs = """H001 H000 H004 H005 E000 H007 H008 H00B H02F HRK1 H00E H02E O001 Obla
N00F H00F H00G Otch H00H E002 H00I H02O E003 E004 E00G E0GY H00K H00Q H00W
H011 O008 OK01 E006 O00K H020 Ofar Oshd""".split()
catalog = {key: [] for key in jobs}

# A077 and AEar are disabled placeholders. AEme unlocks only on rebirth.
# AId0 is the invisible +10 armor component of Cavalry Mastery.
skip = set("""A0GI A0EI A0GK A0BK A0HW A0CF A0BL A0F8 A0H2 AInv AId0
AIx4 AWI0 AWF0 AFX0 A077 AEme""".split())
passive = set("""A003 A00C A00F A00I A00J A00S A01C A01I A02H A04B A04E
A072 A07E A07S A090 A093 A09H A09U A09X A0A1 A0BD A0CT A0EK A0GF A0JZ ACvp
AIau AIbx AOcr ARK1 ARK2 ARK5 ARKT ASSM ASST AZp1 Aamk ANde AZT1 A0IZ""".split())


def clean(text):
    text = re.sub(r'(?i)\|c[0-9a-f]{8}|\|r', '', text or '').replace('|n', '\n')
    text = text.replace('初新者', '初心者').replace('ㄧ', '一').replace('的的', '的')
    text = text.replace('槍槍射程', '槍械射程').replace('概率', '機率').replace('Hp', 'HP')
    text = text.replace('水漥', '水窪').replace('和 [強酸攻擊] 技能基底重疊。', '')
    text = text.replace(' x ', '×').replace('×2x5', '×2×5')
    text = re.sub(r'[\t \u3000]+([，。])', r'\1', text)
    text = re.sub(r'[:：] *', '：', text)
    return '\n'.join(s.strip() for s in text.splitlines() if s.strip())


def title(key):
    return clean(spells[key]['anam:0:0'])


def tooltip(key, level=1):
    return clean(spells[key].get(f'aub1:{level}:0'))


def item_name(key):
    return re.sub(r'^\[\w+\]|（1洞）$', '', clean(items[key]['unam']))


def item_list(codes):
    choices = [item_name(k) for k in codes.split()]
    if len(choices) == 1:
        return choices[0]
    return '、'.join(choices[:-1]) + '或' + choices[-1]


# Short editorial corrections and effects from secondary state tooltips.
body = {
    'A000': '恢復指定玩家的 HP，恢復量隨技能等級與 INT 提高。對不死系魔物使用可造成傷害。\n'
            + '\n'.join(tooltip('A000').splitlines()[1:]),
    'A0JU': '再次演奏上一次施放的歌曲，效果依曲目而異。\n' +
            '\n'.join(tooltip('A0JU', lv).splitlines()[1].rstrip('。') +
                      '（' + ('10' if lv == 2 else '20') + ' 秒）' for lv in range(2, 6)) +
            '\n冷卻時間：45',
    'A0GF': tooltip('A0GF', 2),
    'A0E7': '從攻擊型、偵查型、被動型老鷹中選擇一種。選擇後可用 D 召喚獵鷹或切換被動攻擊模式。',
    'A0IZ': '受到傷害時有 8% 機率完全格擋該次傷害。',
}
notes = {
    'A04H': '使用前先學習手推車使用。',
    'A00R': '滿級時提高 300 ATK 與 30 DEF。',
    'A05A': '搭配巨毒短劍時降低目標 50% 移動速度，傷害變為 (AGI×5 + 10000) + 2000×5 秒。',
    'A08V': '裝備聖光之戟時持續時間延長至 30 秒。',
    'A0AW': '裝備死亡引導者或幻影死亡引導者時，攻擊額外附帶 AGI×0.3 真實傷害，吸血提高至 20%。',
    'ADKA': '裝備幻影沙漠的黃昏時冷卻時間縮短至 30 秒。',
    'AUcs': '疾風之弓使傷害變為 15000 + AGI×10。凜冬結晶使傷害變為 20000 + AGI×10，轉為魔法傷害且不計爆擊。',
    'A09N': '裝備預言錄時傷害變為 (自身 INT + 目標 INT)×8，暈眩延長至 0.66 秒。',
    'A0JI': '轉生後再發動機率提高至 50%，傷害變為 (STR×1.5 + 500)×5，冷卻 7 秒。再裝備精工黃色狐尾草杖時分別為 75%、(STR×2 + 750)×5、6 秒。',
    'A09G': '轉生後再發動機率提高至 50%，傷害變為 (INT + 500)×5，冷卻 12 秒。',
    'A01P': '裝備精工黃色狐尾草杖時冷卻時間縮短至 20 秒。',
    'A0GZ': '裝備精工黃色狐尾草杖時額外受 MATK 加成，冷卻時間縮短至 35 秒。',
    'ACca': '再裝備元靈繼承者時冷卻時間縮短至 30 秒。',
    'A07V': '裝備元靈繼承者時額外受 MATK 加成。',
    'A08H': '裝備元靈繼承者時額外受 MATK 加成。',
    'A0AG': '裝備元靈繼承者時額外受 MATK 加成。',
}


def correct_cooldown(key, desc):
    # Two static tooltips differ from the actual World Editor cooldown values.
    if key == 'A00A':
        assert [spells[key][f'acdn:{i}:0'] for i in range(1, 11)] == [7.5] + [5] * 9
        return desc.replace('冷卻時間：5', '冷卻時間：Lv.1 為 7.5 秒，Lv.2 起為 5 秒')
    if key == 'A07O':
        assert {spells[key][f'acdn:{i}:0'] for i in range(1, 11)} == {40}
        return desc.replace('冷卻時間：35', '冷卻時間：40')
    return desc


def add(hero, key, group, *, header='', name=None, text='', train=False,
        source_icon=None, gear='', replaces=''):
    obj = spells[key]
    label = name or title(key)
    # Use learning text only for learnable abilities. Some innate abilities
    # retain copied editor-only descriptions, notably A09G and A05A.
    desc = text or body.get(key) or (train and clean(obj.get('arut:0:0'))) or tooltip(key)
    desc = correct_cooldown(key, desc)
    info = dict(id=key, name=label,
                desc=clean('\n'.join(filter(None, [header, desc, notes.get(key)]))),
                group=group, icon=spells[source_icon or key]['aart:0:0'], passive=key in passive)
    if train:
        info['levels'] = int(obj['alev:0:0'])
    if key not in passive:
        hk = obj.get('ahky:0:0')
        if not hk:
            match = re.search(r'\(([A-Z])\)', clean(obj['atp1:1:0']))
            hk = match[1] if match else None
        if hk:
            info['hotkey'] = hk
    if gear:
        info['gear'] = gear.split()
    if replaces:
        info['replaces'] = replaces
    assert len(key) == 4 and desc and label and info['icon'], key
    assert not re.search(r'[|<>]|TRIGSTR_|未開啟|－效果包|玩家光圈|模型－|基底重疊', label + info['desc']), info
    assert key not in {r['id'] for r in catalog[hero]}, (hero, key)
    catalog[hero].append(info)


def display_order(row):
    key = row.get('hotkey') or spells[row['id']].get('arhk:0:0') or '-'
    idx = 'WERTFDVG'.find(key)
    return row['group'] != '可學技能', (idx if idx >= 0 else 9)


for hero in jobs:
    for key in units[hero]['uhab'].split(','):
        add(hero, key, '可學技能', train=True)
    for key in units[hero]['uabi'].split(','):
        if key not in skip and key != 'ARS1':
            add(hero, key, '天生技能')
    catalog[hero].sort(key=display_order)

# Derive grants from the actual Metempsychosis trigger, retaining both branches
# where they represent distinct skills. Temporary mount H0R1 belongs to H00Q.
trigger = 'Trig_Metempsychosis_Ability_'
conds, actions = jass.split('function ' + trigger + 'Actions ', 1)
actions = actions.split('endfunction', 1)[0]
branches = re.split(r'(?m)^    if \( '+trigger+r'Func(\d{3})C\(\) \) then', actions)
assert len(branches) == 57
for code, action in zip(branches[1::2], branches[2::2]):
    funcs = re.findall(r'function '+trigger+'Func'+code+r'(?:Func\d+)?C takes .*?\n(.*?)endfunction', conds, re.S)
    heroes = re.findall(r"udg_TypeUnit == '(.{4})'", ''.join(funcs))
    grant = re.findall(r"UnitAddAbilityBJ\( '(.{4})'", action)
    assert heroes and grant, code
    for hero in heroes:
        if hero == 'H0R1':
            continue
        for key in grant:
            if key in {'A0DQ', 'AEar', 'A0GF'}:
                continue
            header = ''
            if key in ('ACr1', 'A0IM'):
                header = '轉生時選擇巴奇利以外的祝福。'
            if key == 'A05L':
                header = '轉生後尚未改修火、水、風忍時可用。'
            add(hero, key, '轉生技能', header=header)

# Combo states.
add('H020', 'ANfl', '連攜技能', header='施放紅焰腳後取代飛腳踢。', replaces='A0H7')
add('O008', 'A0K5', '連攜技能', header='施放霧裡砍劈後可用，改修忍術後改為金蟬脫殼。')
assert "set udg_abtB = 'A0K5'" in jass
assert "GetRandomInt(1, 1000) <= 80" in jass and "udg_SS_ABILITY_PARRY = 'A0IZ'" in jass

# Moon Shadow conversion replaces three learned abilities and two innate ones.
add('O008', 'A0GF', '三系忍術共通', header='改修火、水或風忍時取代投擲飛鏢。', replaces='A05L')
add('O008', 'ACs7', '三系忍術共通', header='改修火、水或風忍時取代隱身攻擊。', replaces='A0K5')
for switch, name in [('A0GC', '火忍'), ('A0GD', '水忍'), ('A0GE', '風忍')]:
    for i in range(3, 6):
        key, old = spells[switch][f'Neg{i}:1:{i}'].split(',')
        assert f"SetUnitAbilityLevelSwapped( '{key}', udg_u_itemtrigger, 10 )" in jass
        # Lv.10 is assigned at the initial swap, but F stays locked by arqa=2.
        req = spells[key].get('areq:0:0')
        stage = tech[req]['gnam:' + spells[key]['arqa:0:0'] + ':0'][:2] if req else '初階'
        add('O008', key, name, header=f'三系擇一。{stage}{name}解鎖此技能（Lv.10），取代{title(old)}。',
            train=True, replaces=old)

# Rune Mastery consumes one material stack to activate one effect.
for i, recipe in enumerate(tooltip('ARKD').splitlines()[1:6], 1):
    key = f'ARK{i}'
    material = recipe.split('：')[1]
    assert f"'{key}'" in jass
    add('HRK1', key, '盧恩石', header=f'盧恩精熟消耗{material}。同時只能啟用一種盧恩石。')

# Falcon selection is a Spell Book. D toggles two proc modes on the passive path.
for key in spells['A0E7']['spb1:1:1'].split(','):
    label = title(key).split(' ')[-1]
    detail = tooltip(key) if key != 'A0HR' else '按 D 在閃電衝擊和獵鷹突擊之間切換。'
    if key != 'A0HR':
        detail += '\n召喚持續 60 秒，冷卻 30 秒。'
    add('H00K', key, '馴鷹術三選一', name=label, text=detail)
for key, mode in [('A0JK', '閃電衝擊'), ('A0JJ', '獵鷹突擊')]:
    add('H00K', key, '被動型老鷹', name=mode, text='\n'.join(tooltip(key).splitlines()[2:]),
        header='被動型老鷹專用，按 D 切換攻擊模式。')

# D02 equipment triggers (Trig_Get_Item_Abitily_On). Use actual replacement IDs
# from Engineering Upgrade pairs, including abilities which retain their names.
gear_skills = [
    ('H00B', 'A0CO', 'rat3 I0LZ I0D0'),
    ('H00W H011', 'A0II', 'I0HV'),
    ('H00W', 'A0J4', 'sror'),
    ('H00E', 'A0GS', 'I0EN rots IGDS'),
    ('H00E', 'A0H4', 'I0FD tsct'),
    ('H02E', 'A04D', 'I0EN rots IGDS'),
    ('H02E', 'A0J9', 'I0FD dtsb'),
    ('H00F', 'A0HG', 'plcl'),
    ('H00G Otch', 'A0IO', 'I0L3'),
    ('E002', 'A0AF', 'dtsb I0FD'),
    ('O008', 'AEIF', 'oven')
]
for heroes, switch, gear in gear_skills:
    key, old = spells[switch]['Neg3:1:3'].split(',')
    assert f"UnitAddAbilityBJ( '{switch}'" in jass
    change = '強化' if title(key) == title(old) else '取代'
    for hero in heroes.split():
        assert old in units[hero]['uhab']
        add(hero, key, '裝備技能', header=f'裝備{item_list(gear)}時{change}{title(old)}。',
            train=True, gear=gear, replaces=old)

add('H02F', 'A0IZ', '裝備技能', name='雙劍格擋', header='裝備阿波羅盔甲時生效。',
    source_icon='A0J0', gear='I0JQ')
assert spells['ARS1']['areq:0:0'] == spells['A0JH']['areq:0:0'] == 'nWRE'
add('H00Q', 'ARS1', '裝備技能', header='裝備獵鷹閃電弓或剪裁服裝時可用。', gear='I0LK I07W')
for heroes, key, gear, old, requirement in [
    ('E00G E0GY', 'A0EJ', 'I0AZ I04R IOSW', 'A088', ''),
    ('E004', 'A0I1', 'ajen', 'A088', ''),
    ('H00I', 'A0K4', 'I0NC', 'ACcl', '轉生後'),
    ('O008', 'ACca', 'I076', 'A05L', '轉生後'),
    ('O001', 'AIrr', 'I0I6', 'Aroa', '轉生後'),
    ('N00F', 'A0I6', 'I03E I02F I02C I0EM', 'ACvp', ''),
    ('E002', 'ACim', 'dtsb', 'AMNI', ''),
    ('H00K', 'A0JH', 'I0LK I07W', '', '轉生後')
]:
    assert f"UnitAddAbilityBJ( '{key}'" in jass
    action = '持有' if key == 'A0I6' else '裝備'
    effect = f'取代{title(old)}' if old and title(old) != title(key) else '可用'
    for hero in heroes.split():
        add(hero, key, '裝備技能', header=f'{requirement}{action}{item_list(gear)}時{effect}。',
            gear=gear, replaces=old)

# Valkyrie's Blessing allows Super Novices to self-study equipment techniques.
# AV09 is added directly (not the unused AF09 replacement).
for i, gear in enumerate('I0JZ I0E9 I0DI I0LZ dtsb I0EN tsct rots IGDS plcl'.split(), 1):
    hero, parent = ('H00W', 'ASST') if i <= 4 else ('H011', 'ASSM')
    key = f'AV{i:02X}'
    action = '可用'
    old = ''
    if i != 9:
        switch = f'AF{i:02X}'
        expected, old = spells[switch]['Neg3:1:3'].split(',')
        assert key == expected and old in units[hero]['uhab']
        assert f"UnitAddAbilityBJ( '{switch}'" in jass
        action = '取代' + title(old)
    else:
        assert "UnitAddAbilityBJ( 'AV09'" in jass
    equip = item_name(gear) + ('系列' if i == 3 else '')
    add(hero, key, title(parent), header=f'選擇巴奇利的祝福後，裝備{equip}時{action}。',
        train=i != 9, gear=gear, replaces=old)

rows = [r for group in catalog.values() for r in group]
for hero, values in catalog.items():
    ids = {v['id'] for v in values}
    assert set(units[hero]['uhab'].split(',')) <= ids, hero
    assert not ids.intersection(skip - {'AEme'}), hero
    assert all(v.get('replaces', v['id']) in ids for v in values), hero
    assert (hero == 'H001' or len(values) >= 5) and len(values) == len(ids)
assert len(catalog) == 37
if (base / 'job-paths.json').exists():
    paths = json.loads((base / 'job-paths.json').read_text('utf8'))
    assert set(catalog) == {path['id'] for path in paths}
assert all(row['icon'].lower().endswith('.blp') for row in rows)
assert all("'"+key+"'" in jass for key in ['A05L', 'AKG1', 'ARKG', 'AZG1', 'ARG1'])
assert {r['id'] for r in catalog['O008']} >= {'A079', 'A07A', 'A07B', 'ACs7'}
assert {r['id'] for r in catalog['OK01']}.isdisjoint({'A079', 'A07A', 'A07B', 'ACs7'})
assert all(not any(wrong in row['desc'] for wrong in ('初新者', '技能Lvt', 'TRIGSTR')) for row in rows)
print(len(jobs), 'jobs,', len(rows), 'rows,', len({r['id'] for r in rows}), 'skill IDs,',
      len({r['icon'] for r in rows}), 'icon paths')
print(Counter(r['group'] for r in rows))
(base / 'job-skills.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=2)+'\n', 'utf8')
