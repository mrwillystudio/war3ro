"""D02 party tables and the conditional seafood rate in war3map.j."""

import re


def enrich(regular, lines):
    """Update the 5 bonus rates, append 19 gated event drops, and return regular."""
    # Accept splitlines() as well as a one-based list used by JASS readers.
    source = list(lines)
    if "set udg_Dialog_B_String[0]" in source[35755]:
        source.insert(0, "")
    if "set udg_Dialog_B_String[0]" not in source[35756]:
        raise ValueError("Unexpected D02 line offsets")
    if any(row.get("event") for row in regular):
        raise ValueError("Pass unmodified regular drops to enrich() once")

    # These flags are mutually exclusive options in the story selector.
    # The periodic event triggers append data only after the first minute.
    for n, token in (
        (36438, '"CHRISTMAS"'), (36451, '"HALLOWEEN"'),
        (52818, "gg_trg_Party_Drop_Item_Christmas"),
        (52882, "gg_trg_Party_Drop_Item_Halloween"),
        (56880, "UNIT_TYPE_HERO) != true"),
        (56946, "UnitHasItemOfTypeBJ(udg_u_killing, udg_it_npcDropItemP"),
        (57058, "udg_i_npcDropRateP"), (57060, "udg_i_npcDropRate["),
    ):
        if token not in source[n]:
            raise ValueError(f"Unexpected D02 trigger at line {n}")

    bonus = {}
    for row in regular:
        n = row["line"]
        match = re.search(r"udg_it_npcDropItemP\[udg_a\] = '(.{4})'", source[n + 2])
        if not match:
            continue
        improved = int(source[n + 3].split("=")[1]) / 10
        if match[1] != "I06R" or row["item"] != "bfhr" or not improved > row["rate"]:
            raise ValueError(f"Unexpected D02 conditional drop at line {n}")
        bonus[row["monster"]] = improved
        row.update(
            requiredItem=match[1], bonusRate=improved,
            conditionNote=f'擊殺單位帶著生魚片刀時，人魚之心掉落率由 {row["rate"]:g}% 提高至 {improved:g}%。',
        )
    if bonus != {"n011": 30, "n015": 35, "n00G": 35, "nmyr": 40, "nlps": 50}:
        raise ValueError("Expected five D02 conditional Heart of Mermaid rates")

    notes = {
        "umtw": "聖誕波利在第 1 分鐘出現。",
        "uabo": "邪惡雪人在第 5、30 分鐘分批出現。",
        "ndtp": "南瓜先生在第 5、30 分鐘分批出現，也可能從萬聖節驚喜箱出現。",
        "uplg": "第 50 分鐘起，擊破城鎮中的萬聖節驚喜箱有機會出現邪惡箱。此機率指擊殺邪惡箱後的掉落率。",
    }
    for event, name, count in (("Christmas", "聖誕", 9), ("Halloween", "萬聖", 10)):
        function = f"Trig_Party_Drop_Item_{event}_Actions"
        start = next(n for n, line in enumerate(source) if line.startswith(f"function {function} "))
        end = source.index("endfunction", start)
        monster = None
        records = []
        for n in range(start + 1, end):
            unit = re.search(r"udg_ut_npcDrop\[udg_a\] = '(.{4})'", source[n])
            if unit:
                monster = unit[1]
                continue
            item = re.search(r"udg_it_npcDropItem\[udg_a\] = '(.{4})'", source[n])
            if not item:
                continue
            # The Halloween table copies the previous unit for subsequent rows.
            # Nklj is an MVP hero. L56880 rejects it before this table is read.
            if monster == "Nklj":
                continue
            expression = source[n + 1].split("=")[1].strip()
            if not expression.isdigit() or "udg_i_npcDropRate[udg_a]" not in source[n + 1]:
                raise ValueError(f"Unexpected party rate at line {n + 1}")
            records.append({
                "id": f"d02-event-{n}", "line": n, "function": function,
                "monster": monster, "item": item[1], "rate": int(expression) / 10,
                "rateExpression": expression, "rateVariable": False,
                "kind": f"{name}活動掉落", "group": f"{name}活動",
                "event": event.upper(), "conditional": True,
                "conditionNote": f"限開局「劇情事件」選擇「{name}」。" + notes[monster],
            })
        if len(records) != count:
            raise ValueError(f"Expected {count} {event} drops, got {len(records)}")
        regular.extend(records)
    return regular
