"""
Complete Collection 데이터팩 생성기

마인크래프트 서버 jar 에서 아이템/엔티티/발전과제 목록을 직접 뽑아서
데이터팩(dist/Advancement+musium)을 만들어 줍니다.
새 버전이 나오면 새 server.jar 로 이 스크립트를 다시 돌리면 됩니다.

사용법:
    python build.py                       # tools/server/server.jar 사용
    python build.py --jar 경로/server.jar  # 다른 버전 jar 지정
"""
import argparse
import csv
import fnmatch
import glob
import json
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
NS = "museum"
PACK_NAME = "Complete Collection"
PACK_VERSION = "1.1.6"
TZ_HOURS = 9              # 한국 시간 (UTC+9)
DAY_START = 6             # 당일 플레이타임이 새로 시작하는 시각
HOVER_MAX = 20            # 접속 안내에 마우스를 올렸을 때 보여줄 이름 수

# 트리거 값 (scoreboard trigger "museum")
T_MENU = 1
T_DETAIL_MENU = 2
T_SETTINGS = 9000
T_SEARCH = 8
T_CHO = 10000000          # 초성 검색: T_CHO + 상태(초성 코드 5자리, 20진법)
CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
CHO_W = [160000, 8000, 400, 20, 1]
T_PLAYTIME = 3
T_LOG = 5000              # 달성 기록: 5000번대 전체, 6000 발전과제, 7000 아이템, 8000 몹 (+쪽 번호)
LOG_CATS = [("", "전체"), ("a", "발전과제"), ("i", "아이템"), ("m", "몹")]
PAGE_LOG = 30
T_CLOSE = 9
SEARCH_MAX = 50
T_ADV = 1000
T_ITEM = 2000
T_MOB = 3000
T_DETAIL = 4000

PAGE_ADV = 20
PAGE_ITEM = 30
PAGE_MOB = 30

TAB_ORDER = ["story", "nether", "end", "adventure", "husbandry"]

# 번역 키가 없는 변종 이름 (고양이/늑대/개구리)
VARIANT_KO = {
    "all_black": "까만 고양이 (온몸이 검정 · 마녀의 집)", "black": "검은 늑대", "british_shorthair": "브리티시 쇼트헤어",
    "calico": "칼리코", "jellie": "젤리", "persian": "페르시안", "ragdoll": "랙돌",
    "red": "붉은 고양이", "siamese": "샴", "tabby": "태비", "white": "흰 고양이",
    "ashen": "잿빛 늑대", "chestnut": "밤색 늑대", "pale": "창백한 늑대", "rusty": "녹슨 늑대",
    "snowy": "눈 늑대", "spotted": "얼룩 늑대", "striped": "줄무늬 늑대", "woods": "숲 늑대",
    "cold": "추운 지역 개구리(초록)", "temperate": "온대 개구리(주황)", "warm": "따뜻한 지역 개구리(흰색)",
}


def snbt(obj):
    """JSON 은 SNBT 로도 유효하므로 그대로 사용 (한 줄)."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def short(rid):
    return rid.split(":", 1)[1] if rid.startswith("minecraft:") else rid


def load_patterns(path):
    pats = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if line:
                pats.append(short(line))
    return pats


def excluded(rid, pats):
    s = short(rid)
    return any(fnmatch.fnmatchcase(s, p) for p in pats)


# ---------------------------------------------------------------- extraction
def download_server(version):
    """모장 공식 서버(piston-meta)에서 해당 버전 server.jar 를 받아 SHA1 검증."""
    import hashlib
    import urllib.request
    man = json.load(urllib.request.urlopen("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))
    if version == "latest":
        version = man["latest"]["release"]
    v = next((x for x in man["versions"] if x["id"] == version), None)
    if v is None:
        sys.exit(f"버전을 찾을 수 없습니다: {version}")
    vj = json.load(urllib.request.urlopen(v["url"]))
    s = vj["downloads"]["server"]
    dst = os.path.join(ROOT, "tools", "server", version, "server.jar")

    def sha1(p):
        return hashlib.sha1(open(p, "rb").read()).hexdigest()
    if not (os.path.exists(dst) and sha1(dst) == s["sha1"]):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        print(f"[0/3] {version} server.jar 다운로드 중 ({s['size'] // 1048576}MB) ...")
        urllib.request.urlretrieve(s["url"], dst)
        if sha1(dst) != s["sha1"]:
            os.remove(dst)
            sys.exit("다운로드한 파일의 SHA1 이 맞지 않습니다. 다시 시도하세요.")
    need = vj.get("javaVersion", {}).get("majorVersion")
    print(f"      {version}: Java {need} 이상 필요")
    return dst


def find_java():
    cands = glob.glob(os.path.join(ROOT, "tools", "jre", "*", "bin", "java.exe")) + \
        glob.glob(os.path.join(ROOT, "tools", "jre", "*", "bin", "java"))
    return cands[0] if cands else "java"


def load_ko(ver_id):
    """한국어 이름(ko_kr.json)을 찾는다: 런처/CurseForge 에셋 폴더 → 없으면 모장 공식 서버에서 받기."""
    import urllib.request
    roots = [os.path.join(os.environ.get("APPDATA", ""), ".minecraft"),
             "D:/curseforge/minecraft/Install", "C:/curseforge/minecraft/Install",
             os.path.join(os.environ.get("USERPROFILE", ""), "curseforge", "minecraft", "Install")]
    asset_id = None
    for r in roots:
        vj = os.path.join(r, "versions", ver_id, ver_id + ".json")
        if os.path.exists(vj):
            asset_id = json.load(open(vj, encoding="utf-8")).get("assetIndex", {}).get("id")
            if asset_id:
                break
    if asset_id:
        for r in roots:
            ip = os.path.join(r, "assets", "indexes", asset_id + ".json")
            if os.path.exists(ip):
                h = json.load(open(ip, encoding="utf-8"))["objects"].get("minecraft/lang/ko_kr.json", {}).get("hash")
                op = os.path.join(r, "assets", "objects", h[:2], h) if h else ""
                if h and os.path.exists(op):
                    return json.load(open(op, encoding="utf-8"))
    cache = os.path.join(ROOT, "tools", "cache", ver_id, "ko_kr.json")
    if os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))
    try:
        man = json.load(urllib.request.urlopen("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"))
        v = next(x for x in man["versions"] if x["id"] == ver_id)
        vj = json.load(urllib.request.urlopen(v["url"]))
        idx = json.load(urllib.request.urlopen(vj["assetIndex"]["url"]))
        h = idx["objects"]["minecraft/lang/ko_kr.json"]["hash"]
        data = urllib.request.urlopen(f"https://resources.download.minecraft.net/{h[:2]}/{h}").read()
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        open(cache, "wb").write(data)
        return json.loads(data.decode("utf-8"))
    except Exception as e:  # 인터넷이 없으면 영어 검색만
        print(f"      ! 한국어 이름을 찾지 못해 영어로만 검색됩니다 ({e})")
        return {}


def extract(jar, java):
    with zipfile.ZipFile(jar) as z:
        ver = json.loads(z.read("version.json"))
    cache = os.path.join(ROOT, "tools", "cache", ver["id"])
    out = os.path.join(cache, "out")
    if not os.path.exists(os.path.join(out, "reports", "registries.json")):
        os.makedirs(cache, exist_ok=True)
        print(f"[1/3] 데이터 생성기 실행 중 ({ver['id']}) ...")
        subprocess.run([java, "-DbundlerMainClass=net.minecraft.data.Main", "-jar", os.path.abspath(jar),
                        "--reports", "--server", "--output", "out"], cwd=cache, check=True,
                       stdout=subprocess.DEVNULL)
    inner = glob.glob(os.path.join(cache, "versions", "*", "server-*.jar"))[0]
    with zipfile.ZipFile(inner) as z:
        lang = json.loads(z.read("assets/minecraft/lang/en_us.json"))
    return ver, out, lang


# ---------------------------------------------------------------- data model
def build_model(ver, out, lang):
    reg = json.load(open(os.path.join(out, "reports", "registries.json"), encoding="utf-8"))
    ex_items = load_patterns(os.path.join(HERE, "config", "exclude_items.txt"))
    ex_ents = load_patterns(os.path.join(HERE, "config", "exclude_entities.txt"))

    def item_key(rid):
        s = short(rid)
        for k in (f"item.minecraft.{s}", f"block.minecraft.{s}"):
            if k in lang:
                return k
        return f"item.minecraft.{s}"

    item_entries = reg["minecraft:item"]["entries"]
    all_items = sorted(item_entries, key=lambda k: item_entries[k]["protocol_id"])
    items = []
    for rid in all_items:
        if excluded(rid, ex_items):
            continue
        items.append({"n": len(items) + 1, "id": rid, "k": item_key(rid), "k0": item_key(rid), "p": "", "en": lang.get(item_key(rid), short(rid))})

    ent_entries = reg["minecraft:entity_type"]["entries"]
    item_set = set(all_items)
    mobs = []
    for rid in sorted(ent_entries, key=lambda k: ent_entries[k]["protocol_id"]):
        if excluded(rid, ex_ents):
            continue
        s = short(rid)
        icon = next((c for c in (f"minecraft:{s}_spawn_egg", rid) if c in item_set), "minecraft:name_tag")
        k = f"entity.minecraft.{s}"
        mobs.append({"n": len(mobs) + 1, "id": rid, "k": k, "icon": icon, "en": lang.get(k, s)})

    # 발전과제
    adv_dir = os.path.join(out, "data", "minecraft", "advancement")
    raw = {}
    for f in glob.glob(os.path.join(adv_dir, "**", "*.json"), recursive=True):
        rel = os.path.relpath(f, adv_dir).replace(os.sep, "/")[:-5]
        if rel.startswith("recipes/"):
            continue
        d = json.load(open(f, encoding="utf-8"))
        if "display" not in d:
            continue
        raw["minecraft:" + rel] = d
    children = {}
    for rid, d in raw.items():
        children.setdefault(d.get("parent"), []).append(rid)
    order = []

    def walk(rid):
        order.append(rid)
        for c in sorted(children.get(rid, [])):
            walk(c)
    roots = [r for r, d in raw.items() if d.get("parent") not in raw]
    roots.sort(key=lambda r: (TAB_ORDER.index(short(r).split("/")[0]) if short(r).split("/")[0] in TAB_ORDER else 99, r))
    for r in roots:
        walk(r)

    tab_title = {}
    for r in roots:
        tab_title[short(r).split("/")[0]] = raw[r]["display"]["title"]

    advs = []
    for rid in order:
        d = raw[rid]
        crits = list(d["criteria"].keys())
        reqs = d.get("requirements") or [[c] for c in crits]
        all_and = len(reqs) > 1 and all(len(g) == 1 for g in reqs)
        advs.append({
            "id": rid, "tab": short(rid).split("/")[0], "display": d["display"],
            "criteria": crits, "reqs": reqs, "triggers": {c: v["trigger"] for c, v in d["criteria"].items()},
            "detail": all_and and len(reqs) >= 3,
            "sync_criteria": len(reqs) > 1,
        })
    return {"ver": ver, "items": items, "mobs": mobs, "advs": advs, "tab_title": tab_title, "lang": lang}


def disambiguate(m):
    """게임에서 이름이 똑같은 아이템(음반, 대장장이 형판, 현수막 무늬, 벽돌류)을 구분한다.
    k = 구분되는 이름의 번역 키, p = 이름 앞에 붙일 말, k0 = 원래 이름의 번역 키"""
    lang, ko = m["lang"], m["ko"]
    for x in m["items"]:
        s = short(x["id"])
        if s.startswith("music_disc_"):
            cands, p = [f"jukebox_song.minecraft.{s[11:]}", x["k0"] + ".desc"], "음반: "
        elif s.endswith("_smithing_template"):
            cands, p = [x["k0"] + ".new"], "대장장이 형판: "
        elif s.endswith("_banner_pattern"):
            cands, p = [x["k0"] + ".new"], ""
        else:
            continue
        k = next((c for c in cands if c in lang), None)
        if k:
            x["k"], x["p"], x["en"] = k, p, lang[k]
    same = {}
    for x in m["items"]:
        same.setdefault((x["p"], ko.get(x["k"], x["en"])), []).append(x)
    for g in same.values():
        if len(g) > 1:
            for x in g:
                x["p"] = "(블록) " if x["k0"].startswith("block.") else "(아이템) "
    left = {}
    for x in m["items"]:
        left.setdefault((x["p"], ko.get(x["k"], x["en"])), []).append(short(x["id"]))
    for name, ids in left.items():
        if len(ids) > 1:
            print(f"      ! 이름이 같은 아이템이 남아 있습니다: {name} {ids}")


def adv_pred(adv_id, crit):
    """26.x 형식: 조건 종류는 "type", 엔티티 조건은 "minecraft:type_specific/player" 컴포넌트."""
    return {"type": "minecraft:entity_properties", "entity": "this",
            "predicate": {"minecraft:type_specific/player": {"advancements": {adv_id: {crit: True}}}}}


def criterion_label(adv, crit, lang):
    trig = adv["triggers"][crit]
    name = crit.split(":", 1)[1] if ":" in crit else crit
    ns = crit.split(":", 1)[0] if ":" in crit else "minecraft"
    cands = []
    if trig == "minecraft:location":
        cands = [f"biome.{ns}.{name}"]
    elif trig == "minecraft:consume_item":
        cands = [f"item.{ns}.{name}", f"block.{ns}.{name}"]
    elif trig in ("minecraft:bred_animals", "minecraft:player_killed_entity"):
        cands = [f"entity.{ns}.{name}"]
    elif trig == "minecraft:recipe_crafted" and "armor_trim" in crit:
        p = crit.split(":")[-1].split("_armor_trim")[0]
        cands = [f"trim_pattern.minecraft.{p}"]
    fallback = VARIANT_KO.get(name, name)
    # "black" 은 고양이와 늑대에 모두 있다. 고양이 쪽은 온몸이 까만 all_black 이 아니라 턱시도 고양이.
    if name == "black" and adv["id"].endswith("/complete_catalogue"):
        fallback = "턱시도 고양이 (검은 몸 · 흰 가슴 · 마을)"
    for k in cands:
        if k in lang:
            return {"translate": k, "fallback": fallback}
    return {"text": fallback}


# ---------------------------------------------------------------- writers
class Pack:
    def __init__(self, root):
        self.root = root
        self.files = {}

    def fn(self, path, lines):
        if isinstance(lines, str):
            lines = lines.strip("\n").split("\n")
        self.files[f"data/{NS}/function/{path}.mcfunction"] = "\n".join(lines) + "\n"

    def json(self, path, obj):
        self.files[path] = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

    def write(self):
        if os.path.exists(self.root):
            shutil.rmtree(self.root)
        for p, c in self.files.items():
            full = os.path.join(self.root, p)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8", newline="\n") as f:
                f.write(c)


def btn(label, value, tooltip=None):
    b = {"label": label, "action": {"type": "run_command", "command": f"/trigger {NS} set {value}"}}
    if tooltip:
        b["tooltip"] = tooltip
    return b


def cmd_btn(label, command, tooltip=None):
    b = {"label": label, "action": {"type": "run_command", "command": command}}
    if tooltip:
        b["tooltip"] = tooltip
    return b


PREFIX = [{"text": "[박물관] ", "color": "gold"}]


def msg(*parts):
    return snbt(PREFIX + list(parts))


def close_btn(key="gui.done"):
    """창은 버튼을 눌러도 스스로 닫히지 않으므로, 닫기 버튼은 서버에 요청 → 서버가 dialog clear 로 닫는다."""
    return {"label": {"translate": key}, "action": {"type": "run_command", "command": f"/trigger {NS} set {T_CLOSE}"}}


def nav_links():
    def link(label, value, color="aqua"):
        return {"text": label, "color": color, "underlined": True,
                "click_event": {"action": "run_command", "command": f"/trigger {NS} set {value}"}}
    return [link("메뉴", T_MENU), {"text": "   "}, link("이름 검색", T_CHO), {"text": "   "}, link("닫기", T_CLOSE, "gray")]


def generate(m, pack):
    ver = m["ver"]
    items, mobs, advs, lang = m["items"], m["mobs"], m["advs"], m["lang"]
    detail_advs = [a for a in advs if a["detail"]]
    # 26.4.1 같은 수정 버전은 26.4 와 데이터 형식이 같으므로 '26.4.x' 로 표시
    mc = ".".join(ver["id"].split(".")[:2]) + ".x" if ver["id"].count(".") == 2 else ver["id"]
    data_major = ver["pack_version"]["data_major"]
    data_minor = ver["pack_version"]["data_minor"]

    # ---------------- pack.mcmeta
    pack.json("pack.mcmeta", {"pack": {
        "description": [{"text": "Complete Collection ", "color": "gold"},
                        {"text": f"v{PACK_VERSION} · MC {mc}", "color": "gray"}],
        "min_format": [data_major, data_minor],
        "max_format": data_major,
    }})

    # ---------------- tags
    pack.json("data/minecraft/tags/function/load.json", {"values": [f"{NS}:load"]})
    pack.json("data/minecraft/tags/function/tick.json", {"values": [f"{NS}:tick"]})
    pack.json(f"data/{NS}/tags/entity_type/frames.json", {"values": ["minecraft:item_frame", "minecraft:glow_item_frame"]})
    pack.json(f"data/{NS}/tags/entity_type/mobs.json", {"values": [x["id"] for x in mobs]})
    pack.json("data/minecraft/tags/dialog/quick_actions.json", {"values": [f"{NS}:menu"]})
    pack.json("data/minecraft/tags/dialog/pause_screen_additions.json", {"values": [f"{NS}:menu"]})

    # ---------------- static dialogs
    pack.json(f"data/{NS}/dialog/menu.json", {
        "type": "minecraft:multi_action",
        "title": {"text": "Complete Collection", "color": "gold"},
        "external_title": {"text": "Complete Collection"},
        "body": {"type": "minecraft:plain_message",
                 "contents": {"text": "보고 싶은 항목을 고르세요. (채팅에 /trigger museum 을 입력해도 열립니다)", "color": "gray"},
                 "width": 300},
        "actions": [btn("진행 현황", T_MENU), btn("세부 진행도", T_DETAIL_MENU),
                    btn("남은 발전과제", T_ADV + 1), btn("남은 아이템", T_ITEM + 1),
                    btn("남은 몹", T_MOB + 1), btn("이름 검색", T_CHO),
                    btn("달성 기록", T_LOG + 1), btn("플레이타임", T_PLAYTIME),
                    btn("설정 (관리자)", T_SETTINGS)],
        "columns": 2,
        "exit_action": close_btn("gui.back"),
    })
    # 이 아래 창들은 dialog 레지스트리(월드 입장 때만 로딩)에 의존하지 않도록 함수 안의 인라인 창으로 만든다.
    # /reload 로 데이터팩을 넣거나 갱신해도 바로 동작하게 하기 위함.
    pack.fn("ui/detail_menu", "dialog show @s " + snbt({
        "type": "minecraft:multi_action",
        "title": {"text": "발전과제 세부 진행도", "color": "gold"},
        "body": {"type": "minecraft:plain_message",
                 "contents": {"text": "여러 조건을 모두 채워야 하는 발전과제입니다. 남은 조건을 확인할 과제를 고르세요.", "color": "gray"},
                 "width": 300},
        "actions": [btn(a["display"]["title"], T_DETAIL + i + 1) for i, a in enumerate(detail_advs)] + [btn("메뉴로", T_MENU)],
        "columns": 2,
        "exit_action": close_btn("gui.back"),
    }))
    for kind, title, body, fn in [
        ("items", "아이템 기록 재검사",
         "아이템 기록을 지우고, 지금 불러와진(로딩된) 청크의 아이템 액자를 다시 검사합니다. 멀리 있어 로딩되지 않은 액자는 빠지니 박물관 안에서 실행하세요.",
         "rescan_items"),
        ("mobs", "몹 기록 재검사",
         "몹 기록을 지우고, 지금 전시 구역 안에 있는 몹을 다시 검사합니다. 박물관 근처에서 실행하세요.",
         "rescan_mobs"),
    ]:
        pack.fn(f"admin/confirm_rescan_{kind}", "dialog show @s " + snbt({
            "type": "minecraft:confirmation",
            "title": {"text": title, "color": "red"},
            "body": {"type": "minecraft:plain_message", "contents": body, "width": 300},
            "yes": cmd_btn("재검사", f"/function {NS}:admin/{fn}"),
            "no": btn("취소", T_SETTINGS),
        }))

    # ESC 메뉴 창은 월드 시작 때만 등록된다. 등록 안 됐으면 이 함수가 로딩에 실패해 태그가 비고, load 가 안내를 띄운다.
    pack.fn("menu_probe", [f"execute if entity @s[tag={NS}.never] run dialog show @s {NS}:menu", "return 1"])
    pack.json(f"data/{NS}/tags/function/menu_probe.json", {"values": [{"id": f"{NS}:menu_probe", "required": False}]})

    # ---------------- load / tick / slow
    pack.fn("load", f"""
scoreboard objectives add {NS} trigger "박물관 메뉴"
scoreboard objectives add {NS}.stat dummy
scoreboard objectives add {NS}.adv dummy
scoreboard objectives add {NS}.cfg dummy
scoreboard objectives add {NS}.tmp dummy
scoreboard objectives add {NS}.r dummy
scoreboard objectives add {NS}.dx dummy
scoreboard objectives add {NS}.dy dummy
scoreboard objectives add {NS}.dz dummy
scoreboard objectives add {NS}.pt minecraft.custom:minecraft.play_time "플레이타임"
scoreboard objectives add {NS}.pth dummy
scoreboard objectives add {NS}.ptm dummy
scoreboard objectives add {NS}.got dummy
scoreboard objectives add {NS}.left minecraft.custom:minecraft.leave_game
scoreboard objectives add {NS}.li dummy
scoreboard objectives add {NS}.lm dummy
scoreboard objectives add {NS}.ses dummy
scoreboard objectives add {NS}.pid dummy
scoreboard objectives add {NS}.pb dummy
scoreboard objectives add {NS}.day dummy
scoreboard players add #session {NS}.stat 1
scoreboard players operation @a {NS}.ses = #session {NS}.stat
execute unless score #shared {NS}.cfg matches 0..1 run scoreboard players set #shared {NS}.cfg 0
execute unless score #need_name {NS}.cfg matches 0..1 run scoreboard players set #need_name {NS}.cfg 0
execute unless score #announce {NS}.cfg matches 0..1 run scoreboard players set #announce {NS}.cfg 1
scoreboard players set #c100 {NS}.stat 100
scoreboard players set #c10 {NS}.stat 10
scoreboard players set #c2 {NS}.stat 2
scoreboard players set #cm1 {NS}.stat -1
scoreboard players set #c60 {NS}.stat 60
scoreboard players set #c1200 {NS}.stat 1200
scoreboard players set #c3600 {NS}.stat 3600
scoreboard players set #c24000 {NS}.stat 24000
scoreboard players set #c72000 {NS}.stat 72000
scoreboard players set #c86400 {NS}.stat 86400
execute unless score #show_areas {NS}.cfg matches 0..1 run scoreboard players set #show_areas {NS}.cfg 0
execute unless score #pt_tab {NS}.cfg matches 0..1 run scoreboard players set #pt_tab {NS}.cfg 1
function {NS}:gen/init_data
function {NS}:gen/clock_table
function {NS}:gen/search_index
function {NS}:gen/recount_items
function {NS}:gen/recount_mobs
stopwatch create {NS}:play
stopwatch create {NS}:clock
function {NS}:clock/load
execute unless score #logv {NS}.stat matches 2.. run function {NS}:log/ev_migrate
execute unless data storage {NS}:log started run function {NS}:log/first_install
execute if score #pt_tab {NS}.cfg matches 1 run scoreboard objectives setdisplay list {NS}.pt
schedule function {NS}:slow 20t replace
schedule function {NS}:draw 10t replace
scoreboard players set #menu_ok {NS}.tmp 0
execute store success score #menu_ok {NS}.tmp run function #{NS}:menu_probe
execute if score #menu_ok {NS}.tmp matches 0 run tellraw @a {msg({"text": "ESC 메뉴 버튼은 월드(서버)를 껐다 켜야 생깁니다. 다른 플레이어는 그 뒤 다시 접속하세요. (/trigger museum 은 지금도 됩니다)", "color": "yellow"})}
tellraw @a [{{"text":"[Complete Collection] ","color":"gold"}},{{"text":"v{PACK_VERSION} (MC {mc}) 로드됨 · ","color":"gray"}},{{"text":"/trigger museum","color":"yellow","click_event":{{"action":"suggest_command","command":"/trigger museum"}},"hover_event":{{"action":"show_text","value":"클릭하면 채팅창에 입력됩니다"}}}},{{"text":" 으로 메뉴 열기","color":"gray"}}]
""")

    pack.fn("tick", f"""
scoreboard players enable @a {NS}
execute as @a[scores={{{NS}=1..}}] run function {NS}:ui/trigger
execute as @a[scores={{{NS}=..-1}}] run scoreboard players set @s {NS} 0
execute as @a[scores={{{NS}.left=1..}}] run function {NS}:join/mark
execute as @a[tag=!{NS}.known] run function {NS}:join/mark
execute as @a unless score @s {NS}.ses = #session {NS}.stat run function {NS}:join/mark
execute as @e[type=#{NS}:frames,tag=!{NS}.placed] run function {NS}:items/watch
""")

    pack.fn("slow", f"""
schedule function {NS}:slow 20t replace
function {NS}:clock/tick
execute as @a[tag={NS}.joined] at @s run function {NS}:clock/read
execute as @a[tag=!{NS}.reg] at @s run function {NS}:clock/read
execute if score #ckF {NS}.stat matches 1 run function {NS}:clock/day
execute as @e[type=minecraft:marker,tag={NS}.area,tag=!{NS}.box] at @s run function {NS}:admin/area_migrate
execute as @e[type=minecraft:marker,tag={NS}.box] at @s run function {NS}:mobs/scan_area
execute as @e[type=#{NS}:frames,tag={NS}.placed] unless items entity @s contents * run function {NS}:items/frame_empty
function {NS}:gen/log_adv
execute as @a run function {NS}:pt/update
scoreboard players set @a {NS}.got 0
data remove storage {NS}:tmp got
execute if score #shared {NS}.cfg matches 1 run function {NS}:adv/sync
execute as @a[tag={NS}.joined] run function {NS}:join/summary
scoreboard players operation @a {NS}.li = #qi {NS}.stat
scoreboard players operation @a {NS}.lm = #qm {NS}.stat
""")
    # ---------------- 접속 안내: 지난 접속 이후 새로 생긴 것 + 현재 진행률
    # 나간 기록(leave_game)이 있거나, 월드가 새로 켜진 뒤 처음 보는 사람(튕긴 경우 포함)이면 접속으로 본다
    pack.fn("join/mark", f"""
scoreboard players reset @s {NS}.left
scoreboard players operation @s {NS}.ses = #session {NS}.stat
execute unless score @s {NS}.pid matches 1.. run function {NS}:join/new_pid
tag @s add {NS}.joined
""")
    pack.fn("join/new_pid", f"""
scoreboard players add #pid {NS}.stat 1
scoreboard players operation @s {NS}.pid = #pid {NS}.stat
""")
    pack.fn("join/summary", [
        f"tag @s remove {NS}.joined",
        f"function {NS}:gen/adv_count",
        f"data modify storage {NS}:tmp j set value {{}}",
        *[l for k, num, tot in (("a", f"@s {NS}.adv", f"#adv_total {NS}.stat"), ("i", f"#items {NS}.stat", f"#items_total {NS}.stat"),
                                ("m", f"#mobs {NS}.stat", f"#mobs_total {NS}.stat")) for l in (
            f"execute store result storage {NS}:tmp j.{k} int 1 run scoreboard players get {num}",
            f"execute store result storage {NS}:tmp j.{k}t int 1 run scoreboard players get {tot}",
            f"scoreboard players operation #j {NS}.tmp = {num}",
            f"scoreboard players operation #j {NS}.tmp *= #c100 {NS}.stat",
            f"execute if score {tot} matches 1.. run scoreboard players operation #j {NS}.tmp /= {tot}",
            f"execute store result storage {NS}:tmp j.{k}p int 1 run scoreboard players get #j {NS}.tmp")],
        # 처음 접속한 사람은 비교할 기록이 없으니 '새로 생긴 것' 줄을 건너뛴다
        f"execute if entity @s[tag={NS}.known] if score @s {NS}.li matches 0.. run function {NS}:join/diff",
        f"tag @s add {NS}.known",
        f"function {NS}:join/progress with storage {NS}:tmp j",
    ])
    # 종류마다: 새로 생긴 것(순번 > 기준)을 모아 개수(d*)와 마우스를 올리면 뜨는 이름 목록(h*)을 만든다
    def gather(key, title, color, src, base):
        return [f"data modify storage {NS}:tmp ew set value []", *src, *base,
                f"scoreboard players set #cnt {NS}.tmp 0",
                f"data modify storage {NS}:tmp hv set value " + snbt([{"text": ""}, {"text": title, "color": color, "bold": True}]),
                f"function {NS}:join/collect",
                f"execute if score #cnt {NS}.tmp matches 0 run data modify storage {NS}:tmp hv append value " + snbt({"text": "\n없음", "color": "gray"}),
                f"scoreboard players operation #more {NS}.tmp = #cnt {NS}.tmp",
                f"scoreboard players remove #more {NS}.tmp {HOVER_MAX}",
                f"execute store result storage {NS}:tmp hm.n int 1 run scoreboard players get #more {NS}.tmp",
                f"execute if score #more {NS}.tmp matches 1.. run function {NS}:join/hover_more with storage {NS}:tmp hm",
                f"execute store result storage {NS}:tmp j.d{key} int 1 run scoreboard players get #cnt {NS}.tmp",
                f"scoreboard players operation #new {NS}.tmp += #cnt {NS}.tmp",
                f"data modify storage {NS}:tmp j.h{key} set from storage {NS}:tmp hv"]
    pack.fn("join/diff", [
        f"scoreboard players set #new {NS}.tmp 0",
        f"execute store result storage {NS}:tmp j.p int 1 run scoreboard players get @s {NS}.pid",
        *gather("a", "공유받은 발전과제", "yellow", [f"function {NS}:join/got_list with storage {NS}:tmp j"], [f"scoreboard players set #lo {NS}.tmp 0"]),
        *gather("i", "새로 전시한 아이템", "aqua", [f"data modify storage {NS}:tmp ew set from storage {NS}:log ev.i"],
                [f"scoreboard players operation #lo {NS}.tmp = @s {NS}.li"]),
        *gather("m", "새로 전시한 몹", "green", [f"data modify storage {NS}:tmp ew set from storage {NS}:log ev.m"],
                [f"scoreboard players operation #lo {NS}.tmp = @s {NS}.lm"]),
        f"execute if score #new {NS}.tmp matches 0 run return run tellraw @s "
        + msg({"text": "지난 접속 이후 새로 달성된 것은 없어요.", "color": "gray"}),
        f"function {NS}:join/diff_msg with storage {NS}:tmp j",
    ])
    pack.fn("join/got_list", f"$data modify storage {NS}:tmp ew set from storage {NS}:tmp got.p$(p)")
    pack.fn("join/collect", f"""
execute unless data storage {NS}:tmp ew[0] run return 0
execute store result score #q {NS}.tmp run data get storage {NS}:tmp ew[0].q
execute if score #q {NS}.tmp <= #lo {NS}.tmp run return 0
scoreboard players add #cnt {NS}.tmp 1
execute if score #cnt {NS}.tmp matches ..{HOVER_MAX} run function {NS}:join/hover_line with storage {NS}:tmp ew[0]
data remove storage {NS}:tmp ew[0]
function {NS}:join/collect
""")
    pack.fn("join/hover_line", [
        f"data modify storage {NS}:tmp hv append value " + snbt({"text": "\n"}),
        f'$data modify storage {NS}:tmp hv append value {{text:"$(l)",color:"gray"}}',
        f'$data modify storage {NS}:tmp hv append value {{translate:"$(k)",color:"white"}}',
    ])
    pack.fn("join/hover_more", f"$data modify storage {NS}:tmp hv append value "
            + snbt({"text": "\n… 외 $(n)개 (클릭: 달성 기록)", "color": "dark_gray"}))

    def count(label, key, color):
        c = snbt({"text": f"{label} +$(d{key})", "color": color, "underlined": True,
                  "hover_event": {"action": "show_text", "value": f"$(h{key})"},
                  "click_event": {"action": "run_command", "command": f"/trigger {NS} set {T_LOG + 1000 * 'xaim'.index(key) + 1}"}})
        return c.replace(f'"$(h{key})"', f"$(h{key})")
    dot = snbt({"text": " · ", "color": "dark_gray"})
    pack.fn("join/diff_msg", "$tellraw @s [" + ",".join([
        snbt(PREFIX)[1:-1], snbt({"text": "지난 접속 이후 새로 달성: ", "color": "gray"}),
        count("발전과제", "a", "yellow"), snbt({"text": " (공유)", "color": "dark_gray"}), dot,
        count("아이템", "i", "aqua"), dot, count("몹", "m", "green")]) + "]")
    pack.fn("join/progress", "$tellraw @s " + msg(
        {"text": "현재 진행률: ", "color": "gray"},
        {"text": "발전과제 $(a)/$(at) ($(ap)%)", "color": "yellow"}, {"text": " · ", "color": "dark_gray"},
        {"text": "아이템 $(i)/$(it) ($(ip)%)", "color": "aqua"}, {"text": " · ", "color": "dark_gray"},
        {"text": "몹 $(m)/$(mt) ($(mp)%)", "color": "green"},
        {"text": "   [메뉴]", "color": "gold", "underlined": True, "click_event": {"action": "run_command", "command": f"/trigger {NS} set {T_MENU}"}}))

    pack.fn("draw", f"""
schedule function {NS}:draw 10t replace
execute at @e[type=minecraft:marker,tag={NS}.p1] run particle minecraft:happy_villager ~0.5 ~0.5 ~0.5 0.25 0.25 0.25 0 4 force @a
execute if score #show_areas {NS}.cfg matches 1 as @e[type=minecraft:marker,tag={NS}.box] at @s run function {NS}:area/draw
""")
    pack.fn("area/draw", [
        *[l for a in "xyz" for l in (
            f"scoreboard players operation #s{a} {NS}.tmp = @s {NS}.d{a}",
            f"scoreboard players add #s{a} {NS}.tmp 1",
            f"execute store result storage {NS}:tmp dr.s{a} int 1 run scoreboard players get #s{a} {NS}.tmp")],
        f"function {NS}:area/draw_m with storage {NS}:tmp dr",
    ])
    edges = []
    for axis, cnt, offs in [("x", "sx", [("0", "0"), ("$(sy)", "0"), ("0", "$(sz)"), ("$(sy)", "$(sz)")]),
                            ("y", "sy", [("0", "0"), ("$(sx)", "0"), ("0", "$(sz)"), ("$(sx)", "$(sz)")]),
                            ("z", "sz", [("0", "0"), ("$(sx)", "0"), ("0", "$(sy)"), ("$(sx)", "$(sy)")])]:
        for o1, o2 in offs:
            pos = {"x": f"~ ~{o1} ~{o2}", "y": f"~{o1} ~ ~{o2}", "z": f"~{o1} ~{o2} ~"}[axis].replace("~0", "~")
            edges.append(f"$scoreboard players set #n {NS}.tmp $({cnt})")
            edges.append(("$" if "$(" in pos else "") + f"execute positioned {pos} run function {NS}:area/e{axis}")
    pack.fn("area/draw_m", edges)
    for axis, step in [("x", "~1 ~ ~"), ("y", "~ ~1 ~"), ("z", "~ ~ ~1")]:
        pack.fn(f"area/e{axis}", [
            "particle minecraft:dust{color:[1.0,0.72,0.0],scale:1.3} ~ ~ ~ 0 0 0 0 1 force @a",
            f"scoreboard players remove #n {NS}.tmp 1",
            f"execute if score #n {NS}.tmp matches 0.. positioned {step} run function {NS}:area/e{axis}",
        ])

    # ---------------- time log
    pack.fn("log/first_install", f"""
data modify storage {NS}:log started set value 1b
data modify storage {NS}:log pre set value 1b
function {NS}:gen/log_backfill
data remove storage {NS}:log pre
""")
    # 새로 전시된 것의 순번 목록 (museum:log ev.i / ev.m, 최근 것이 앞).
    # 플레이어의 li / lm = 마지막으로 접속해 있던 때의 순번 → 그보다 큰 순번이 '그 사람이 없는 동안 새로 생긴 것'
    pack.fn("log/event", [
        f'execute if data storage {NS}:tmp rec{{t:"a"}} run return 0',
        f'data modify storage {NS}:tmp rec.l set value ""',
        f'execute if data storage {NS}:tmp rec{{t:"i"}} run data modify storage {NS}:tmp rec.l set string storage {NS}:tmp rec.label 4',
        f'execute if data storage {NS}:tmp rec{{t:"m"}} run data modify storage {NS}:tmp rec.l set string storage {NS}:tmp rec.label 2',
        f"function {NS}:log/event_num with storage {NS}:tmp rec",
        f"function {NS}:log/event_put with storage {NS}:tmp rec",
    ])
    pack.fn("log/event_num", [
        f"$scoreboard players add #q$(t) {NS}.stat 1",
        f"$execute store result storage {NS}:tmp rec.q int 1 run scoreboard players get #q$(t) {NS}.stat",
    ])
    pack.fn("log/event_put", f'$data modify storage {NS}:log ev.$(t) insert 0 value {{q:$(q),id:"$(id)",l:"$(l)",k:"$(k)"}}')
    # 1.1.3 이하에서 올라왔거나 점수판이 지워진 경우: 달성 기록에 종류(t)를 붙이고 순번 목록을 만든다.
    # 예전의 li / lm 은 개수였으므로, 가장 최근 것의 순번을 현재 개수로 맞추면 그대로 이어서 비교된다.
    pack.fn("log/ev_migrate", f"""
execute store success score #evnew {NS}.tmp unless score #qi {NS}.stat matches 0..
execute if score #evnew {NS}.tmp matches 1 run function {NS}:log/ev_reset
data modify storage {NS}:tmp ml set value []
data modify storage {NS}:tmp mw set value []
data modify storage {NS}:tmp mw set from storage {NS}:log list
function {NS}:log/ev_migrate_step
data modify storage {NS}:log list set from storage {NS}:tmp ml
data remove storage {NS}:tmp mw
data remove storage {NS}:tmp ml
scoreboard players set #logv {NS}.stat 2
""")
    pack.fn("log/ev_reset", f"""
data modify storage {NS}:log ev set value {{i:[],m:[]}}
scoreboard players operation #qi {NS}.stat = #items {NS}.stat
scoreboard players operation #qm {NS}.stat = #mobs {NS}.stat
scoreboard players operation #mgi {NS}.tmp = #items {NS}.stat
scoreboard players operation #mgm {NS}.tmp = #mobs {NS}.stat
""")
    pack.fn("log/ev_migrate_step", f"""
execute unless data storage {NS}:tmp mw[0] run return 0
execute if data storage {NS}:tmp mw[0].type run function {NS}:log/ev_migrate_one
data remove storage {NS}:tmp mw[0]
function {NS}:log/ev_migrate_step
""")
    # (type 이 없는 것은 1.1.3 이 잘못 만든 빈 항목이라 버린다)
    pack.fn("log/ev_migrate_one", f"""
data modify storage {NS}:tmp mw[0].t set value "a"
data modify storage {NS}:tmp mc set string storage {NS}:tmp mw[0].description.contents[0].text 0 1
execute if data storage {NS}:tmp {{mc:"아"}} run data modify storage {NS}:tmp mw[0].t set value "i"
execute if data storage {NS}:tmp {{mc:"몹"}} run data modify storage {NS}:tmp mw[0].t set value "m"
data modify storage {NS}:tmp ml append from storage {NS}:tmp mw[0]
execute if score #evnew {NS}.tmp matches 1 run function {NS}:log/ev_migrate_ev
""")
    pack.fn("log/ev_migrate_ev", f"""
data modify storage {NS}:tmp ms set value {{l:"",k:"",id:""}}
data modify storage {NS}:tmp ms.id set from storage {NS}:tmp mw[0].item.id
data modify storage {NS}:tmp ms.k set from storage {NS}:tmp mw[0].description.contents[1].translate
execute if data storage {NS}:tmp {{mc:"아"}} run function {NS}:log/ev_migrate_i
execute if data storage {NS}:tmp {{mc:"몹"}} run function {NS}:log/ev_migrate_m
""")
    pack.fn("log/ev_migrate_i", f"""
execute store result storage {NS}:tmp ms.q int 1 run scoreboard players get #mgi {NS}.tmp
scoreboard players remove #mgi {NS}.tmp 1
function {NS}:log/ev_migrate_label with storage {NS}:tmp ms
data modify storage {NS}:log ev.i append from storage {NS}:tmp ms
""")
    pack.fn("log/ev_migrate_label", f'$function {NS}:log/ev_migrate_label2 with storage {NS}:data item_index."$(id)"')
    pack.fn("log/ev_migrate_label2", f'$data modify storage {NS}:tmp ms.l set value "#$(n)  $(p)"')
    pack.fn("log/ev_migrate_m", f"""
execute store result storage {NS}:tmp ms.q int 1 run scoreboard players get #mgm {NS}.tmp
scoreboard players remove #mgm {NS}.tmp 1
data modify storage {NS}:tmp ms.l set string storage {NS}:tmp mw[0].description.contents[0].text 2
data modify storage {NS}:log ev.m append from storage {NS}:tmp ms
""")
    pack.fn("log/record_with", [
        f'$execute if data storage {NS}:log map."$(t):$(id)" run return run data modify storage {NS}:log last set from storage {NS}:log map."$(t):$(id)".s',
        f'$data modify storage {NS}:tmp rec set value {{t:"$(t)",id:"$(id)",k:"$(k)",item:$(item),label:"$(label)"}}',
        f"function {NS}:log/stamp",
        f"function {NS}:log/write with storage {NS}:tmp rec",
        f"function {NS}:log/event",
    ])
    pack.fn("log/stamp", f"""
scoreboard players set #el {NS}.tmp 0
execute store result score #el {NS}.tmp run stopwatch query {NS}:play 1
scoreboard players operation #d {NS}.tmp = #el {NS}.tmp
scoreboard players operation #d {NS}.tmp /= #c86400 {NS}.stat
scoreboard players operation #h {NS}.tmp = #el {NS}.tmp
scoreboard players operation #h {NS}.tmp %= #c86400 {NS}.stat
scoreboard players operation #h {NS}.tmp /= #c3600 {NS}.stat
scoreboard players operation #m {NS}.tmp = #el {NS}.tmp
scoreboard players operation #m {NS}.tmp %= #c3600 {NS}.stat
scoreboard players operation #m {NS}.tmp /= #c60 {NS}.stat
execute store result storage {NS}:tmp rec.d int 1 run scoreboard players get #d {NS}.tmp
execute store result storage {NS}:tmp rec.h int 1 run scoreboard players get #h {NS}.tmp
execute store result storage {NS}:tmp rec.m int 1 run scoreboard players get #m {NS}.tmp
execute store result score #gd {NS}.tmp run time query gametime
scoreboard players operation #gd {NS}.tmp /= #c24000 {NS}.stat
scoreboard players add #gd {NS}.tmp 1
execute store result storage {NS}:tmp rec.gd int 1 run scoreboard players get #gd {NS}.tmp
function {NS}:log/stamp_fmt with storage {NS}:tmp rec
execute if data storage {NS}:log {{pre:1b}} run data modify storage {NS}:tmp rec.s set value "기록 시작 전"
data modify storage {NS}:tmp rec merge value {{dt:"",dw:""}}
execute if score #ckF {NS}.stat matches 1 unless data storage {NS}:log {{pre:1b}} run function {NS}:clock/stamp
""")
    pack.fn("log/stamp_fmt", f'$data modify storage {NS}:tmp rec.s set value "$(d)일 $(h)시간 $(m)분"')
    # t 는 창에서는 무시되고, 달성 기록을 종류별로 거를 때 쓴다
    log_entry = snbt({"t": "$(t)", "type": "minecraft:item", "item": "$(item)",
                      "description": {"contents": [{"text": "$(label)  ", "color": "gray"},
                                                   {"translate": "$(k)", "color": "white"},
                                                   {"text": "\n$(dw)⏱ $(s) · 게임 $(gd)일차", "color": "dark_aqua"}], "width": 300},
                      "show_tooltip": False}).replace('"item":"$(item)"', '"item":$(item)')
    pack.fn("log/write", [
        f'$data modify storage {NS}:log map."$(t):$(id)" set value {{s:"$(s)",gd:$(gd),dt:"$(dt)"}}',
        f"$data modify storage {NS}:log list insert 0 value {log_entry}",
        f"data modify storage {NS}:log last set from storage {NS}:tmp rec.s",
    ])

    # ---------------- 실제 시각
    # 정품 인증으로 접속하면 서버가 받는 프로필(textures)에 발급 시각(UTC)이 들어 있다. 이것을 플레이어 머리 아이템으로 꺼내 읽고,
    # 그 뒤로는 stopwatch(실제 시간)로 이어서 센다. 발급 시각은 항상 지금보다 과거이므로 여러 값 중 가장 늦은 것을 쓴다.
    #   #ckF  이번에 월드가 켜진 뒤 시각을 확인했는가 (0 이면 날짜·당일 기록을 쓰지 않는다)
    #   #ckT  지금 (UTC 초)    #ckT0 / #ckC0  기준 시각과 그때의 stopwatch    #ckD  오늘 번호 (DAY_START 시에 바뀜)
    import base64
    head = base64.b64encode(b'{\n  "timestamp" : ').decode()
    assert len(head) == 24 and "=" not in head
    pack.json(f"data/{NS}/loot_table/player_head.json", {"type": "minecraft:chest", "pools": [{"rolls": 1, "entries": [
        {"type": "minecraft:item", "name": "minecraft:player_head",
         "modifier": {"type": "minecraft:fill_player_head", "entity": "this"}}]}]})
    # 숫자 3개 = base64 4글자 → 표에서 찾는다
    pack.fn("gen/clock_table", [f"data modify storage {NS}:clk t set value "
                                + snbt({base64.b64encode(b"%03d" % i).decode(): i for i in range(1000)}),
                                f"data modify storage {NS}:clk p set value " + snbt(["%02d" % i for i in range(60)])])
    pack.fn("clock/load", f"""
execute unless entity @a run scoreboard players set #ckF {NS}.stat 0
execute store result score #ckC0 {NS}.stat run stopwatch query {NS}:clock 1
execute if score #ckT {NS}.stat matches 1.. run scoreboard players operation #ckT0 {NS}.stat = #ckT {NS}.stat
""")
    pack.fn("clock/tick", f"""
execute store result score #ckC {NS}.tmp run stopwatch query {NS}:clock 1
execute unless score #ckT0 {NS}.stat matches 1.. run return 0
scoreboard players operation #ckT {NS}.stat = #ckT0 {NS}.stat
scoreboard players operation #ckT {NS}.stat += #ckC {NS}.tmp
scoreboard players operation #ckT {NS}.stat -= #ckC0 {NS}.stat
""")
    hd = f"@e[type=minecraft:item_display,tag={NS}.head,limit=1]"
    prof = f'{hd} item.components."minecraft:profile"'
    tex = prof + '.properties[{name:"textures"}].value'
    pack.fn("clock/read", [
        f'summon minecraft:item_display ~ ~ ~ {{Tags:["{NS}.head"]}}',
        f"loot replace entity {hd} contents loot {NS}:player_head",
        f"data modify storage {NS}:tmp ck set value {{}}",
        f"data modify storage {NS}:tmp ck.n set from entity {prof}.name",
        *[f"data modify storage {NS}:tmp ck.{k} set string entity {tex} {i} {i + n}" for k, i, n in (("h", 0, 24), ("a", 24, 4), ("b", 28, 4), ("c", 32, 4))],
        f"kill @e[type=minecraft:item_display,tag={NS}.head]",
        f"execute if data storage {NS}:tmp ck.n run function {NS}:pt/register with storage {NS}:tmp ck",
        f'execute if data storage {NS}:tmp ck{{h:"{head}"}} run function {NS}:clock/decode with storage {NS}:tmp ck',
    ])
    pack.fn("clock/decode", [
        *[f'$execute unless data storage {NS}:clk t."$({k})" run return 0' for k in "abc"],
        *[f'$execute store result score #ck{k} {NS}.tmp run data get storage {NS}:clk t."$({k})" {mul}' for k, mul in (("a", 10000000), ("b", 10000), ("c", 10))],
        f"scoreboard players operation #cka {NS}.tmp += #ckb {NS}.tmp",
        f"scoreboard players operation #cka {NS}.tmp += #ckc {NS}.tmp",
        f"scoreboard players set #ckF {NS}.stat 1",
        f"execute if score #ckT {NS}.stat >= #cka {NS}.tmp run return 0",
        f"scoreboard players operation #ckT0 {NS}.stat = #cka {NS}.tmp",
        f"scoreboard players operation #ckC0 {NS}.stat = #ckC {NS}.tmp",
        f"scoreboard players operation #ckT {NS}.stat = #cka {NS}.tmp",
    ])
    pack.fn("clock/day", f"""
scoreboard players operation #ckD {NS}.stat = #ckT {NS}.stat
scoreboard players add #ckD {NS}.stat {(TZ_HOURS - DAY_START) * 3600}
scoreboard players operation #ckD {NS}.stat /= #c86400 {NS}.stat
execute as @a unless score @s {NS}.day = #ckD {NS}.stat run function {NS}:pt/new_day
scoreboard players operation #ckL {NS}.tmp = #ckT {NS}.stat
scoreboard players add #ckL {NS}.tmp {TZ_HOURS * 3600}
scoreboard players operation #ckL {NS}.tmp /= #c86400 {NS}.stat
execute unless score #ckL {NS}.tmp = #ckL {NS}.stat run function {NS}:clock/date
""")
    # 1970-01-01 부터의 날수(#ckL) → "2026-12-27" (2000-03-01 을 기준으로 하는 달력 계산, 2400년까지 유효)
    def calc(*steps):
        out = []
        for dst, op, arg in steps:
            if isinstance(arg, int):
                if op in "+-":
                    out.append(f"scoreboard players {'add' if op == '+' else 'remove'} #{dst} {NS}.tmp {arg}")
                    continue
                out.append(f"scoreboard players set #k {NS}.tmp {arg}")
                arg = "k"
            out.append(f"scoreboard players operation #{dst} {NS}.tmp {'=' if op == '=' else op + '='} #{arg} {NS}.tmp")
        return out
    pack.fn("clock/date", [
        f"scoreboard players operation #ckL {NS}.stat = #ckL {NS}.tmp",
        *calc(("e", "=", "ckL"), ("e", "-", 5 * 146097 - 719468),                                    # 기준일부터의 날수
              ("yy", "=", "e"), ("x", "=", "e"), ("x", "/", 1460), ("yy", "-", "x"), ("x", "=", "e"), ("x", "/", 36524), ("yy", "+", "x"),
              ("x", "=", "e"), ("x", "/", 146096), ("yy", "-", "x"), ("yy", "/", 365),                   # 햇수
              ("x", "=", "yy"), ("x", "*", 365), ("e", "-", "x"), ("x", "=", "yy"), ("x", "/", 4), ("e", "-", "x"),
              ("x", "=", "yy"), ("x", "/", 100), ("e", "+", "x"),                                        # 3월 1일부터의 날수
              ("mo", "=", "e"), ("mo", "*", 5), ("mo", "+", 2), ("mo", "/", 153),
              ("x", "=", "mo"), ("x", "*", 153), ("x", "+", 2), ("x", "/", 5), ("e", "-", "x"), ("e", "+", 1),
              ("mo", "+", 3), ("yy", "+", 2000)),
        f"execute if score #mo {NS}.tmp matches 13.. run scoreboard players add #yy {NS}.tmp 1",
        f"execute if score #mo {NS}.tmp matches 13.. run scoreboard players remove #mo {NS}.tmp 12",
        *[f"execute store result storage {NS}:tmp ld.{k} int 1 run scoreboard players get #{h} {NS}.tmp" for k, h in (("y", "yy"), ("m", "mo"), ("d", "e"))],
        f"function {NS}:clock/date2 with storage {NS}:tmp ld",
        f"function {NS}:clock/date3 with storage {NS}:tmp ld",
    ])
    pack.fn("clock/date2", [f"$data modify storage {NS}:tmp ld.{k}{k} set from storage {NS}:clk p[$({k})]" for k in "md"])
    pack.fn("clock/date3", f'$data modify storage {NS}:clk date set value "$(y)-$(mm)-$(dd)"')
    # 지금 시각 → {NS}:tmp lc.now "2026-12-27 22:30"
    pack.fn("clock/now", f"""
scoreboard players operation #lt {NS}.tmp = #ckT {NS}.stat
scoreboard players add #lt {NS}.tmp {TZ_HOURS * 3600}
scoreboard players operation #lt {NS}.tmp %= #c86400 {NS}.stat
scoreboard players operation #lh {NS}.tmp = #lt {NS}.tmp
scoreboard players operation #lh {NS}.tmp /= #c3600 {NS}.stat
scoreboard players operation #lt {NS}.tmp %= #c3600 {NS}.stat
scoreboard players operation #lt {NS}.tmp /= #c60 {NS}.stat
execute store result storage {NS}:tmp lc.h int 1 run scoreboard players get #lh {NS}.tmp
execute store result storage {NS}:tmp lc.m int 1 run scoreboard players get #lt {NS}.tmp
data modify storage {NS}:tmp lc.date set from storage {NS}:clk date
function {NS}:clock/now2 with storage {NS}:tmp lc
function {NS}:clock/now3 with storage {NS}:tmp lc
""")
    pack.fn("clock/now2", [f"$data modify storage {NS}:tmp lc.{k}{k} set from storage {NS}:clk p[$({k})]" for k in "hm"])
    pack.fn("clock/now3", f'$data modify storage {NS}:tmp lc.now set value "$(date) $(hh):$(mm)"')
    # 달성 기록에 남길 실제 날짜: rec.dt "2026-12-27 22:30", rec.dw 는 창에 붙일 "2026-12-27 22:30 · "
    pack.fn("clock/stamp", f"""
function {NS}:clock/now
data modify storage {NS}:tmp rec.dt set from storage {NS}:tmp lc.now
function {NS}:clock/stamp2 with storage {NS}:tmp rec
""")
    pack.fn("clock/stamp2", f'$data modify storage {NS}:tmp rec.dw set value "$(dt) · "')

    # ---------------- playtime (per player)
    # pb = 오늘이 시작될 때의 플레이타임 → 오늘 플레이타임 = pt - pb (day 가 오늘 번호와 같을 때만)
    pack.fn("pt/new_day", f"""
scoreboard players operation @s {NS}.pb = @s {NS}.pt
scoreboard players operation @s {NS}.day = #ckD {NS}.stat
""")
    # 접속한 적 있는 사람의 이름 목록 (점수는 접속하지 않아도 이름으로 읽을 수 있다)
    pack.fn("pt/register", f"""
tag @s add {NS}.reg
$execute unless data storage {NS}:play p[{{n:"$(n)"}}] run data modify storage {NS}:play p append value {{n:"$(n)"}}
""")
    # #f 틱 → {NS}:tmp hm "3시간 12분"
    pack.fn("pt/hm", f"""
scoreboard players operation #fh {NS}.tmp = #f {NS}.tmp
scoreboard players operation #fh {NS}.tmp /= #c72000 {NS}.stat
scoreboard players operation #f {NS}.tmp %= #c72000 {NS}.stat
scoreboard players operation #f {NS}.tmp /= #c1200 {NS}.stat
execute store result storage {NS}:tmp hq.h int 1 run scoreboard players get #fh {NS}.tmp
execute store result storage {NS}:tmp hq.m int 1 run scoreboard players get #f {NS}.tmp
function {NS}:pt/hm2 with storage {NS}:tmp hq
""")
    pack.fn("pt/hm2", f"""
$data modify storage {NS}:tmp hm set value "$(m)분"
$execute if score #fh {NS}.tmp matches 1.. run data modify storage {NS}:tmp hm set value "$(h)시간 $(m)분"
""")
    pack.fn("pt/update", f"""
scoreboard players operation @s {NS}.pth = @s {NS}.pt
scoreboard players operation @s {NS}.pth /= #c72000 {NS}.stat
scoreboard players operation @s {NS}.ptm = @s {NS}.pt
scoreboard players operation @s {NS}.ptm %= #c72000 {NS}.stat
scoreboard players operation @s {NS}.ptm /= #c1200 {NS}.stat
scoreboard players operation #f {NS}.tmp = @s {NS}.pt
data modify storage {NS}:tmp pf set value {{l:"전체 "}}
execute if score #ckF {NS}.stat matches 1 if score @s {NS}.day = #ckD {NS}.stat run function {NS}:pt/tab_today
function {NS}:pt/hm
data modify storage {NS}:tmp pf.t set from storage {NS}:tmp hm
function {NS}:pt/fmt with storage {NS}:tmp pf
""")
    # 탭(Tab) 목록: 오늘 플레이타임 ("2시간 10분"). 실제 시각을 모르면 "전체 3시간 12분" 으로 표시
    pack.fn("pt/tab_today", f"""
scoreboard players operation #f {NS}.tmp -= @s {NS}.pb
data modify storage {NS}:tmp pf.l set value ""
""")
    pack.fn("pt/fmt", f'$scoreboard players display numberformat @s {NS}.pt fixed [{{text:"$(l)",color:"gray"}},{{text:"$(t)",color:"yellow"}}]')

    # ---------------- items
    # 액자 태그
    #   empty   : 비어 있는 상태를 확인함        seen    : 지금 들어 있는 아이템을 처리함
    #   placed  : 빈 액자에 아이템을 넣은 것 (전시로 인정)
    #   natural : 처음 봤을 때 이미 들어 있던 것 (엔드 시티 배의 겉날개 등, 인정 안 함)
    # 매 틱: 아직 전시로 인정되지 않은 액자만 본다. 이미 전시된 액자(placed)는 1초마다 비었는지만 확인하고,
    # 그 사이에 다른 아이템으로 바꿔 넣는 경우는 우클릭 순간(frame_use)에 기록한다.
    pack.fn("items/watch", f"""
execute unless items entity @s contents * run return run execute if entity @s[tag=!{NS}.empty] run function {NS}:items/frame_empty
execute if entity @s[tag={NS}.natural] run return 0
execute if entity @s[tag={NS}.seen] at @s run return run function {NS}:items/frame_legacy
function {NS}:items/frame_filled
""")
    pack.fn("items/frame_empty", f"""
tag @s add {NS}.empty
tag @s remove {NS}.seen
tag @s remove {NS}.placed
tag @s remove {NS}.natural
""")
    pack.fn("items/frame_filled", f"""
tag @s add {NS}.seen
execute if entity @s[tag={NS}.placed] run return 0
execute if entity @s[tag=!{NS}.empty] run return run tag @s add {NS}.natural
function {NS}:items/frame_placed
""")
    pack.fn("items/frame_placed", f"""
tag @s add {NS}.seen
tag @s add {NS}.placed
tag @s remove {NS}.empty
function {NS}:items/frame_new
""")
    # 서버 렉으로 액자 설치와 아이템 넣기가 같은 틱에 처리되면 '빈 상태'를 못 보므로, 우클릭 순간에도 확인한다.
    # (자연 생성 액자는 로딩된 첫 틱에 이미 seen 이 붙어서 여기에 걸리지 않는다)
    pack.json(f"data/{NS}/advancement/frame_use.json", {
        "criteria": {"use": {"trigger": "minecraft:player_interacted_with_entity", "conditions": {
            "entity": {"type": "minecraft:entity_properties", "entity": "this",
                       "predicate": {"minecraft:entity_type": f"#{NS}:frames"}}}}},
        "rewards": {"function": f"{NS}:items/frame_use"},
    })
    pack.fn("items/frame_use", f"""
advancement revoke @s only {NS}:frame_use
execute at @s as @e[type=#{NS}:frames,tag=!{NS}.seen,distance=..10] if items entity @s contents * run function {NS}:items/frame_placed
execute at @s as @e[type=#{NS}:frames,tag={NS}.placed,distance=..10] if items entity @s contents * run function {NS}:items/frame_new
""")
    # 1.0.0 에서 기록된 액자 정리: 엔드 시티 안의 것은 자연 생성으로 보고 기록을 취소, 나머지는 직접 넣은 것으로 인정
    in_city = snbt({"type": "minecraft:entity_properties", "entity": "this",
                    "predicate": {"minecraft:location": {"structures": "minecraft:end_city"}}})
    pack.fn("items/frame_legacy", f"""
data remove storage {NS}:tmp um
data modify storage {NS}:tmp um.id set from entity @s Item.id
execute if predicate {in_city} run return run function {NS}:items/legacy_natural with storage {NS}:tmp um
tag @s add {NS}.placed
function {NS}:items/legacy_confirm with storage {NS}:tmp um
function {NS}:items/frame_new
""")
    pack.fn("items/legacy_confirm", f'$data modify storage {NS}:data confirmed."$(id)" set value 1b')
    pack.fn("items/legacy_natural", f"""
tag @s add {NS}.natural
$execute unless data storage {NS}:data confirmed."$(id)" if data storage {NS}:data found."$(id)" run function {NS}:items/unrecord {{id:"$(id)"}}
""")
    pack.fn("items/unrecord", f"""
$data remove storage {NS}:data found."$(id)"
scoreboard players remove #items {NS}.stat 1
$data remove storage {NS}:log map."i:$(id)"
$data remove storage {NS}:log ev.i[{{id:"$(id)"}}]
$data modify storage {NS}:tmp um set from storage {NS}:data item_index."$(id)"
function {NS}:items/unrecord2 with storage {NS}:tmp um
""")
    pack.fn("items/unrecord2", [
        f'$data remove storage {NS}:log list[{{item:{{id:"$(id)"}},description:{{contents:[{{translate:"$(k)"}}]}}}}]',
        f'$data remove storage {NS}:log list[{{item:{{id:"$(id)"}},description:{{contents:[{{translate:"$(k0)"}}]}}}}]',
        "$tellraw @a " + msg({"text": "기록 취소: ", "color": "yellow"},
                             {"text": "$(p)", "color": "aqua"}, {"translate": "$(k)", "fallback": "$(id)", "color": "aqua"}),
    ])
    # 관리자: 손에 든 아이템의 기록 취소
    pack.fn("admin/unmark_hand", [
        f"data remove storage {NS}:tmp um",
        f"data modify storage {NS}:tmp um.id set from entity @s SelectedItem.id",
        f"execute unless data storage {NS}:tmp um.id run tellraw @s " + msg({"text": "기록을 취소할 아이템을 손에 들고 누르세요.", "color": "red"}),
        f"execute if data storage {NS}:tmp um.id run function {NS}:admin/unmark with storage {NS}:tmp um",
        "execute if entity @s[type=minecraft:player] run dialog clear @s",
    ])
    pack.fn("admin/unmark", [
        f'$execute unless data storage {NS}:data found."$(id)" run return run tellraw @s ' + msg({"text": "기록되지 않은 아이템입니다: $(id)", "color": "red"}),
        f'$function {NS}:items/unrecord {{id:"$(id)"}}',
    ])
    pack.fn("items/frame_new", f"""
tag @s add {NS}.seen
data remove storage {NS}:tmp f
data modify storage {NS}:tmp f.id set from entity @s Item.id
execute if data storage {NS}:tmp f.id run function {NS}:items/lookup with storage {NS}:tmp f
""")
    pack.fn("items/lookup", f"""
$execute if data storage {NS}:data found."$(id)" run return 0
$execute unless data storage {NS}:data item_index."$(id)" run return 0
$data modify storage {NS}:data found."$(id)" set value 1b
scoreboard players add #items {NS}.stat 1
$data modify storage {NS}:tmp f.info set from storage {NS}:data item_index."$(id)"
function {NS}:items/on_found with storage {NS}:tmp f.info
execute if score #announce {NS}.cfg matches 1 run function {NS}:items/announce with storage {NS}:tmp f.info
execute if score #items {NS}.stat = #items_total {NS}.stat run tellraw @a {msg({"text": "★ 모든 아이템 전시 완료! 축하합니다! ★", "color": "light_purple", "bold": True})}
""")
    pack.fn("items/on_found", f'$function {NS}:log/record_with {{t:"i",id:"$(id)",k:"$(k)",item:{{id:"$(id)"}},label:"아이템 #$(n)  $(p)"}}')
    pack.fn("items/announce", "$tellraw @a " + msg(
        {"text": "#$(n) ", "color": "gray"},
        {"text": "$(p)", "color": "aqua"},
        {"translate": "$(k)", "fallback": "$(id)", "color": "aqua", "hover_event": {"action": "show_item", "id": "$(id)"}},
        {"text": " 전시 완료 ", "color": "green"},
        {"text": "(", "color": "gray"}, {"score": {"name": "#items", "objective": f"{NS}.stat"}, "color": "gray"},
        {"text": "/", "color": "gray"}, {"score": {"name": "#items_total", "objective": f"{NS}.stat"}, "color": "gray"},
        {"text": ")", "color": "gray"}, {"text": "  ⏱ ", "color": "dark_gray"}, {"nbt": "last", "storage": f"{NS}:log", "color": "dark_aqua"}))

    # ---------------- mobs
    pack.fn("mobs/scan_area", f"""
execute store result storage {NS}:tmp a.dx int 1 run scoreboard players get @s {NS}.dx
execute store result storage {NS}:tmp a.dy int 1 run scoreboard players get @s {NS}.dy
execute store result storage {NS}:tmp a.dz int 1 run scoreboard players get @s {NS}.dz
function {NS}:mobs/scan_in with storage {NS}:tmp a
""")
    pack.fn("mobs/scan_in", f"$execute as @e[type=#{NS}:mobs,dx=$(dx),dy=$(dy),dz=$(dz),tag=!{NS}.mob_seen] run function {NS}:mobs/check")
    pack.fn("mobs/check", f"""
execute if score #need_name {NS}.cfg matches 1 unless data entity @s CustomName run return 0
tag @s add {NS}.mob_seen
function {NS}:gen/mob_identify
""")
    pack.fn("mobs/found", [
        f'$execute if data storage {NS}:data mobs."$(id)" run return 0',
        f'$data modify storage {NS}:data mobs."$(id)" set value 1b',
        f"scoreboard players add #mobs {NS}.stat 1",
        f'$function {NS}:log/record_with {{t:"m",id:"$(id)",k:"$(k)",item:{{id:"$(icon)"}},label:"몹 #$(n)  "}}',
        f"$execute if score #announce {NS}.cfg matches 1 run tellraw @a " + msg(
            {"text": "#$(n) ", "color": "gray"},
            {"translate": "$(k)", "fallback": "$(id)", "color": "aqua"},
            {"text": " 전시 완료 ", "color": "green"},
            {"text": "(", "color": "gray"}, {"score": {"name": "#mobs", "objective": f"{NS}.stat"}, "color": "gray"},
            {"text": "/", "color": "gray"}, {"score": {"name": "#mobs_total", "objective": f"{NS}.stat"}, "color": "gray"},
            {"text": ")", "color": "gray"}, {"text": "  ⏱ ", "color": "dark_gray"}, {"nbt": "last", "storage": f"{NS}:log", "color": "dark_aqua"}),
        f"execute if score #mobs {NS}.stat = #mobs_total {NS}.stat run tellraw @a " + msg(
            {"text": "★ 모든 몹 전시 완료! 축하합니다! ★", "color": "light_purple", "bold": True}),
    ])

    # ---------------- advancements (shared mode)
    # 공유된 과제/조건은 월드 저장소(museum:data team)에 남긴다.
    # → 달성한 사람이 접속해 있지 않아도, 나중에 들어온 사람이 저장소를 기준으로 받는다.
    pack.fn("adv/sync", f"""
execute unless data storage {NS}:data team.a run data modify storage {NS}:data team.a set value {{}}
execute unless data storage {NS}:data team.c run data modify storage {NS}:data team.c set value {{}}
function {NS}:gen/team_collect
function {NS}:gen/team_give
execute as @a[scores={{{NS}.got=2..}},tag=!{NS}.joined] run tellraw @s {msg({"text": "공유된 발전과제 ", "color": "gray"}, {"score": {"name": "@s", "objective": f"{NS}.got"}, "color": "yellow"}, {"text": "개를 받았습니다.", "color": "gray"})}
""")
    pack.fn("adv/team_add", [
        f'$data modify storage {NS}:data team.a."$(id)" set value 1b',
        "$execute if entity @a[advancements={$(id)=false},limit=1] run tellraw @a " + msg(
            {"text": "공유: ", "color": "gray"}, {"translate": "$(t)", "color": "yellow"},
            {"text": " 발전과제가 모두에게 지급됩니다.", "color": "gray"}),
    ])
    hush = [f"execute store result score #ann {NS}.tmp run gamerule show_advancement_messages",
            "gamerule show_advancement_messages false"]
    unhush = [f"execute if score #ann {NS}.tmp matches 1 run gamerule show_advancement_messages true"]
    pack.fn("adv/give", hush + ["$advancement grant @s only $(id)"] + unhush + [f'$function {NS}:adv/gave {{k:"$(k)"}}'])
    # 조건 하나를 받아 과제가 완성되면 그 과제도 '받은 과제'로 센다 (이미 완성된 과제는 건너뜀)
    pack.fn("adv/give_c", ["$execute if entity @s[advancements={$(id)=true}] run return 0"]
            + hush + ["$advancement grant @s only $(id) $(c)"] + unhush
            + [f'$execute if entity @s[advancements={{$(id)=true}}] run function {NS}:adv/gave {{k:"$(k)"}}'])
    pack.fn("adv/gave", [
        f"scoreboard players add @s {NS}.got 1",
        f"execute unless entity @s[tag={NS}.joined] run return 0",
        f'$data modify storage {NS}:tmp gv set value {{k:"$(k)"}}',
        f"execute store result storage {NS}:tmp gv.p int 1 run scoreboard players get @s {NS}.pid",
        f"function {NS}:adv/gave_add with storage {NS}:tmp gv",
    ])
    pack.fn("adv/gave_add", f'$data modify storage {NS}:tmp got.p$(p) append value {{q:1,l:"",k:"$(k)"}}')
    pack.fn("admin/team_reset", [
        f"data remove storage {NS}:data team",
        "tellraw @a " + msg({"text": "공유 모드에 저장된 발전과제 기록을 지웠습니다. (플레이어가 이미 받은 과제는 그대로입니다)", "color": "yellow"}),
    ])

    # ---------------- UI
    pack.fn("ui/trigger", f"""
scoreboard players operation #v {NS}.tmp = @s {NS}
scoreboard players set @s {NS} 0
execute if score #v {NS}.tmp matches {T_MENU} run return run function {NS}:ui/menu
execute if score #v {NS}.tmp matches {T_DETAIL_MENU} run return run function {NS}:ui/detail_menu
execute if score #v {NS}.tmp matches {T_SETTINGS} run return run function {NS}:ui/settings
execute if score #v {NS}.tmp matches {T_SEARCH} run return run function {NS}:ui/search
execute if score #v {NS}.tmp matches {T_CHO}..{T_CHO + 3999999} run return run function {NS}:cho/open
execute if score #v {NS}.tmp matches {T_PLAYTIME} run return run function {NS}:ui/playtime
execute if score #v {NS}.tmp matches {T_LOG + 1}..{T_LOG + 3999} run return run function {NS}:ui/log_page
execute if score #v {NS}.tmp matches {T_CLOSE} run return run dialog clear @s
execute if score #v {NS}.tmp matches {T_ADV + 1}..{T_ADV + 999} run return run function {NS}:ui/adv_page
execute if score #v {NS}.tmp matches {T_ITEM + 1}..{T_ITEM + 999} run return run function {NS}:ui/item_page
execute if score #v {NS}.tmp matches {T_MOB + 1}..{T_MOB + 999} run return run function {NS}:ui/mob_page
execute if score #v {NS}.tmp matches {T_DETAIL + 1}..{T_DETAIL + 999} run return run function {NS}:ui/detail
function {NS}:ui/menu
""")

    # main menu
    def pct(name, num, total):
        return [
            f"scoreboard players operation #{name} {NS}.tmp = {num}",
            f"scoreboard players operation #{name} {NS}.tmp *= #c100 {NS}.stat",
            f"execute if score {total} matches 1.. run scoreboard players operation #{name} {NS}.tmp /= {total}",
            f"execute store result storage {NS}:tmp m.{name}_pct int 1 run scoreboard players get #{name} {NS}.tmp",
            f"scoreboard players operation #{name} {NS}.tmp /= #c10 {NS}.stat",
            f"execute store result storage {NS}:tmp m.{name}_bar int 1 run scoreboard players get #{name} {NS}.tmp",
        ]
    menu = [
        f"function {NS}:gen/adv_count",
        f"data modify storage {NS}:tmp m set value {{mode:\"개인 모드\",area_note:\"\"}}",
        f"execute if score #shared {NS}.cfg matches 1 run data modify storage {NS}:tmp m.mode set value \"공유 모드\"",
        f"execute store result storage {NS}:tmp m.adv int 1 run scoreboard players get @s {NS}.adv",
        f"execute store result storage {NS}:tmp m.adv_total int 1 run scoreboard players get #adv_total {NS}.stat",
        f"execute store result storage {NS}:tmp m.items int 1 run scoreboard players get #items {NS}.stat",
        f"execute store result storage {NS}:tmp m.items_total int 1 run scoreboard players get #items_total {NS}.stat",
        f"execute store result storage {NS}:tmp m.mobs int 1 run scoreboard players get #mobs {NS}.stat",
        f"execute store result storage {NS}:tmp m.mobs_total int 1 run scoreboard players get #mobs_total {NS}.stat",
        f"execute store result storage {NS}:tmp m.areas int 1 if entity @e[type=minecraft:marker,tag={NS}.area]",
        f"execute unless entity @e[type=minecraft:marker,tag={NS}.area] run data modify storage {NS}:tmp m.area_note set value \"  ※ 전시 구역 없음 — 설정에서 추가하세요\"",
    ]
    menu += pct("adv", f"@s {NS}.adv", f"#adv_total {NS}.stat")
    menu += pct("items", f"#items {NS}.stat", f"#items_total {NS}.stat")
    menu += pct("mobs", f"#mobs {NS}.stat", f"#mobs_total {NS}.stat")
    menu += [
        f"scoreboard players set #el {NS}.tmp 0",
        f"execute store result score #el {NS}.tmp run stopwatch query {NS}:play 1",
        f"scoreboard players operation #d {NS}.tmp = #el {NS}.tmp",
        f"scoreboard players operation #d {NS}.tmp /= #c86400 {NS}.stat",
        f"scoreboard players operation #h {NS}.tmp = #el {NS}.tmp",
        f"scoreboard players operation #h {NS}.tmp %= #c86400 {NS}.stat",
        f"scoreboard players operation #h {NS}.tmp /= #c3600 {NS}.stat",
        f"scoreboard players operation #m {NS}.tmp = #el {NS}.tmp",
        f"scoreboard players operation #m {NS}.tmp %= #c3600 {NS}.stat",
        f"scoreboard players operation #m {NS}.tmp /= #c60 {NS}.stat",
        f"execute store result storage {NS}:tmp m.ed int 1 run scoreboard players get #d {NS}.tmp",
        f"execute store result storage {NS}:tmp m.eh int 1 run scoreboard players get #h {NS}.tmp",
        f"execute store result storage {NS}:tmp m.em int 1 run scoreboard players get #m {NS}.tmp",
        f"execute store result score #gd {NS}.tmp run time query gametime",
        f"scoreboard players operation #gd {NS}.tmp /= #c24000 {NS}.stat",
        f"scoreboard players add #gd {NS}.tmp 1",
        f"execute store result storage {NS}:tmp m.gd int 1 run scoreboard players get #gd {NS}.tmp",
        f"function {NS}:pt/update",
        f"execute store result storage {NS}:tmp m.ph int 1 run scoreboard players get @s {NS}.pth",
        f"execute store result storage {NS}:tmp m.pm int 1 run scoreboard players get @s {NS}.ptm",
        f'data modify storage {NS}:tmp m.td set value ""',
        f"execute if score #ckF {NS}.stat matches 1 if score @s {NS}.day = #ckD {NS}.stat run function {NS}:ui/menu_today",
        f"function {NS}:ui/menu_bars with storage {NS}:tmp m",
    ]
    pack.fn("ui/menu", menu)
    pack.fn("ui/menu_bars", [
        f"$data modify storage {NS}:tmp m.af set from storage {NS}:data bars[$(adv_bar)].f",
        f"$data modify storage {NS}:tmp m.ae set from storage {NS}:data bars[$(adv_bar)].e",
        f"$data modify storage {NS}:tmp m.if set from storage {NS}:data bars[$(items_bar)].f",
        f"$data modify storage {NS}:tmp m.ie set from storage {NS}:data bars[$(items_bar)].e",
        f"$data modify storage {NS}:tmp m.mf set from storage {NS}:data bars[$(mobs_bar)].f",
        f"$data modify storage {NS}:tmp m.me set from storage {NS}:data bars[$(mobs_bar)].e",
        f"function {NS}:ui/menu_show with storage {NS}:tmp m",
    ])

    def line(label, f, e, num, tot, p, extra):
        return {"type": "minecraft:plain_message", "width": 320, "contents": [
            {"text": label, "color": "yellow", "bold": True},
            {"text": f"$({f})", "color": "green"}, {"text": f"$({e})", "color": "dark_gray"},
            {"text": f"  $({num}) / $({tot})", "color": "white"},
            {"text": f"  ($({p})%)", "color": "gray"}, extra]}
    menu_dialog = {
        "type": "minecraft:multi_action",
        "title": {"text": "Complete Collection", "color": "gold"},
        "body": [
            line("발전과제  ", "af", "ae", "adv", "adv_total", "adv_pct", {"text": "  $(mode)", "color": "aqua"}),
            line("아이템     ", "if", "ie", "items", "items_total", "items_pct", {"text": "  액자 전시", "color": "gray"}),
            line("몹         ", "mf", "me", "mobs", "mobs_total", "mobs_pct", {"text": "  구역 $(areas)곳$(area_note)", "color": "gray"}),
            {"type": "minecraft:plain_message", "width": 320, "contents": [
                {"text": "⏱ 플레이 시작 후 ", "color": "gray"}, {"text": "$(ed)일 $(eh)시간 $(em)분", "color": "white"},
                {"text": "  · 게임 $(gd)일차", "color": "gray"},
                {"text": "  · 내 플레이타임 ", "color": "gray"}, {"text": "$(ph)시간 $(pm)분", "color": "white"}, {"text": "$(td)", "color": "gray"}]},
        ],
        "actions": [btn("남은 발전과제", T_ADV + 1), btn("세부 진행도", T_DETAIL_MENU),
                    btn("남은 아이템", T_ITEM + 1), btn("남은 몹", T_MOB + 1),
                    btn("이름 검색", T_CHO), btn("달성 기록", T_LOG + 1),
                    btn("플레이타임", T_PLAYTIME), btn("설정 (관리자)", T_SETTINGS)],
        "columns": 2,
        "exit_action": close_btn("gui.done"),
    }
    pack.fn("ui/menu_show", "$dialog show @s " + snbt(menu_dialog))

    # generic list page
    pack.fn("ui/list_page", f"""
execute store result score #len {NS}.tmp run data get storage {NS}:tmp list
scoreboard players operation #pages {NS}.tmp = #len {NS}.tmp
scoreboard players operation #pages {NS}.tmp += #size {NS}.tmp
scoreboard players remove #pages {NS}.tmp 1
scoreboard players operation #pages {NS}.tmp /= #size {NS}.tmp
execute if score #pages {NS}.tmp matches ..0 run scoreboard players set #pages {NS}.tmp 1
execute if score #p {NS}.tmp > #pages {NS}.tmp run scoreboard players operation #p {NS}.tmp = #pages {NS}.tmp
execute if score #p {NS}.tmp matches ..0 run scoreboard players set #p {NS}.tmp 1
scoreboard players operation #i {NS}.tmp = #p {NS}.tmp
scoreboard players remove #i {NS}.tmp 1
scoreboard players operation #i {NS}.tmp *= #size {NS}.tmp
scoreboard players operation #end {NS}.tmp = #i {NS}.tmp
scoreboard players operation #end {NS}.tmp += #size {NS}.tmp
execute if score #end {NS}.tmp > #len {NS}.tmp run scoreboard players operation #end {NS}.tmp = #len {NS}.tmp
execute store result storage {NS}:tmp pg.len int 1 run scoreboard players get #len {NS}.tmp
function {NS}:ui/page_header with storage {NS}:tmp pg
execute if data storage {NS}:tmp pg.tabs run data modify storage {NS}:tmp pg.body append from storage {NS}:tmp pg.tabs
function {NS}:ui/page_loop
execute if score #len {NS}.tmp matches 0 run function {NS}:ui/page_empty with storage {NS}:tmp pg
data modify storage {NS}:tmp pg.body append value {snbt({"type": "minecraft:plain_message", "width": 320, "contents": [{"text": ""}] + nav_links()})}
execute store result storage {NS}:tmp pg.p int 1 run scoreboard players get #p {NS}.tmp
execute store result storage {NS}:tmp pg.pages int 1 run scoreboard players get #pages {NS}.tmp
scoreboard players operation #t {NS}.tmp = #p {NS}.tmp
execute if score #t {NS}.tmp matches 2.. run scoreboard players remove #t {NS}.tmp 1
scoreboard players operation #t {NS}.tmp += #base {NS}.tmp
execute store result storage {NS}:tmp pg.prev int 1 run scoreboard players get #t {NS}.tmp
scoreboard players operation #t {NS}.tmp = #p {NS}.tmp
execute if score #t {NS}.tmp < #pages {NS}.tmp run scoreboard players add #t {NS}.tmp 1
scoreboard players operation #t {NS}.tmp += #base {NS}.tmp
execute store result storage {NS}:tmp pg.next int 1 run scoreboard players get #t {NS}.tmp
function {NS}:ui/page_show with storage {NS}:tmp pg
""")
    header = {"type": "minecraft:plain_message", "width": 320,
              "contents": [{"text": "$(sub) $(len)개", "color": "yellow"}, {"text": "     "}] + nav_links()}
    pack.fn("ui/page_header", f"$data modify storage {NS}:tmp pg.body set value [{snbt(header)}]")
    pack.fn("ui/page_loop", f"""
execute if score #i {NS}.tmp >= #end {NS}.tmp run return 0
execute store result storage {NS}:tmp a.i int 1 run scoreboard players get #i {NS}.tmp
function {NS}:ui/page_take with storage {NS}:tmp a
scoreboard players add #i {NS}.tmp 1
function {NS}:ui/page_loop
""")
    pack.fn("ui/page_empty", f'$data modify storage {NS}:tmp pg.body append value {{type:"minecraft:plain_message",width:300,contents:{{text:"$(empty)",color:"gold",bold:true}}}}')
    pack.fn("ui/page_take", f"$data modify storage {NS}:tmp pg.body append from storage {NS}:tmp list[$(i)]")
    # confirmation 창은 아래 두 버튼이 화면 하단에 고정된다.
    # (이 창에서 ESC 는 '다음' 버튼 동작이 되므로 막고, 목록 위/아래의 [메뉴][이름 검색][닫기] 링크를 쓴다)
    page_dialog = {
        "type": "minecraft:confirmation",
        "title": {"text": "$(title)  ($(p)/$(pages) 쪽)", "color": "gold"},
        "body": "$(body)",
        "can_close_with_escape": False,
        "yes": {"label": "◀ 이전", "action": {"type": "run_command", "command": f"/trigger {NS} set $(prev)"}},
        "no": {"label": "다음 ▶", "action": {"type": "run_command", "command": f"/trigger {NS} set $(next)"}},
    }
    pack.fn("ui/page_show", "$dialog show @s " + snbt(page_dialog).replace('"body":"$(body)"', '"body":$(body)'))

    pack.fn("ui/adv_page", f"""
scoreboard players operation #p {NS}.tmp = #v {NS}.tmp
scoreboard players remove #p {NS}.tmp {T_ADV}
scoreboard players set #size {NS}.tmp {PAGE_ADV}
scoreboard players set #base {NS}.tmp {T_ADV}
data modify storage {NS}:tmp list set value []
function {NS}:gen/adv_list
data modify storage {NS}:tmp pg set value {{title:"남은 발전과제",sub:"아직 달성하지 못한 발전과제:",empty:"★ 모두 완료했습니다! ★"}}
function {NS}:ui/list_page
""")
    pack.fn("ui/item_page", f"""
scoreboard players operation #p {NS}.tmp = #v {NS}.tmp
scoreboard players remove #p {NS}.tmp {T_ITEM}
scoreboard players set #size {NS}.tmp {PAGE_ITEM}
scoreboard players set #base {NS}.tmp {T_ITEM}
data modify storage {NS}:tmp list set value []
function {NS}:gen/item_list
data modify storage {NS}:tmp pg set value {{title:"남은 아이템",sub:"아직 액자에 전시하지 않은 아이템:",empty:"★ 모두 완료했습니다! ★"}}
function {NS}:ui/list_page
""")
    pack.fn("ui/mob_page", f"""
scoreboard players operation #p {NS}.tmp = #v {NS}.tmp
scoreboard players remove #p {NS}.tmp {T_MOB}
scoreboard players set #size {NS}.tmp {PAGE_MOB}
scoreboard players set #base {NS}.tmp {T_MOB}
data modify storage {NS}:tmp list set value []
function {NS}:gen/mob_list
data modify storage {NS}:tmp pg set value {{title:"남은 몹",sub:"아직 전시 구역에 없는 몹:",empty:"★ 모두 완료했습니다! ★"}}
function {NS}:ui/list_page
""")
    pack.fn("ui/log_page", [
        f"scoreboard players set #k {NS}.tmp 1000",
        f"scoreboard players operation #cat {NS}.tmp = #v {NS}.tmp",
        f"scoreboard players remove #cat {NS}.tmp {T_LOG}",
        f"scoreboard players operation #p {NS}.tmp = #cat {NS}.tmp",
        f"scoreboard players operation #cat {NS}.tmp /= #k {NS}.tmp",
        f"scoreboard players operation #p {NS}.tmp %= #k {NS}.tmp",
        f"scoreboard players operation #base {NS}.tmp = #v {NS}.tmp",
        f"scoreboard players operation #base {NS}.tmp -= #p {NS}.tmp",
        f"scoreboard players set #size {NS}.tmp {PAGE_LOG}",
        f"data modify storage {NS}:tmp list set value []",
        f"data modify storage {NS}:tmp lt set value {{}}",
        *[f"execute store result storage {NS}:tmp lt.n{c} int 1 if data storage {NS}:log list[{flt}]"
          for c, flt in enumerate(["", *(f'{{t:"{t}"}}' for t, _ in LOG_CATS[1:])])],
        *[f"execute if score #cat {NS}.tmp matches {c} run function {NS}:ui/log_cat{c} with storage {NS}:tmp lt" for c in range(len(LOG_CATS))],
        f"function {NS}:ui/list_page",
    ])
    for c, (t, name) in enumerate(LOG_CATS):
        # 지금 보는 종류는 흰색 굵은 글씨, 나머지는 눌러서 바꾸는 링크
        tabs = [{"text": ""}]
        for c2, (_, name2) in enumerate(LOG_CATS):
            if c2:
                tabs.append({"text": "    "})
            label = f"{name2} $(n{c2})"
            tabs.append({"text": f"[{label}]", "color": "white", "bold": True} if c2 == c else
                        {"text": label, "color": "aqua", "underlined": True,
                         "click_event": {"action": "run_command", "command": f"/trigger {NS} set {T_LOG + 1000 * c2 + 1}"}})
        page = {"title": "달성 기록" + (f" – {name}" if t else ""), "sub": "최근 순, 첫 달성", "empty": "아직 기록이 없습니다.",
                "tabs": {"type": "minecraft:plain_message", "width": 320, "contents": tabs}}
        flt = f'{{t:"{t}"}}' if t else ""
        pack.fn(f"ui/log_cat{c}", [f"data modify storage {NS}:tmp list append from storage {NS}:log list[{flt}]",
                                   f"$data modify storage {NS}:tmp pg set value {snbt(page)}"])
    pack.fn("ui/menu_today", f"""
scoreboard players operation #f {NS}.tmp = @s {NS}.pt
scoreboard players operation #f {NS}.tmp -= @s {NS}.pb
function {NS}:pt/hm
function {NS}:ui/menu_today2 with storage {NS}:tmp
""")
    pack.fn("ui/menu_today2", f'$data modify storage {NS}:tmp m.td set value " (오늘 $(hm))"')
    pack.fn("ui/playtime", [
        f"data modify storage {NS}:tmp pl set value []",
        f"data modify storage {NS}:tmp pw set value []",
        f"data modify storage {NS}:tmp pw set from storage {NS}:play p",
        f"function {NS}:ui/playtime_loop",
        f"execute if score #ckF {NS}.stat matches 1 run function {NS}:ui/playtime_clock",
        f"execute unless score #ckF {NS}.stat matches 1 run data modify storage {NS}:tmp pt.body set value [" + snbt(
            {"type": "minecraft:plain_message", "width": 320, "contents": {
                "text": "실제 시각을 아직 알 수 없어서 오늘 플레이타임은 표시할 수 없어요. (정품 인증으로 접속하면 알 수 있어요)", "color": "gray"}}) + "]",
        f"data modify storage {NS}:tmp pt.body append from storage {NS}:tmp pl[]",
        f"data modify storage {NS}:tmp pt.body append value " + snbt({"type": "minecraft:plain_message", "width": 320, "contents": {
            "text": "● 접속 중   ○ 접속하지 않음\n이 기능이 생긴 뒤 한 번이라도 접속한 사람이 표시됩니다.", "color": "dark_gray"}}),
        f"function {NS}:ui/playtime_show with storage {NS}:tmp pt",
    ])
    pack.fn("ui/playtime_clock", f"""
function {NS}:clock/now
function {NS}:ui/playtime_clock2 with storage {NS}:tmp lc
""")
    pack.fn("ui/playtime_clock2", f"$data modify storage {NS}:tmp pt.body set value [" + snbt(
        {"type": "minecraft:plain_message", "width": 320, "contents": [
            {"text": f"오늘 = 오전 {DAY_START}시 ~ 다음 날 오전 {DAY_START - 1}시 59분", "color": "yellow"},
            {"text": "\n현재 $(now)", "color": "gray"}]}) + "]")
    pack.fn("ui/playtime_loop", f"""
execute unless data storage {NS}:tmp pw[0] run return 0
function {NS}:ui/playtime_row with storage {NS}:tmp pw[0]
data remove storage {NS}:tmp pw[0]
function {NS}:ui/playtime_loop
""")
    pack.fn("ui/playtime_row", f"""
$execute store result score #tt {NS}.tmp run scoreboard players get $(n) {NS}.pt
$data modify storage {NS}:tmp rw set value {{n:"$(n)",o:"○",c:"gray",d:"–"}}
$execute if entity @a[name=$(n)] run data modify storage {NS}:tmp rw merge value {{o:"●",c:"green"}}
scoreboard players set #f {NS}.tmp 0
$execute if score $(n) {NS}.day = #ckD {NS}.stat run scoreboard players operation #f {NS}.tmp = $(n) {NS}.pt
$execute if score $(n) {NS}.day = #ckD {NS}.stat run scoreboard players operation #f {NS}.tmp -= $(n) {NS}.pb
function {NS}:pt/hm
execute if score #ckF {NS}.stat matches 1 run data modify storage {NS}:tmp rw.d set from storage {NS}:tmp hm
scoreboard players operation #f {NS}.tmp = #tt {NS}.tmp
function {NS}:pt/hm
data modify storage {NS}:tmp rw.a set from storage {NS}:tmp hm
execute store result storage {NS}:tmp rw.t int 1 run scoreboard players get #tt {NS}.tmp
scoreboard players set #ix {NS}.tmp 0
execute store result score #ln {NS}.tmp run data get storage {NS}:tmp pl
function {NS}:ui/playtime_pos
execute store result storage {NS}:tmp rw.i int 1 run scoreboard players get #ix {NS}.tmp
function {NS}:ui/playtime_put with storage {NS}:tmp rw
""")
    # 전체 플레이타임이 긴 순서로 끼워 넣을 자리(#ix)를 찾는다
    pack.fn("ui/playtime_pos", f"""
execute if score #ix {NS}.tmp >= #ln {NS}.tmp run return 0
execute store result storage {NS}:tmp px.i int 1 run scoreboard players get #ix {NS}.tmp
function {NS}:ui/playtime_cmp with storage {NS}:tmp px
execute if score #ot {NS}.tmp < #tt {NS}.tmp run return 0
scoreboard players add #ix {NS}.tmp 1
function {NS}:ui/playtime_pos
""")
    pack.fn("ui/playtime_cmp", f"$execute store result score #ot {NS}.tmp run data get storage {NS}:tmp pl[$(i)].t")
    pack.fn("ui/playtime_put", f"$data modify storage {NS}:tmp pl insert $(i) value " + snbt({
        "t": "$(t)", "type": "minecraft:item",
        "item": {"id": "minecraft:player_head", "components": {"minecraft:profile": {"name": "$(n)"}}},
        "show_decorations": False, "show_tooltip": False,
        "description": {"width": 290, "contents": [
            {"text": "$(o) ", "color": "$(c)"}, {"text": "$(n)", "color": "white", "bold": True},
            {"text": "\n     오늘 ", "color": "gray"}, {"text": "$(d)", "color": "yellow"},
            {"text": "   ·   전체 ", "color": "gray"}, {"text": "$(a)", "color": "aqua"}]}}).replace('"t":"$(t)"', '"t":$(t)'))
    pack.fn("ui/playtime_show", "$dialog show @s " + snbt({
        "type": "minecraft:confirmation",
        "title": {"text": "플레이타임", "color": "gold"},
        "body": "$(body)",
        "yes": btn("메뉴", T_MENU),
        "no": close_btn("gui.done"),
    }).replace('"body":"$(body)"', '"body":$(body)'))
    pack.fn("ui/detail", f"""
scoreboard players operation #k {NS}.tmp = #v {NS}.tmp
scoreboard players remove #k {NS}.tmp {T_DETAIL}
function {NS}:gen/detail_dispatch
""")
    pack.fn("ui/detail_show", f"""
execute store result score #len {NS}.tmp run data get storage {NS}:tmp list
scoreboard players remove #len {NS}.tmp 1
execute store result storage {NS}:tmp dt.n int 1 run scoreboard players get #len {NS}.tmp
data modify storage {NS}:tmp dt.list set from storage {NS}:tmp list
execute if score #len {NS}.tmp matches 0 run data modify storage {NS}:tmp dt.list set value [{{text:"★ 모두 완료! ★",color:"gold",bold:true}}]
function {NS}:ui/detail_show2 with storage {NS}:tmp dt
""")
    detail_dialog = {
        "type": "minecraft:multi_action",
        "title": "$(title)",
        "body": [
            {"type": "minecraft:plain_message", "contents": {"text": "남은 조건 $(n) / $(total)개", "color": "yellow"}},
            {"type": "minecraft:plain_message", "contents": "$(list)", "width": 400},
        ],
        "actions": [btn("세부 진행도 목록", T_DETAIL_MENU), btn("메뉴", T_MENU)],
        "columns": 2,
        "exit_action": close_btn("gui.done"),
    }
    dj = snbt(detail_dialog).replace('"title":"$(title)"', '"title":$(title)').replace('"contents":"$(list)"', '"contents":$(list)')
    pack.fn("ui/detail_show2", "$dialog show @s " + dj)

    # settings
    pack.fn("ui/settings", f"""
data modify storage {NS}:tmp s set value {{shared:"꺼짐",name:"꺼짐",ann:"꺼짐",show:"꺼짐",pttab:"꺼짐"}}
execute if score #show_areas {NS}.cfg matches 1 run data modify storage {NS}:tmp s.show set value "켜짐"
execute if score #pt_tab {NS}.cfg matches 1 run data modify storage {NS}:tmp s.pttab set value "켜짐"
execute if score #shared {NS}.cfg matches 1 run data modify storage {NS}:tmp s.shared set value "켜짐"
execute if score #need_name {NS}.cfg matches 1 run data modify storage {NS}:tmp s.name set value "켜짐"
execute if score #announce {NS}.cfg matches 1 run data modify storage {NS}:tmp s.ann set value "켜짐"
execute store result storage {NS}:tmp s.areas int 1 if entity @e[type=minecraft:marker,tag={NS}.area]
function {NS}:ui/settings_show with storage {NS}:tmp s
""")

    def sline(label, val, note):
        return {"type": "minecraft:plain_message", "width": 320, "contents": [
            {"text": label, "color": "yellow"}, {"text": val, "color": "white", "bold": True},
            {"text": note, "color": "gray"}]}
    settings_dialog = {
        "type": "minecraft:multi_action",
        "title": {"text": "설정 (관리자 전용)", "color": "gold"},
        "body": [
            sline("발전과제 공유: ", "$(shared)", "  (켜면 한 명이 달성한 과제가 모두에게 지급)"),
            sline("몹 이름표 필수: ", "$(name)", "  (켜면 이름표 붙인 몹만 전시로 인정)"),
            sline("새 전시 알림: ", "$(ann)", "  (새 아이템/몹이 기록되면 채팅 알림)"),
            sline("전시 구역: ", "$(areas)곳", "  · 테두리 표시 $(show)  (직육면체 안의 몹을 기록)"),
            sline("탭 목록 플레이타임: ", "$(pttab)", ""),
            {"type": "minecraft:plain_message", "width": 320,
             "contents": {"text": "※ 아래 버튼은 OP(관리자) 권한이 있어야 작동합니다.", "color": "red"}},
        ],
        "actions": [
            cmd_btn("발전과제 공유 켜기/끄기", f"/function {NS}:admin/toggle_shared"),
            cmd_btn("몹 이름표 필수 켜기/끄기", f"/function {NS}:admin/toggle_name"),
            cmd_btn("새 전시 알림 켜기/끄기", f"/function {NS}:admin/toggle_announce"),
            cmd_btn("구역 테두리 표시 켜기/끄기", f"/function {NS}:admin/toggle_show", "구역의 직육면체 테두리를 끌 때까지 계속 보여줍니다"),
            cmd_btn("구역 목록 보기 (채팅)", f"/function {NS}:admin/area_list"),
            cmd_btn("여기 중심 구역 추가 (32×32, 높이 16)", f"/function {NS}:admin/area_add {{w:32,h:16}}", "발밑 한 칸 아래부터 높이 16, 가로·세로 32블록"),
            cmd_btn("여기 중심 구역 추가 (64×64, 높이 32)", f"/function {NS}:admin/area_add {{w:64,h:32}}", "발밑 한 칸 아래부터 높이 32, 가로·세로 64블록"),
            cmd_btn("꼭짓점 1 지정 (발밑)", f"/function {NS}:admin/area_corner1", "구역의 한쪽 모서리 끝(바닥)에 서서 누르세요"),
            cmd_btn("꼭짓점 2 지정 → 구역 생성", f"/function {NS}:admin/area_corner2", "대각선 반대쪽 모서리 끝(천장 높이)에 서서 누르세요"),
            cmd_btn("지금 서 있는 구역 삭제", f"/function {NS}:admin/area_remove"),
            cmd_btn("탭 목록 플레이타임 켜기/끄기", f"/function {NS}:admin/toggle_pttab"),
            cmd_btn("도전 타이머 처음부터", f"/function {NS}:admin/confirm_timer_reset", "‘플레이 시작 후’ 시간을 0부터 다시 셉니다"),
            cmd_btn("손에 든 아이템 기록 취소", f"/function {NS}:admin/unmark_hand", "잘못 기록된 아이템을 손에 들고 누르세요"),
            cmd_btn("아이템 기록 재검사", f"/function {NS}:admin/confirm_rescan_items"),
            cmd_btn("몹 기록 재검사", f"/function {NS}:admin/confirm_rescan_mobs"),
        ],
        "columns": 2,
        "exit_action": btn("메뉴로", T_MENU),
    }
    pack.fn("ui/settings_show", "$dialog show @s " + snbt(settings_dialog))

    # ---------------- admin
    reopen = f"execute if entity @s[type=minecraft:player] run function {NS}:ui/settings"
    for key, name, on_text, off_text in [
        ("shared", "shared", "발전과제 공유 모드 켜짐 — 한 명이 달성하면 모두에게 지급됩니다. (접속 중이 아닌 사람은 다음에 들어올 때)", "발전과제 공유 모드 꺼짐 — 각자 따로 달성합니다. (이미 지급된 과제는 그대로 남습니다)"),
        ("need_name", "name", "몹 이름표 필수 켜짐 — 이름표를 붙인 몹만 전시로 인정합니다.", "몹 이름표 필수 꺼짐 — 구역 안의 몹은 모두 인정합니다."),
        ("announce", "announce", "새 전시 알림 켜짐", "새 전시 알림 꺼짐"),
        ("show_areas", "show", "구역 테두리 표시 켜짐 — 끌 때까지 계속 보입니다.", "구역 테두리 표시 꺼짐"),
        ("pt_tab", "pttab", "탭(Tab) 목록 플레이타임 표시 켜짐", "탭(Tab) 목록 플레이타임 표시 꺼짐"),
    ]:
        pack.fn(f"admin/toggle_{name}", [
            f"execute if score #{key} {NS}.cfg matches 1 run return run function {NS}:admin/set_{name} {{v:0}}",
            f"function {NS}:admin/set_{name} {{v:1}}",
        ])
        pack.fn(f"admin/set_{name}", [
            f"$scoreboard players set #{key} {NS}.cfg $(v)",
            f"execute if score #{key} {NS}.cfg matches 1 run tellraw @a " + msg({"text": on_text, "color": "green"}),
            f"execute if score #{key} {NS}.cfg matches 0 run tellraw @a " + msg({"text": off_text, "color": "yellow"}),
        ] + ([f"execute if score #shared {NS}.cfg matches 1 run function {NS}:adv/sync"] if key == "shared" else [])
          + ([f"execute if score #pt_tab {NS}.cfg matches 1 run scoreboard objectives setdisplay list {NS}.pt",
              f"execute if score #pt_tab {NS}.cfg matches 0 run scoreboard objectives setdisplay list"] if key == "pt_tab" else [])
          + [reopen])

    caller_on = f"tag @s add {NS}.caller"
    caller_off = f"tag @s remove {NS}.caller"
    close_dlg = "execute if entity @s[type=minecraft:player] run dialog clear @s"
    # 구역 = 직육면체. 마커는 가장 작은 모서리(블록 경계)에 있고, 크기는 점수 dx/dy/dz (= 칸 수 - 1)
    pack.fn("admin/area_add", [
        f"$scoreboard players set #w {NS}.tmp $(w)",
        f"$scoreboard players set #h {NS}.tmp $(h)",
        f"execute unless score #w {NS}.tmp matches 1..1024 run return run tellraw @s " + msg({"text": "가로·세로(w)는 1~1024 사이로 정하세요.", "color": "red"}),
        f"execute unless score #h {NS}.tmp matches 1..512 run return run tellraw @s " + msg({"text": "높이(h)는 1~512 사이로 정하세요.", "color": "red"}),
        f"scoreboard players operation #dx {NS}.tmp = #w {NS}.tmp",
        f"scoreboard players remove #dx {NS}.tmp 1",
        f"scoreboard players operation #dz {NS}.tmp = #dx {NS}.tmp",
        f"scoreboard players operation #dy {NS}.tmp = #h {NS}.tmp",
        f"scoreboard players remove #dy {NS}.tmp 1",
        f"scoreboard players operation #hw {NS}.tmp = #w {NS}.tmp",
        f"scoreboard players operation #hw {NS}.tmp /= #c2 {NS}.stat",
        f"execute store result storage {NS}:tmp ad.hw int 1 run scoreboard players get #hw {NS}.tmp",
        caller_on,
        f"function {NS}:admin/area_add2 with storage {NS}:tmp ad",
        caller_off,
        reopen,
    ])
    pack.fn("admin/area_add2", f"$execute align xyz positioned ~-$(hw) ~-1 ~-$(hw) summon minecraft:marker run function {NS}:admin/area_init")
    pack.fn("admin/area_init", [
        f"tag @s add {NS}.area",
        f"tag @s add {NS}.box",
        *[f"scoreboard players operation @s {NS}.d{a} = #d{a} {NS}.tmp" for a in "xyz"],
        f"scoreboard players set #show_areas {NS}.cfg 1",
        *[l for a in "xyz" for l in (
            f"scoreboard players operation #s{a} {NS}.tmp = #d{a} {NS}.tmp",
            f"scoreboard players add #s{a} {NS}.tmp 1",
            f"execute store result storage {NS}:tmp ad.s{a} int 1 run scoreboard players get #s{a} {NS}.tmp")],
        f"function {NS}:admin/area_init_msg with storage {NS}:tmp ad",
    ])
    pack.fn("admin/area_init_msg", f"$tellraw @a[tag={NS}.caller] " + msg(
        {"text": "전시 구역을 추가했습니다: 가로 $(sx) × 세로 $(sz) × 높이 $(sy) 블록 (테두리 표시 켜짐)", "color": "green"}))
    pack.fn("admin/area_corner1", [
        f"kill @e[type=minecraft:marker,tag={NS}.p1]",
        f"execute align xyz summon minecraft:marker run tag @s add {NS}.p1",
        "tellraw @s " + msg({"text": "꼭짓점 1을 발밑 블록으로 지정했습니다(초록 반짝임). 대각선 반대쪽 끝으로 가서 ‘꼭짓점 2’를 누르세요.", "color": "green"}),
        "tellraw @s " + snbt({"text": "  → 꼭짓점 2 지정하기 (클릭)", "color": "aqua", "underlined": True,
                              "click_event": {"action": "run_command", "command": f"/function {NS}:admin/area_corner2"}}),
        close_dlg,
    ])
    pack.fn("admin/area_corner2", [
        f"execute unless entity @e[type=minecraft:marker,tag={NS}.p1] run return run function {NS}:admin/area_corner_err",
        f"execute align xyz summon minecraft:marker run tag @s add {NS}.p2",
        *[f"execute store result score #{a}1 {NS}.tmp run data get entity @e[type=minecraft:marker,tag={NS}.p1,limit=1] Pos[{i}]" for i, a in enumerate("xyz")],
        *[f"execute store result score #{a}2 {NS}.tmp run data get entity @e[type=minecraft:marker,tag={NS}.p2,limit=1] Pos[{i}]" for i, a in enumerate("xyz")],
        f"kill @e[type=minecraft:marker,tag={NS}.p1]",
        f"kill @e[type=minecraft:marker,tag={NS}.p2]",
        *[l for a in "xyz" for l in (
            f"scoreboard players operation #m{a} {NS}.tmp = #{a}1 {NS}.tmp",
            f"scoreboard players operation #m{a} {NS}.tmp < #{a}2 {NS}.tmp",
            f"scoreboard players operation #d{a} {NS}.tmp = #{a}1 {NS}.tmp",
            f"scoreboard players operation #d{a} {NS}.tmp -= #{a}2 {NS}.tmp",
            f"execute if score #d{a} {NS}.tmp matches ..-1 run scoreboard players operation #d{a} {NS}.tmp *= #cm1 {NS}.stat",
            f"execute store result storage {NS}:tmp ad.{a} int 1 run scoreboard players get #m{a} {NS}.tmp")],
        caller_on,
        f"function {NS}:admin/area_corner_make with storage {NS}:tmp ad",
        caller_off,
        reopen,
    ])
    pack.fn("admin/area_corner_err", [
        "tellraw @s " + msg({"text": "먼저 ‘꼭짓점 1 지정’을 눌러 한쪽 끝을 정하세요.", "color": "red"}),
        reopen,
    ])
    pack.fn("admin/area_corner_make", f"$execute positioned $(x).0 $(y).0 $(z).0 summon minecraft:marker run function {NS}:admin/area_init")
    pack.fn("admin/area_remove", [
        f"tag @e[type=minecraft:marker] remove {NS}.del",
        caller_on,
        f"execute as @e[type=minecraft:marker,tag={NS}.box] at @s run function {NS}:admin/area_remove_chk",
        caller_off,
        f"execute unless entity @e[type=minecraft:marker,tag={NS}.del] run tellraw @s " + msg({"text": "지금 서 있는 곳은 어떤 구역 안도 아닙니다. 지울 구역 안으로 들어가서 누르세요.", "color": "red"}),
        f"execute if entity @e[type=minecraft:marker,tag={NS}.del] run tellraw @s " + msg({"text": "지금 서 있는 전시 구역을 삭제했습니다.", "color": "yellow"}),
        f"kill @e[type=minecraft:marker,tag={NS}.del]",
        reopen,
    ])
    pack.fn("admin/area_remove_chk", [
        *[f"execute store result storage {NS}:tmp rc.d{a} int 1 run scoreboard players get @s {NS}.d{a}" for a in "xyz"],
        f"function {NS}:admin/area_remove_chk2 with storage {NS}:tmp rc",
    ])
    pack.fn("admin/area_remove_chk2", f"$execute if entity @a[tag={NS}.caller,dx=$(dx),dy=$(dy),dz=$(dz)] run tag @s add {NS}.del")
    pack.fn("admin/area_clear", [
        f"kill @e[type=minecraft:marker,tag={NS}.area]",
        f"kill @e[type=minecraft:marker,tag={NS}.p1]",
        "tellraw @s " + msg({"text": "(로딩된) 전시 구역을 모두 삭제했습니다.", "color": "yellow"}),
    ])
    pack.fn("admin/area_list", [
        f"execute unless entity @e[type=minecraft:marker,tag={NS}.area] run tellraw @s " + msg({"text": "설정된 전시 구역이 없습니다. (멀리 있어 로딩되지 않은 구역은 안 보일 수 있어요)", "color": "red"}),
        f"execute if entity @e[type=minecraft:marker,tag={NS}.area] run tellraw @s " + msg({"text": "전시 구역 목록 (좌표 클릭 → 이동 명령 입력):", "color": "yellow"}),
        caller_on,
        f"execute as @e[type=minecraft:marker,tag={NS}.box] run function {NS}:admin/area_print",
        caller_off,
        close_dlg,
    ])
    pack.fn("admin/area_print", [
        *[f"execute store result storage {NS}:tmp ap.{a} int 1 run data get entity @s Pos[{i}]" for i, a in enumerate("xyz")],
        *[l for a in "xyz" for l in (
            f"scoreboard players operation #s{a} {NS}.tmp = @s {NS}.d{a}",
            f"scoreboard players add #s{a} {NS}.tmp 1",
            f"execute store result storage {NS}:tmp ap.s{a} int 1 run scoreboard players get #s{a} {NS}.tmp")],
        f"function {NS}:admin/area_print_msg with storage {NS}:tmp ap",
    ])
    pack.fn("admin/area_print_msg", f"$tellraw @a[tag={NS}.caller] " + snbt([
        {"text": "  - 모서리 ", "color": "gray"},
        {"text": "$(x) $(y) $(z)", "color": "aqua", "underlined": True,
         "click_event": {"action": "suggest_command", "command": "/tp @s $(x) $(y) $(z)"}},
        {"text": "  크기 $(sx)×$(sz), 높이 $(sy)", "color": "gray"}]))
    pack.fn("admin/area_show", f"function {NS}:admin/set_show {{v:1}}")
    pack.fn("admin/area_migrate", f"""
tag @s add {NS}.box
execute store result storage {NS}:tmp mg.r int 1 run scoreboard players get @s {NS}.r
scoreboard players operation @s {NS}.dx = @s {NS}.r
scoreboard players operation @s {NS}.dx *= #c2 {NS}.stat
scoreboard players operation @s {NS}.dy = @s {NS}.dx
scoreboard players operation @s {NS}.dz = @s {NS}.dx
function {NS}:admin/area_migrate2 with storage {NS}:tmp mg
""")
    pack.fn("admin/area_migrate2", "$execute align xyz positioned ~-$(r) ~-$(r) ~-$(r) run tp @s ~ ~ ~")
    pack.fn("admin/confirm_timer_reset", "dialog show @s " + snbt({
        "type": "minecraft:confirmation",
        "title": {"text": "도전 타이머 처음부터", "color": "red"},
        "body": {"type": "minecraft:plain_message", "width": 300,
                 "contents": "‘플레이 시작 후’ 시간을 0부터 다시 셉니다. 이미 기록된 달성 시간은 그대로 남습니다."},
        "yes": cmd_btn("처음부터", f"/function {NS}:admin/timer_reset"),
        "no": btn("취소", T_SETTINGS),
    }))
    pack.fn("admin/timer_reset", [
        f"stopwatch restart {NS}:play",
        "tellraw @a " + msg({"text": "도전 타이머를 처음부터 다시 시작했습니다.", "color": "yellow"}),
        reopen,
    ])

    pack.fn("admin/rescan_items", [
        f"data modify storage {NS}:data found set value {{}}",
        f"scoreboard players set #items {NS}.stat 0",
        f"scoreboard players set #announce_bak {NS}.cfg 0",
        f"scoreboard players operation #announce_bak {NS}.cfg = #announce {NS}.cfg",
        f"scoreboard players set #announce {NS}.cfg 0",
        f"execute as @e[type=#{NS}:frames,tag={NS}.placed] if items entity @s contents * run function {NS}:items/frame_new",
        f"scoreboard players operation #announce {NS}.cfg = #announce_bak {NS}.cfg",
        "tellraw @a " + msg({"text": "아이템 기록을 다시 검사했습니다: ", "color": "yellow"},
                            {"score": {"name": "#items", "objective": f"{NS}.stat"}, "color": "aqua"},
                            {"text": " / ", "color": "gray"},
                            {"score": {"name": "#items_total", "objective": f"{NS}.stat"}, "color": "gray"}),
        reopen,
    ])
    pack.fn("admin/rescan_mobs", [
        f"data modify storage {NS}:data mobs set value {{}}",
        f"scoreboard players set #mobs {NS}.stat 0",
        f"tag @e remove {NS}.mob_seen",
        f"scoreboard players operation #announce_bak {NS}.cfg = #announce {NS}.cfg",
        f"scoreboard players set #announce {NS}.cfg 0",
        f"execute as @e[type=minecraft:marker,tag={NS}.box] at @s run function {NS}:mobs/scan_area",
        f"scoreboard players operation #announce {NS}.cfg = #announce_bak {NS}.cfg",
        "tellraw @a " + msg({"text": "몹 기록을 다시 검사했습니다: ", "color": "yellow"},
                            {"score": {"name": "#mobs", "objective": f"{NS}.stat"}, "color": "aqua"},
                            {"text": " / ", "color": "gray"},
                            {"score": {"name": "#mobs_total", "objective": f"{NS}.stat"}, "color": "gray"}),
        reopen,
    ])
    pack.fn("admin/uninstall", [
        f"kill @e[type=minecraft:marker,tag={NS}.area]",
        f"tag @e remove {NS}.mob_seen",
        f"schedule clear {NS}:slow",
        f"schedule clear {NS}:draw",
        f"kill @e[type=minecraft:marker,tag={NS}.p1]",
        f"execute if score #pt_tab {NS}.cfg matches 1 run scoreboard objectives setdisplay list",
        *[f"scoreboard objectives remove {NS}.{o}" for o in ("dx", "dy", "dz", "pt", "pth", "ptm", "got", "left", "li", "lm", "ses", "pid", "pb", "day")],
        f"scoreboard objectives remove {NS}",
        f"scoreboard objectives remove {NS}.stat",
        f"scoreboard objectives remove {NS}.adv",
        f"scoreboard objectives remove {NS}.cfg",
        f"scoreboard objectives remove {NS}.tmp",
        f"scoreboard objectives remove {NS}.r",
        "tellraw @s " + msg({"text": "점수판/구역을 정리했습니다. 이제 ", "color": "yellow"},
                            {"text": f"/datapack disable \"file/{PACK_NAME}.zip\"", "color": "aqua"},
                            {"text": " 를 실행하세요. (기록은 storage 에 남아 있어 다시 설치하면 복구됩니다)", "color": "yellow"}),
    ])
    help_lines = [
        ("/trigger museum", "메뉴 열기 (누구나)"),
        (f"/function {NS}:search/run {{q:\"다이아\"}}", "이름 검색 (채팅으로)"),
        (f"/function {NS}:admin/toggle_shared", "발전과제 공유 모드 켜기/끄기"),
        (f"/function {NS}:admin/team_reset", "공유 모드에 저장된 발전과제 기록 지우기"),
        (f"/function {NS}:admin/area_add {{w:40,h:20}}", "현재 위치 중심으로 직육면체 구역 추가 (w=가로세로, h=높이)"),
        (f"/function {NS}:admin/area_corner1", "꼭짓점 1 지정 (발밑 블록)"),
        (f"/function {NS}:admin/area_corner2", "꼭짓점 2 지정 → 두 꼭짓점 사이를 구역으로"),
        (f"/function {NS}:admin/area_list", "전시 구역 목록"),
        (f"/function {NS}:admin/toggle_show", "구역 테두리 표시 켜기/끄기 (켜면 끌 때까지 계속)"),
        (f"/function {NS}:admin/area_remove", "지금 서 있는 구역 삭제"),
        (f"/function {NS}:admin/toggle_pttab", "탭 목록 플레이타임 켜기/끄기"),
        (f"/function {NS}:admin/timer_reset", "도전 타이머 처음부터"),
        (f"/function {NS}:admin/area_clear", "모든 구역 삭제"),
        (f"/function {NS}:admin/toggle_name", "몹 이름표 필수 켜기/끄기"),
        (f"/function {NS}:admin/toggle_announce", "새 전시 알림 켜기/끄기"),
        (f"/function {NS}:admin/unmark {{id:\"minecraft:elytra\"}}", "아이템 기록 하나 취소"),
        (f"/function {NS}:admin/rescan_items", "아이템 기록 재검사"),
        (f"/function {NS}:admin/rescan_mobs", "몹 기록 재검사"),
        (f"/function {NS}:admin/uninstall", "제거 준비"),
    ]
    pack.fn("admin/help", ["tellraw @s " + msg({"text": "관리자 명령어 (클릭하면 입력됩니다)", "color": "yellow"})] + [
        "tellraw @s " + snbt([{"text": "  " + c, "color": "aqua", "click_event": {"action": "suggest_command", "command": c}},
                               {"text": "  " + d, "color": "gray"}]) for c, d in help_lines])

    # ---------------- generated data
    bars = [{"f": "■" * i, "e": "■" * (10 - i)} for i in range(11)]
    init = [f"data modify storage {NS}:data bars set value {snbt(bars)}",
            f"data modify storage {NS}:data item_index set value {{}}",
            f"execute unless data storage {NS}:data found run data modify storage {NS}:data found set value {{}}",
            f"execute unless data storage {NS}:data mobs run data modify storage {NS}:data mobs set value {{}}"]
    for i in range(0, len(items), 100):
        chunk = {x["id"]: {"n": x["n"], "k": x["k"], "k0": x["k0"], "p": x["p"], "id": x["id"]} for x in items[i:i + 100]}
        init.append(f"data modify storage {NS}:data item_index merge value {snbt(chunk)}")
    init += [f"scoreboard players set #items_total {NS}.stat {len(items)}",
             f"scoreboard players set #mobs_total {NS}.stat {len(mobs)}",
             f"scoreboard players set #adv_total {NS}.stat {len(advs)}"]
    # 1.1.2 까지 이름 구분 없이 저장된 달성 기록을 새 이름으로 바꾼다.
    # data modify 는 list[{조건}] 에 맞는 것이 없으면 빈 항목을 새로 만들어 버리므로 (1.1.3 의 버그) 반드시 if data 로 먼저 확인한다.
    old = lambda x: f'storage {NS}:log list[{{item:{{id:"{x["id"]}"}},description:{{contents:[{{translate:"{x["k0"]}"}}]}}}}]'
    init += [f'execute if data {old(x)} run data modify {old(x)}.description.contents[1].translate set value "{x["k"]}"'
             for x in items if x["k"] != x["k0"]]
    pack.fn("gen/init_data", init)

    pack.fn("gen/recount_items", [f"scoreboard players set #items {NS}.stat 0"] + [
        f'execute if data storage {NS}:data found."{x["id"]}" run scoreboard players add #items {NS}.stat 1' for x in items])
    pack.fn("gen/recount_mobs", [f"scoreboard players set #mobs {NS}.stat 0"] + [
        f'execute if data storage {NS}:data mobs."{x["id"]}" run scoreboard players add #mobs {NS}.stat 1' for x in mobs])

    pack.fn("gen/item_list", [
        f'execute unless data storage {NS}:data found."{x["id"]}" run data modify storage {NS}:tmp list append value ' + snbt({
            "type": "minecraft:item", "item": {"id": x["id"]},
            "description": {"contents": [{"text": f"#{x['n']}  ", "color": "gray"},
                                         *([{"text": x["p"], "color": "white"}] if x["p"] else []),
                                         {"translate": x["k"], "fallback": short(x["id"]), "color": "white"}], "width": 250},
            "show_tooltip": True}) for x in items])

    pack.fn("gen/mob_list", [
        f'execute unless data storage {NS}:data mobs."{x["id"]}" run data modify storage {NS}:tmp list append value ' + snbt({
            "type": "minecraft:item", "item": {"id": x["icon"]},
            "description": {"contents": [{"text": f"#{x['n']}  ", "color": "gray"},
                                         {"translate": x["k"], "fallback": short(x["id"]), "color": "white"}], "width": 250},
            "show_tooltip": False}) for x in mobs])

    pack.fn("gen/mob_identify", [
        f'execute if entity @s[type={x["id"]}] run return run function {NS}:mobs/found ' + snbt({"id": x["id"], "n": x["n"], "k": x["k"], "icon": x["icon"]})
        for x in mobs])

    frame_color = {"task": "yellow", "goal": "aqua", "challenge": "light_purple"}
    adv_list, adv_count, adv_sync, adv_sync_c = [], [f"scoreboard players set @s {NS}.adv 0"], [], []
    for a in advs:
        d = a["display"]
        title = dict(d["title"]) if isinstance(d["title"], dict) else {"text": str(d["title"])}
        title["color"] = frame_color.get(d.get("frame", "task"), "yellow")
        desc = dict(d["description"]) if isinstance(d["description"], dict) else {"text": str(d["description"])}
        desc["color"] = "gray"
        tab = dict(m["tab_title"].get(a["tab"], {"text": a["tab"]}))
        tab["color"] = "dark_gray"
        contents = [{"text": "["}, tab, {"text": "] ", "color": "dark_gray"}, title, {"text": "  "}, desc]
        if a["detail"]:
            contents.append({"text": "  (세부 진행도 있음)", "color": "dark_aqua"})
        contents[0]["color"] = "dark_gray"
        sel = f"advancements={{{a['id']}=true}}"
        adv_list.append(f"execute unless entity @s[{sel}] run data modify storage {NS}:tmp list append value " + snbt({
            "type": "minecraft:item", "item": d["icon"],
            "description": {"contents": contents, "width": 300}, "show_tooltip": False}))
        adv_count.append(f"execute if entity @s[{sel}] run scoreboard players add @s {NS}.adv 1")
        tkey = d["title"].get("translate", a["id"]) if isinstance(d["title"], dict) else a["id"]
        adv_sync.append(f'execute unless data storage {NS}:data team.a."{a["id"]}" if entity @a[{sel},limit=1] '
                        f'run function {NS}:adv/team_add {snbt({"id": a["id"], "t": tkey})}')
        adv_sync_c.append(f'execute if data storage {NS}:data team.a."{a["id"]}" as @a[advancements={{{a["id"]}=false}}] '
                          f'run function {NS}:adv/give {snbt({"id": a["id"], "k": tkey})}')
        if a["sync_criteria"]:
            for c in a["criteria"]:
                pred = adv_pred(a["id"], c)
                key = f'team.c."{a["id"]}|{c}"'
                adv_sync.append(f"execute unless data storage {NS}:data {key} as @a if predicate {snbt(pred)} "
                                f"run data modify storage {NS}:data {key} set value 1b")
                # 과제 전체가 이미 공유됐으면 위의 give 가 처리하므로 조건 단위는 건너뛴다
                adv_sync_c.append(f'execute unless data storage {NS}:data team.a."{a["id"]}" if data storage {NS}:data {key} '
                                  f"as @a unless predicate {snbt(pred)} run function {NS}:adv/give_c {snbt({'id': a['id'], 'c': c, 'k': tkey})}")
    pack.fn("gen/adv_list", adv_list)
    log_adv = []
    for a in advs:
        t = a["display"]["title"]
        tkey2 = t.get("translate", a["id"]) if isinstance(t, dict) else a["id"]
        rec = {"t": "a", "id": a["id"], "k": tkey2, "item": a["display"]["icon"], "label": "발전과제"}
        log_adv.append(f'execute unless data storage {NS}:log map."a:{a["id"]}" if entity @a[advancements={{{a["id"]}=true}},limit=1] run function {NS}:log/record_with {snbt(rec)}')
    pack.fn("gen/log_adv", log_adv)
    backfill = []
    for x in items:
        rec = {"t": "i", "id": x["id"], "k": x["k"], "item": {"id": x["id"]}, "label": f"아이템 #{x['n']}  {x['p']}"}
        backfill.append(f'execute if data storage {NS}:data found."{x["id"]}" run function {NS}:log/record_with {snbt(rec)}')
    for x in mobs:
        rec = {"t": "m", "id": x["id"], "k": x["k"], "item": {"id": x["icon"]}, "label": f"몹 #{x['n']}  "}
        backfill.append(f'execute if data storage {NS}:data mobs."{x["id"]}" run function {NS}:log/record_with {snbt(rec)}')
    backfill.append(f"function {NS}:gen/log_adv")
    pack.fn("gen/log_backfill", backfill)
    pack.fn("gen/adv_count", adv_count)
    pack.fn("gen/team_collect", adv_sync)
    pack.fn("gen/team_give", adv_sync_c)

    dispatch = []
    for i, a in enumerate(detail_advs):
        k = i + 1
        dispatch.append(f"execute if score #k {NS}.tmp matches {k} run return run function {NS}:gen/detail/{k}")
        lines = [f'data modify storage {NS}:tmp list set value [{{text:""}}]']
        for c in a["criteria"]:
            pred = adv_pred(a["id"], c)
            lab = criterion_label(a, c, lang)
            lab["color"] = "white"
            lab["extra"] = [{"text": "   ", "color": "gray"}]
            lines.append(f"execute unless predicate {snbt(pred)} run data modify storage {NS}:tmp list append value {snbt(lab)}")
        title = dict(a["display"]["title"])
        title["color"] = "gold"
        lines.append(f"data modify storage {NS}:tmp dt set value {snbt({'title': title, 'total': len(a['criteria'])})}")
        lines.append(f"function {NS}:ui/detail_show")
        pack.fn(f"gen/detail/{k}", lines)
    dispatch.append(f"function {NS}:ui/detail_menu")
    pack.fn("gen/detail_dispatch", dispatch)

    generate_search(m, pack)
    return items, mobs, advs, detail_advs


def generate_search(m, pack):
    import hashlib
    import re
    ko, lang = m["ko"], m["lang"]
    entries, idx = {}, {}

    def add_entry(ref, t, rid, k, item, label, tooltip, k0=None):
        en = lang.get(k, short(rid))
        entries[str(ref)] = {"t": t, "id": rid, "k": k, "fb": en.replace('"', "'"), "item": item,
                             "label": label, "tt": "true" if tooltip else "false"}
        names = set()
        for kn in {ko.get(q, "").replace(" ", "").lower() for q in (k, k0 or k)}:
            for i in range(len(kn)):
                for j in range(i + 1, min(len(kn), i + 12) + 1):
                    names.add(kn[i:j])
        for tok in re.split(r"[\s_\-'.:]+", (en + " " + short(rid)).lower()):
            for j in range(2, len(tok) + 1):
                names.add(tok[:j])
        for whole in (re.sub(r"[\s_\-'.:]+", "", en.lower()), short(rid).replace("_", "")):
            for j in range(2, len(whole) + 1):
                names.add(whole[:j])
        # 초성: 단어 시작마다 최대 5글자 (예: 다이아몬드 곡괭이 → ㄷㅇㅇㅁㄷ…, ㄱㄱㅇ)
        for q in {k, k0 or k}:
            words = [w for w in ko.get(q, "").split(" ") if w]
            cho_s, starts = "", []
            for w in words:
                starts.append(len(cho_s))
                for ch in w:
                    if "가" <= ch <= "힣":
                        cho_s += CHO[(ord(ch) - 0xAC00) // 588]
            for st in starts:
                for j in range(st + 1, min(len(cho_s), st + 5) + 1):
                    names.add(cho_s[st:j])
        for s in names:
            if '"' in s or "\\" in s:
                continue
            idx.setdefault(s, []).append(ref)
    for x in m["items"]:
        add_entry(x["n"], "i", x["id"], x["k"], {"id": x["id"]}, f"#{x['n']}" + (f"  {x['p']}" if x["p"] else ""), True, x["k0"])
    for x in m["mobs"]:
        add_entry(10000 + x["n"], "m", x["id"], x["k"], {"id": x["icon"]}, f"몹 #{x['n']}", False)
    for i, a in enumerate(m["advs"]):
        t = a["display"]["title"]
        k = t.get("translate", a["id"]) if isinstance(t, dict) else a["id"]
        add_entry(20000 + i + 1, "a", a["id"], k, a["display"]["icon"], "발전과제", False)

    body = {"idx": {k: sorted(set(v)) for k, v in idx.items()}, "e": entries}
    digest = hashlib.sha1(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
    lines = [f'execute if data storage {NS}:search {{v:"{digest}"}} run return 0',
             f"data modify storage {NS}:search idx set value {{}}",
             f"data modify storage {NS}:search e set value {{}}",
             f"data modify storage {NS}:search cho set value {snbt([''] + list(CHO))}",
             f"data modify storage {NS}:search lower set value {snbt({c: c.lower() for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'})}"]

    def ia(v):
        return "[I;" + ",".join(str(x) for x in v) + "]"
    keys = sorted(body["idx"])
    for i in range(0, len(keys), 400):
        part = ",".join(f"{json.dumps(k, ensure_ascii=False)}:{ia(body['idx'][k])}" for k in keys[i:i + 400])
        lines.append(f"data modify storage {NS}:search idx merge value {{{part}}}")
    ek = sorted(entries, key=int)
    for i in range(0, len(ek), 200):
        lines.append(f"data modify storage {NS}:search e merge value {snbt({k: entries[k] for k in ek[i:i + 200]})}")
    lines.append(f'data modify storage {NS}:search v set value "{digest}"')
    pack.fn("gen/search_index", lines)

    # 검색 창 (입력칸)
    pack.fn("ui/search", "dialog show @s " + snbt({
        "type": "minecraft:confirmation",
        "title": {"text": "이름 검색", "color": "gold"},
        "body": {"type": "minecraft:plain_message", "width": 300, "contents": [
            {"text": "아이템·몹·발전과제 이름의 일부를 입력하세요.\n", "color": "white"},
            {"text": "예: 다이아, 구리, 유황, 좀비, diamond\n", "color": "gray"},
            {"text": "※ 글자 검색은 OP(치트) 권한이 필요합니다. 권한이 없으면 메뉴의 ‘이름 검색’(초성)을 쓰세요.", "color": "dark_gray"}]},
        "inputs": [{"type": "minecraft:text", "key": "q", "label": "검색어", "width": 250, "max_length": 32}],
        "yes": {"label": "검색", "action": {"type": "minecraft:dynamic/run_command",
                                             "template": f'/function {NS}:search/run {{q:"$(q)"}}'}},
        "no": btn("취소", T_MENU),
    }))

    pack.fn("search/run", f"""
$data modify storage {NS}:tmp sq set value {{raw:"$(q)",out:""}}
execute store result score #ql {NS}.tmp run data get storage {NS}:tmp sq.raw
scoreboard players set #qi {NS}.tmp 0
function {NS}:search/norm
data modify storage {NS}:tmp res set value []
execute unless data storage {NS}:tmp sq{{out:""}} run function {NS}:search/lookup with storage {NS}:tmp sq
function {NS}:search/show
""")
    pack.fn("search/norm", f"""
execute if score #qi {NS}.tmp >= #ql {NS}.tmp run return 0
execute store result storage {NS}:tmp sq.i int 1 run scoreboard players get #qi {NS}.tmp
scoreboard players add #qi {NS}.tmp 1
execute store result storage {NS}:tmp sq.j int 1 run scoreboard players get #qi {NS}.tmp
function {NS}:search/norm_char with storage {NS}:tmp sq
function {NS}:search/norm
""")
    pack.fn("search/norm_char", f"""
$data modify storage {NS}:tmp sq.c set string storage {NS}:tmp sq.raw $(i) $(j)
execute if data storage {NS}:tmp sq{{c:" "}} run return 0
data modify storage {NS}:tmp sq.lc set from storage {NS}:tmp sq.c
function {NS}:search/norm_lower with storage {NS}:tmp sq
function {NS}:search/norm_cat with storage {NS}:tmp sq
""")
    pack.fn("search/norm_lower", f'$data modify storage {NS}:tmp sq.lc set from storage {NS}:search lower."$(c)"')
    pack.fn("search/norm_cat", f'$data modify storage {NS}:tmp sq.out set value "$(out)$(lc)"')
    pack.fn("search/lookup", f'$data modify storage {NS}:tmp res set from storage {NS}:search idx."$(out)"')
    header = {"type": "minecraft:plain_message", "width": 320, "contents": [
        {"text": "결과 $(len)개  ", "color": "yellow"}, {"text": "✔ 완료  ", "color": "green"},
        {"text": "✘ 남음     ", "color": "red"}] + nav_links()}
    pack.fn("search/show", f"""
execute store result score #len {NS}.tmp run data get storage {NS}:tmp res
scoreboard players operation #end {NS}.tmp = #len {NS}.tmp
execute if score #end {NS}.tmp matches {SEARCH_MAX + 1}.. run scoreboard players set #end {NS}.tmp {SEARCH_MAX}
data modify storage {NS}:tmp pg set value {{}}
data modify storage {NS}:tmp pg.q set from storage {NS}:tmp sq.raw
execute store result storage {NS}:tmp pg.len int 1 run scoreboard players get #len {NS}.tmp
function {NS}:search/header with storage {NS}:tmp pg
scoreboard players set #i {NS}.tmp 0
function {NS}:search/loop
execute if score #len {NS}.tmp matches 0 run data modify storage {NS}:tmp pg.body append value {{type:"minecraft:plain_message",width:300,contents:{{text:"검색 결과가 없습니다. 더 짧게, 띄어쓰기 없이 입력해 보세요.",color:"gray"}}}}
execute if score #len {NS}.tmp matches {SEARCH_MAX + 1}.. run data modify storage {NS}:tmp pg.body append value {{type:"minecraft:plain_message",width:300,contents:{{text:"결과가 많아 앞의 {SEARCH_MAX}개만 표시했습니다. 더 자세히 입력해 보세요.",color:"gray"}}}}
function {NS}:search/show_dialog with storage {NS}:tmp pg
""")
    pack.fn("search/header", f"$data modify storage {NS}:tmp pg.body set value [{snbt(header)}]")

    # ---------------- 초성 검색 (OP 불필요: 모든 입력을 /trigger 숫자로 주고받음)
    decode = [f"data modify storage {NS}:tmp pg set value {{}}",
              f"scoreboard players operation #S {NS}.tmp = #v {NS}.tmp",
              f"scoreboard players remove #S {NS}.tmp {T_CHO}",
              f"scoreboard players set #L {NS}.tmp 0",
              f"scoreboard players set #wl {NS}.tmp {CHO_W[0] * 20}",
              f'data modify storage {NS}:tmp sq set value {{raw:"",out:""}}']
    for w in CHO_W:
        decode += [
            f"scoreboard players operation #c {NS}.tmp = #S {NS}.tmp",
            f"scoreboard players set #k {NS}.tmp {w}",
            f"scoreboard players operation #c {NS}.tmp /= #k {NS}.tmp",
            f"scoreboard players set #k {NS}.tmp 20",
            f"scoreboard players operation #c {NS}.tmp %= #k {NS}.tmp",
            f"execute if score #c {NS}.tmp matches 1.. run scoreboard players set #wl {NS}.tmp {w}",
            f"execute if score #c {NS}.tmp matches 1.. run scoreboard players add #L {NS}.tmp 1",
            f"execute if score #c {NS}.tmp matches 1.. run function {NS}:cho/addch",
        ]
    for i, w in enumerate(CHO_W):
        decode.append(f"execute if score #L {NS}.tmp matches {i} run scoreboard players set #wn {NS}.tmp {w}")
    decode += [
        # 지우기(⌫): 마지막 글자 자리를 0으로
        f"scoreboard players operation #bk {NS}.tmp = #S {NS}.tmp",
        f"scoreboard players operation #k {NS}.tmp = #wl {NS}.tmp",
        f"scoreboard players set #t {NS}.tmp 20",
        f"execute if score #L {NS}.tmp matches 1.. run scoreboard players operation #k {NS}.tmp *= #t {NS}.tmp",
        f"scoreboard players operation #bk {NS}.tmp /= #k {NS}.tmp",
        f"scoreboard players operation #bk {NS}.tmp *= #k {NS}.tmp",
        f"scoreboard players add #bk {NS}.tmp {T_CHO}",
        f"execute store result storage {NS}:tmp pg.bk int 1 run scoreboard players get #bk {NS}.tmp",
        f"scoreboard players operation #base {NS}.tmp = #S {NS}.tmp",
        f"scoreboard players add #base {NS}.tmp {T_CHO}",
        f'data modify storage {NS}:tmp kb set value [{{text:""}}]',
        f"function {NS}:gen/cho_keys",
        f"data modify storage {NS}:tmp res set value []",
        f'execute unless data storage {NS}:tmp sq{{out:""}} run function {NS}:search/lookup with storage {NS}:tmp sq',
        f"function {NS}:cho/show",
    ]
    pack.fn("cho/open", decode)
    pack.fn("cho/addch", f"""
execute store result storage {NS}:tmp sq.ci int 1 run scoreboard players get #c {NS}.tmp
function {NS}:cho/addch2 with storage {NS}:tmp sq
""")
    pack.fn("cho/addch2", f"""
$data modify storage {NS}:tmp sq.lc set from storage {NS}:search cho[$(ci)]
function {NS}:search/norm_cat with storage {NS}:tmp sq
""")
    keys = [f"execute if score #L {NS}.tmp matches 5.. run return 0",
            f"scoreboard players operation #t {NS}.tmp = #base {NS}.tmp"]
    for ch in CHO:
        keys += [f"scoreboard players operation #t {NS}.tmp += #wn {NS}.tmp",
                 f"execute store result storage {NS}:tmp kp.v int 1 run scoreboard players get #t {NS}.tmp",
                 f'data modify storage {NS}:tmp kp.ch set value "{ch}"',
                 f"function {NS}:cho/key with storage {NS}:tmp kp"]
    pack.fn("gen/cho_keys", keys)
    pack.fn("cho/key", f"$data modify storage {NS}:tmp kb append value " + snbt(
        {"text": " $(ch) ", "color": "aqua", "bold": True,
         "click_event": {"action": "run_command", "command": f"/trigger {NS} set $(v)"},
         "hover_event": {"action": "show_text", "value": "‘$(ch)’ 추가"}}))

    def link2(label, value, color="aqua"):
        return {"text": label, "color": color, "underlined": True,
                "click_event": {"action": "run_command", "command": f"/trigger {NS} set {value}"}}
    pack.fn("cho/show", f"""
execute store result score #len {NS}.tmp run data get storage {NS}:tmp res
scoreboard players operation #end {NS}.tmp = #len {NS}.tmp
execute if score #end {NS}.tmp matches {SEARCH_MAX + 1}.. run scoreboard players set #end {NS}.tmp {SEARCH_MAX}
data modify storage {NS}:tmp pg.q set from storage {NS}:tmp sq.out
execute if data storage {NS}:tmp sq{{out:""}} run data modify storage {NS}:tmp pg.q set value "(아직 없음)"
execute store result storage {NS}:tmp pg.len int 1 run scoreboard players get #len {NS}.tmp
data modify storage {NS}:tmp pg.kb set from storage {NS}:tmp kb
function {NS}:cho/header with storage {NS}:tmp pg
execute if score #L {NS}.tmp matches 5.. run data modify storage {NS}:tmp pg.body insert 2 value {{type:"minecraft:plain_message",width:320,contents:{{text:"초성은 5글자까지 입력할 수 있어요. ⌫ 로 지우세요.",color:"gray"}}}}
scoreboard players set #i {NS}.tmp 0
function {NS}:search/loop
execute if data storage {NS}:tmp sq{{out:""}} run data modify storage {NS}:tmp pg.body append value {{type:"minecraft:plain_message",width:320,contents:{{text:"찾을 이름의 초성(첫 자음)을 차례로 누르세요.  예) 다이아몬드 → ㄷ ㅇ ㅇ,  유황 → ㅇ ㅎ,  곡괭이 → ㄱ ㄱ ㅇ",color:"gray"}}}}
execute unless data storage {NS}:tmp sq{{out:""}} if score #len {NS}.tmp matches 0 run data modify storage {NS}:tmp pg.body append value {{type:"minecraft:plain_message",width:300,contents:{{text:"결과가 없습니다. ⌫ 로 한 글자 지워 보세요.",color:"gray"}}}}
execute if score #len {NS}.tmp matches {SEARCH_MAX + 1}.. run data modify storage {NS}:tmp pg.body append value {{type:"minecraft:plain_message",width:300,contents:{{text:"결과가 많아 앞의 {SEARCH_MAX}개만 표시했습니다. 초성을 더 눌러 좁혀 보세요.",color:"gray"}}}}
function {NS}:cho/show_dialog with storage {NS}:tmp pg
""")
    cho_head = [
        {"type": "minecraft:plain_message", "width": 320, "contents": [
            {"text": "입력: ", "color": "gray"}, {"text": "$(q)", "color": "yellow", "bold": True},
            {"text": "     결과 $(len)개  ", "color": "gray"}, {"text": "✔ 완료 ", "color": "green"}, {"text": "✘ 남음", "color": "red"}]},
        {"type": "minecraft:plain_message", "width": 320, "contents": "$(kb)"},
        {"type": "minecraft:plain_message", "width": 320, "contents": [
            {"text": ""}, link2("처음부터", T_CHO), {"text": "   "}, link2("글자로 검색 (OP)", T_SEARCH),
            {"text": "   "}, link2("메뉴", T_MENU), {"text": "   "}, link2("닫기", T_CLOSE, "gray")]},
    ]
    pack.fn("cho/header", f"$data modify storage {NS}:tmp pg.body set value "
            + snbt(cho_head).replace('"contents":"$(kb)"', '"contents":$(kb)'))
    pack.fn("cho/show_dialog", "$dialog show @s " + snbt({
        "type": "minecraft:confirmation",
        "title": {"text": "이름 검색 (초성)", "color": "gold"},
        "body": "$(body)",
        "yes": {"label": "⌫ 한 글자 지우기", "action": {"type": "run_command", "command": f"/trigger {NS} set $(bk)"}},
        "no": btn("메뉴", T_MENU),
    }).replace('"body":"$(body)"', '"body":$(body)'))
    pack.fn("search/loop", f"""
execute if score #i {NS}.tmp >= #end {NS}.tmp run return 0
execute store result storage {NS}:tmp a.i int 1 run scoreboard players get #i {NS}.tmp
function {NS}:search/take with storage {NS}:tmp a
scoreboard players add #i {NS}.tmp 1
function {NS}:search/loop
""")
    pack.fn("search/take", f"""
$execute store result storage {NS}:tmp a.r int 1 run data get storage {NS}:tmp res[$(i)]
function {NS}:search/entry with storage {NS}:tmp a
""")
    pack.fn("search/entry", f"""
$data modify storage {NS}:tmp cur set from storage {NS}:search e."$(r)"
data modify storage {NS}:tmp cur.mark set value "✘"
data modify storage {NS}:tmp cur.mc set value "red"
execute if data storage {NS}:tmp cur{{t:"i"}} run function {NS}:search/st_item with storage {NS}:tmp cur
execute if data storage {NS}:tmp cur{{t:"m"}} run function {NS}:search/st_mob with storage {NS}:tmp cur
execute if data storage {NS}:tmp cur{{t:"a"}} run function {NS}:search/st_adv with storage {NS}:tmp cur
data modify storage {NS}:tmp cur.when set value ""
function {NS}:search/when with storage {NS}:tmp cur
function {NS}:search/append with storage {NS}:tmp cur
""")
    # 실제 날짜가 있으면 날짜로, 없으면(예전 기록) 플레이 시작 후 시간으로
    pack.fn("search/when", [
        f'$data modify storage {NS}:tmp cur.when set from storage {NS}:log map."$(t):$(id)".s',
        f'$execute if data storage {NS}:log map."$(t):$(id)".dt unless data storage {NS}:log map."$(t):$(id)"{{dt:""}} '
        f'run data modify storage {NS}:tmp cur.when set from storage {NS}:log map."$(t):$(id)".dt',
    ])
    done = f'data modify storage {NS}:tmp cur merge value {{mark:"✔",mc:"green"}}'
    pack.fn("search/st_item", f'$execute if data storage {NS}:data found."$(id)" run {done}')
    pack.fn("search/st_mob", f'$execute if data storage {NS}:data mobs."$(id)" run {done}')
    pack.fn("search/st_adv", f"$execute if entity @s[advancements={{$(id)=true}}] run {done}")
    pack.fn("search/append", "$data modify storage " + NS + ":tmp pg.body append value " + snbt({
        "type": "minecraft:item", "item": "$(item)",
        "description": {"contents": [{"text": "$(mark) ", "color": "$(mc)", "bold": True},
                                     {"text": "$(label)  ", "color": "gray"},
                                     {"translate": "$(k)", "fallback": "$(fb)", "color": "white"},
                                     {"text": "   $(when)", "color": "dark_aqua"}], "width": 300},
        "show_tooltip": "$(tt)"}).replace('"item":"$(item)"', '"item":$(item)').replace('"show_tooltip":"$(tt)"', '"show_tooltip":$(tt)'))
    pack.fn("search/show_dialog", "$dialog show @s " + snbt({
        "type": "minecraft:confirmation",
        "title": {"text": "‘$(q)’ 검색 결과", "color": "gold"},
        "body": "$(body)",
        "yes": btn("다시 검색", T_SEARCH),
        "no": btn("메뉴", T_MENU),
    }).replace('"body":"$(body)"', '"body":$(body)'))


def write_checklists(m, dist):
    with open(os.path.join(dist, "checklist_items.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["번호", "아이템 ID", "영어 이름"])
        for x in m["items"]:
            w.writerow([x["n"], x["id"], x["en"]])
    with open(os.path.join(dist, "checklist_mobs.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["번호", "엔티티 ID", "영어 이름"])
        for x in m["mobs"]:
            w.writerow([x["n"], x["id"], x["en"]])
    lang = m["lang"]
    with open(os.path.join(dist, "checklist_advancements.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["탭", "발전과제 ID", "영어 이름", "설명"])
        for a in m["advs"]:
            t = a["display"]["title"]
            dsc = a["display"]["description"]
            w.writerow([a["tab"], a["id"],
                        lang.get(t.get("translate", ""), str(t)) if isinstance(t, dict) else t,
                        lang.get(dsc.get("translate", ""), str(dsc)) if isinstance(dsc, dict) else dsc])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jar", default=os.path.join(ROOT, "tools", "server", "server.jar"))
    ap.add_argument("--version", default=None, help='예: 26.4 또는 latest — 모장 공식 서버에서 server.jar 를 자동으로 받음')
    ap.add_argument("--java", default=None)
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
    args = ap.parse_args()
    if args.version:
        args.jar = download_server(args.version)
    if not os.path.exists(args.jar):
        sys.exit(f"server.jar 를 찾을 수 없습니다: {args.jar}")
    java = args.java or find_java()

    ver, out, lang = extract(args.jar, java)
    print(f"[2/3] 목록 정리 중 (MC {ver['id']}, data pack format {ver['pack_version']['data_major']}.{ver['pack_version']['data_minor']})")
    m = build_model(ver, out, lang)
    m["ko"] = load_ko(ver["id"])
    disambiguate(m)
    os.makedirs(args.out, exist_ok=True)
    pack = Pack(os.path.join(args.out, PACK_NAME))
    items, mobs, advs, detail = generate(m, pack)
    for p in list(pack.files):
        if p.endswith(".mcfunction"):
            pack.files[p] = pack.files[p].replace('dialog show @s {"type":', 'dialog show @s {"after_action":"none","pause":false,"type":')
        elif "/dialog/" in p:
            d = json.loads(pack.files[p])
            d["after_action"] = "none"
            d["pause"] = False
            pack.files[p] = json.dumps(d, ensure_ascii=False, indent=2) + "\n"
    pack.write()
    zpath = os.path.join(args.out, PACK_NAME + ".zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p, c in sorted(pack.files.items()):
            z.writestr(p, c)
    try:
        write_checklists(m, args.out)
    except PermissionError as e:
        print(f"      ! CSV 목록을 쓰지 못했습니다 (엑셀 등에서 열려 있음): {e.filename}")
    print(f"[3/3] 완료: 아이템 {len(items)}개 · 몹 {len(mobs)}종 · 발전과제 {len(advs)}개 (세부 진행도 {len(detail)}개)")
    print(f"      → {pack.root}")
    print(f"      → {zpath}")


if __name__ == "__main__":
    main()
