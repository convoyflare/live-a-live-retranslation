"""Optional "Story Only" variant: for players who follow English guides.
Only the STORY tables are patched with our retranslation; every other table (UI, skills, items, enemies, maps, speaker
names, tips, tutorials) stays stock official and must not go into the pak. So the story text uses the official English
for every name or term the player also sees in stock tables or guides.

overlay() -> {table: {key: English}}: changed story rows only, to lay over lal_tl.final().
  - terms(): (tables or None, Japanese regex, official form, our form) read from the stock name tables (NAME_TABLES,
    minus GENERIC), plus CURATED (terms not in the tables, or whose form differs in running text).
  - SWAP: (tables, Japanese regex, our text, official text), whole word, in this order; also in lower case and capitals.
    The swaps from the name tables run after SWAP, longest first.
  - HAND: loc/variant_story_only.json {table: {key: line}} wins over the swaps.
tools/check_story_only.py checks the result. Run this file directly to list every changed row (-q: counts only).
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lal_tl import EN, JA, LOC, final, rows, texts
STORY = ("00Chusei", "01Genshi", "02Sf", "03Kunfu", "04Seibu", "05Gendai", "06Mirai", "07Bakuma", "08Last", "Scenario_PC")
NAME_TABLES = ("SkillName", "ItemName", "EnemyName", "MapName", "AllyName", "SpeakerName", "ChapterName", "TipsTitle")
HAND_FILE = LOC / "variant_story_only.json"
CUR = "handled in CURATED"
# Name-table entries that are ordinary words or labels in running text, or whose official form is only a longer label
# around a name the line already has. Japanese -> reason. Read in every row where they occur.
GENERIC = {
    "｛hero03｝拳老師": "our form is already '<name=hero03> Shifu'",
    "｛hero03｝拳師範": "'master of the <name=hero03>' agrees with the label '<name=hero03> Master'",
    "｛hero04｝": "label 'The ... Kid'; our lines say '<name=hero04> Kid'",
    "クレイジーバンチ": "gang name; the label is a member of it", "クルセイダーズ": "gang name; the label is a member of it",
    "クルセイダー": "gang name; the label is a member of it", "シンデルマン": "name; the label only adds Doctor",
    "ヤマザキ": "name; the label only adds General (06 rows 643 and 840)", "雲龍": "name; the label only adds Priest (06 row 644)",
    "ディオ": "name Dio/O. Dio, or part of Odio", "ベヒーモス": "same name with an article", "ブリキ大王": "same name with an article",
    "レイチェル": "character name; the map label is the room", "カトゥー": "character name; the map label is the room",
    "ヒューイ": "character name; the map label is the room", "カーク": "character name; the map label is the room",
    "エアロック": "our line already says airlock; the map label adds the module", "ルクレチア城": "our form is already Lucrece Castle",
    "ガードマン": "ordinary word: guards", "ならず者": "ordinary word: ruffians", "営業マン": "ordinary word: salesman",
    "箱入り娘": "ordinary word inside a joke", "メニュー": "ordinary word: menu", "エルボー": "wrestling shout: Rolling Elbow",
    "ゲコゲコ": "a croak, not the skill", "屋根裏": "our line already says attic", "町の男": "ordinary words: the men in this town",
    "みんな": "ordinary word: everyone", "逃げる": "ordinary verb", "ンガ": "part of katakana words", "ンゴ": "part of katakana words",
    "ウホ": "part of katakana words, or a shout", "突き": "part of another word", "蹴り": "part of a technique name", "爆発": "ordinary word: explosion",
    "トキ": "part of katakana sentences (when)", "荒野": "04: the wilderness in general, not 01's Wild Lands",
    "公園": "ordinary word: parks", "雪山": "00: 'a snowy mountain called the Hero's Rest', not 08's Last Hero's Grave",
    "子供": "ordinary word: child", "伍長": "rank; our lines say Corporal Darthe, label Darthe", "野盗": "ordinary word: bandits",
    "少年": "ordinary word: boy", "主人": "ordinary word: husband, innkeeper", "小僧": "ordinary word", "子分": "ordinary word: men",
    "三人": "a number", "二人": "a number", "軍人": "ordinary word: soldier", "博士": "title: Doctor", "向き": "ordinary word",
    "密命": "ordinary words: secret mission", "虎": "the animal", "影": "ordinary word",
    "倉庫": CUR, "こんなモン": CUR, "カラクリ": CUR, "火炎ビン": CUR, "忍者": CUR, "岩": CUR, "魔王": CUR, "魔王山": CUR, "勇者の山": CUR,
    "五忍者": CUR, "大隠呼像": CUR, "サクセズ・タウン": CUR, "コールドスリープルーム": CUR, "リフレッシュルーム": CUR, "端末室": CUR, "コックピット": CUR,
    "木こり": CUR, "木こりの妻": CUR, "筑波研究所": CUR, "かすていら": "our line already says castella cake", "家老": CUR, "魔王オディオ": CUR, "妙子のヘソクリ": CUR, "寿商会": CUR}
# (tables, Japanese regex on the row without white space, official form that must be in the line, any case)
CURATED = [
    ("00Chusei 08Last", "魔王(?!山)", "Lord of Dark"), ("00Chusei 08Last", "魔王山", "Archon's Roost"), ("00Chusei", "勇者の山", "Hero's Rest"),
    ("00Chusei", "禁断の地", "Forbidden Lands"), ("00Chusei", "木こり", "woodsman"), ("00Chusei", "牢獄", "dungeon"), ("00Chusei", "こんなモン", "trifle"),
    ("00Chusei 08Last", "廃墟の[町城]", "Seat of the Betrayers"), ("00Chusei 08Last", "ルクレチアの森", "Hallowed Wood"),
    ("02Sf", "コールドスリープルーム", "cryogenic stasis room"), ("02Sf", "コールドスリープ|冷凍睡眠", "stasis"),
    ("02Sf", "リフレッシュルーム", "Recreation Room"), ("02Sf", "コンテナエリア|倉庫|貨物ブロック", "Cargo Hold"),
    ("02Sf", "医務室|治療室|チリョウシツ", "Medical Bay"), ("02Sf", "端末室|タンマツシツ", "Interface Room"), ("02Sf", "コックピット", "Bridge"),
    ("02Sf", "サギョウモジュール", "Duty Module"), ("02Sf", "イリョウ(モジュール|ブロック|エリア)", "Wellness Module"),
    ("02Sf", "セイカツヨウモジュールリフレッシュ|セイカツエリア", "Relaxation Module"), ("02Sf", "セイカツヨウモジュール(?!リフレッシュ)", "Private Quarters"),
    ("02Sf", "ワタナベ(シキ|式)", "Watanabe Hypercaster"), ("02Sf", "輸送船|ユソウセン", "Freighter"),
    ("02Sf", "異種生命体|イシュセイメイタイ", "xeno-biological specimen"), ("02Sf", "ゲームマシン", "Arcade Machine"), ("02Sf", "個室", "private quarters"),
    ("02Sf", "予備ユニット|ガイシャヨウヨビ", "Reserve"), ("02Sf", "床下に入り", "duct"),
    ("03Kunfu", "ウォンの町", "Wong Village"), ("03Kunfu", "下り町", "Village"), ("03Kunfu 08Last", "師匠", "Shifu|Shi... fu"), ("03Kunfu", "大岩", "boulder"),
    ("08Last", "岩", "boulder"), ("03Kunfu", "道場", "school"), ("03Kunfu", "門下生", "disciples"),
    ("04Seibu", "サクセズ・タウン", "called Success."), ("04Seibu", "火炎ビン", "bottled fire"), ("04Seibu", "宿をやって", "boarding house"),
    ("06Mirai", "ちびっこハウス", "Bright Sparks Orphanage"), ("06Mirai", "寿商会", "Timeless Wonders Antiques"), ("06Mirai", "古道具屋", "antique"),
    ("06Mirai", "筑波(の)?研究所", "Tsukuba Research Facility"), ("06Mirai", "大隠呼像", "Great Inko"), ("06Mirai", "陸軍総帥", "general"),
    ("06Mirai", "ヘソクリ", "secret stash"), ("06Mirai", "木琴をたたき", "play the xylophone"), ("06Mirai", "トイレにしゃがむ", "sit on the toilet"),
    ("06Mirai", "液体人間ロボットＷ１号", "LH Combat Unit W1"),
    ("07Bakuma 08Last", "炎魔忍軍", "Enma clan"), ("07Bakuma", "尾手忍軍", "Ode clan"), ("07Bakuma", "尾手藩|その藩主|藩のひとつ", "clan"),
    ("07Bakuma 08Last", "忍び(?!込)|抜け忍", "shinobi"), ("07Bakuma 08Last", "忍者", "shinobi"), ("07Bakuma", "五忍者", "Go-Nin-Ja"),
    ("07Bakuma", "お頭|頭目|ハヤテ様", "commander"), ("07Bakuma", "家老", "Minister"), ("07Bakuma", "本丸", "Residential Palace"),
    ("07Bakuma", "カラクリ人形", "puppet"), ("07Bakuma", "カラクリ(の数々|はぁ)", "contraptions"), ("07Bakuma", "見取り図", "Castle Map"),
    ("08Last", "ダンジョン", "Trial"), ("08Last", "鉄でできた…箱", "made of metal")]
CURATED = [(tuple(t.split()), j, o) for t, j, o in CURATED]
SWAP = [(tuple(t.split()), j, a, b) for t, j, a, b in [
    ("00Chusei", "", "Demon King's Mountain", "Archon's Roost"), ("00Chusei", "", "Hero's Mountain", "Hero's Rest"),
    ("00Chusei 08Last", "", "D-Demon King", "L-Lord of Dark"), ("00Chusei 08Last", "", "Demon King", "Lord of Dark"),
    ("00Chusei", "", "Forbidden Land", "Forbidden Lands"), ("00Chusei", "", "woodcutter", "woodsman"), ("00Chusei", "", "Joshua fruit", "Joshua tree seed"), ("00Chusei", "", "the prison", "the dungeon"),
    ("02Sf", "", "Refreshment Room", "Recreation Room"), ("02Sf", "", "Container Area", "Cargo Hold"), ("02Sf", "", "treatment room", "medical bay"),
    ("02Sf", "", "cold sleep", "cryogenic stasis"), ("02Sf", "", "Cold sleep", "Cryogenic stasis"), ("02Sf", "", "in the cockpit", "on the bridge"),
    ("02Sf", "", "cockpit block", "bridge"), ("02Sf", "", "cockpit", "bridge"), ("02Sf", "", "the computer terminal room", "the interface room"),
    ("02Sf", "", "terminal room", "interface room"), ("02Sf", "", "Watanabe-type Wave Station", "Watanabe Hypercaster"),
    ("02Sf", "リフレッシュ", "living module", "relaxation module"), ("02Sf", "モジュール", "living module", "private quarters"),
    ("02Sf", "", "work module", "duty module"), ("02Sf", "", "medical module", "wellness module"), ("02Sf", "", "transport ship", "transport freighter"),
    ("02Sf", "", "Transport Ship", "Transport Freighter"), ("02Sf", "", "alien life-form", "xeno-biological specimen"),
    ("02Sf", "", "Game Machine", "Arcade Machine"), ("02Sf", "", "Spare unit", "Reserve unit"), ("02Sf", "ヨビ", "SPARE", "RESERVE"),
    ("02Sf", "", "private rooms", "private quarters"),
    ("03Kunfu", "", "Wong Town", "Wong Village"), ("03Kunfu", "", "the Town and Market", "the Village and Market"),
    ("03Kunfu 08Last", "師匠", "M-Master", "Sh-Shifu"), ("03Kunfu 08Last", "師匠", "M... Master", "Sh... Shifu"),
    ("03Kunfu 08Last", "師匠", "Mas... ter", "Shi... fu"), ("03Kunfu 08Last", "師匠", "Masterrr", "Shifuuu"), ("03Kunfu 08Last", "師匠", "Master", "Shifu"),
    ("03Kunfu", "大岩", "rock", "boulder"), ("08Last", "岩", "rock", "boulder"), ("03Kunfu", "道場", "dojo", "school"), ("03Kunfu", "門下生", "pupils", "disciples"),
    ("04Seibu", "", "a Molotov cocktail", "bottled fire"), ("04Seibu", "", "One Molotov cocktail", "One bottle of fire"),
    ("04Seibu", "", "Molotov cocktail", "bottled fire"), ("04Seibu", "", "horse dung", "horse shit"),
    ("04Seibu", "", "Success Town", "Success"), ("04Seibu", "", "I run the inn", "I run the boarding house"),
    ("06Mirai", "", "Chibikko House", "Bright Sparks Orphanage"), ("06Mirai", "", "Tsukuba Research Center", "Tsukuba Research Facility"),
    ("06Mirai", "", "Tsukuba research center", "Tsukuba research facility"), ("06Mirai", "", "Great Inko Statue", "Great Inko"),
    ("06Mirai", "", "secret savings", "secret stash"), ("06Mirai", "古道具屋", "junk dealer", "antique dealer"),
    ("06Mirai", "木琴", "hit the xylophone", "play the xylophone"), ("06Mirai", "トイレ", "squat on the toilet", "sit on the toilet"),
    ("07Bakuma 08Last", "", "Enma ninja army", "Enma clan"), ("07Bakuma", "", "Ode ninja army", "Ode clan"), ("07Bakuma", "", "Chief Retainer", "Minister"),
    ("07Bakuma", "抜け忍", "ninja", "shinobi"), ("08Last", "忍び", "ninja", "shinobi"), ("07Bakuma", "ハヤテ様", "Chief Hayate", "Commander Hayate"),
    ("07Bakuma", "頭目", "chief", "commander"), ("07Bakuma", "お頭…", "Chief", "Commander"), ("07Bakuma", "藩", "domain", "clan"),
    ("07Bakuma", "藩", "domains", "clans"), ("07Bakuma", "カラクリ", "mechanisms", "contraptions"), ("07Bakuma", "", "mechanical doll", "mechanical puppet"),
    ("07Bakuma", "", "floor plan", "Castle Map"), ("07Bakuma", "", "the Honmaru, the inner castle", "the Residential Palace"),
    ("08Last", "", "Dungeon of", "Trial of"), ("08Last", "", "DUNGEON", "TRIAL"), ("08Last", "", "made of iron", "made of metal")]]
def flat(j): return re.sub(r"\s", "", j.replace("\\n", "").replace("\r", ""))
def terms():
    """[(tables or None, Japanese regex, official, ours or None)]: name-table entries with ours != official, then CURATED."""
    out, seen = [], set()
    for t in NAME_TABLES:
        e, f = texts(EN[t]), final(t)
        for k, j in rows(t):
            if t == "ItemName" and not k.endswith("Default"): continue
            o, x = f.get(k, ""), e.get(k, "")
            if j.startswith("//") or not o or not x.strip() or o == x or j in GENERIC or len(j) < 2: continue
            if t == "MapName" and "　" in j and (" ─ " not in o or " ─ " not in x): continue
            if (j, x) not in seen: seen.add((j, x)); out.append((None, re.compile(re.escape(flat(j))), x, o))
    return out + [(t, re.compile(j), o, None) for t, j, o in CURATED]
def sub(pat, rep, s):
    for a, b in dict.fromkeys(((pat, rep), (pat.lower(), rep.lower()), (pat.upper(), rep.upper()))):
        s = re.sub(r"(?<![A-Za-z'])" + re.escape(a) + r"(?![A-Za-z])", lambda m: b, s)
    return s
def hand(): return json.loads(HAND_FILE.read_text(encoding="utf-8")) if HAND_FILE.exists() else {}
def overlay():
    H, T, out = hand(), sorted((x for x in terms() if x[3]), key=lambda q: -len(q[3])), {}
    for t in STORY:
        f, R = final(t), rows(t); ok = {k for k, _ in R}
        for k in H.get(t, {}): assert k in f and k in ok, ("unknown key in HAND_FILE", t, k)
        for k, j in R:
            if k not in f: continue
            x = y = f[k]; jj = flat(j)
            for tt, r, a, b in SWAP:
                if t in tt and re.search(r, jj): y = sub(a, b, y)
            for _, r, off, ours in T:
                if r.search(jj): y = sub(ours, off, y)
            y = H.get(t, {}).get(k, y)
            if y != x: out.setdefault(t, {})[k] = y
    return out
if __name__ == "__main__":
    O, H = overlay(), hand()
    for t, m in O.items():
        F = final(t); h = sum(k in H.get(t, {}) for k in m); print(f"{t}: {len(m)} rows changed, {len(m) - h} by swap, {h} by hand")
        if "-q" not in sys.argv:
            for k, v in m.items(): print("  ", "HAND" if k in H.get(t, {}) else "    ", k[-14:], F[k].replace("\n", " / ")[:170], "=>", v.replace("\n", " / ")[:190])
