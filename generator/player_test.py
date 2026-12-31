"""
실제로 접속하는 테스트 플레이어(봇)로 데이터팩을 검사합니다. 버전 업데이트 후 test.bat 다음에 실행하세요.
  python player_test.py            → dist 의 데이터팩으로 전체 검사
  python player_test.py 팩.zip     → 다른 zip 으로 검사
  python player_test.py 팩.zip --jar=../tools/server/26.3/server.jar  → 다른 게임 버전 서버로 검사

- 서버는 이 PC(127.0.0.1)에서만 접속할 수 있게 켭니다. 봇 접속을 위해 정품 인증은 끕니다(테스트 전용 월드).
- tools/testserver/eula.txt 에 사용자가 직접 eula=true 를 적어 두어야 실행됩니다.
- 패킷 번호와 프로토콜 버전은 tools/server/server.jar 와 그 데이터 생성 결과에서 읽습니다.
  새 버전에서 봇이 접속하다 끊기면(Failed to decode packet ...) 그 패킷 형식이 바뀐 것이니 Bot.on 을 고치세요.
"""
import glob, json, os, queue, re, shutil, socket, struct, subprocess, sys, threading, time, uuid, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRV = os.path.join(ROOT, "tools", "testserver")
JAR = next((os.path.abspath(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--jar=")), os.path.join(ROOT, "tools", "server", "server.jar"))
sys.argv = [a for a in sys.argv if not a.startswith("--jar=")]
VER = json.loads(zipfile.ZipFile(JAR).read("version.json"))
OUT = os.path.join(ROOT, "tools", "cache", VER["id"], "out")
PACK = next((a for a in sys.argv[1:] if not a.startswith("--")), None) or os.path.join(ROOT, "dist", "Complete Collection.zip")
PK = json.load(open(os.path.join(OUT, "reports", "packets.json")))
REG = json.load(open(os.path.join(OUT, "reports", "registries.json")))
FRAME = REG["minecraft:entity_type"]["entries"]["minecraft:item_frame"]["protocol_id"]
PORT = 25599
# 서로 관계없는 세 부분을 각자의 서버(폴더·포트)에서 동시에 검사한다. --part=N 은 내부용.
PART = next((int(a.split("=")[1]) for a in sys.argv if a.startswith("--part=")), 0)
EULA = os.path.join(SRV, "eula.txt")
if PART > 1:
    SRV += f"-{PART}"; PORT += PART - 1


def cb(st): return {v["protocol_id"]: k.split(":")[1] for k, v in PK[st]["clientbound"].items()}
def sb(st, n): return PK[st]["serverbound"]["minecraft:" + n]["protocol_id"]


def vi(n):
    n &= 0xFFFFFFFF; o = b""
    while True:
        b = n & 127; n >>= 7; o += bytes([b | (128 if n else 0)])
        if not n: return o


def rvi(b, o=0):
    r = s = 0
    while True:
        x = b[o]; o += 1; r |= (x & 127) << s; s += 7
        if not x & 128: return r, o


def st_(s): return vi(len(s.encode())) + s.encode()


class Bot:
    def __init__(self, name):
        self.name, self.state, self.err = name, "login", None
        self.frames, self.chat, self.dialogs, self.clears = [], [], 0, 0
        self.dialog_reg = self.tags = b""; self.window = self.tab = ""
        self.ready = threading.Event(); self.lock = threading.Lock()
        self.s = socket.create_connection(("127.0.0.1", PORT)); self.f = self.s.makefile("rb")
        self.raw(0, vi(VER["protocol_version"]) + st_("127.0.0.1") + struct.pack(">H", PORT) + vi(2))
        self.raw(sb("login", "hello"), st_(name) + uuid.uuid3(uuid.NAMESPACE_DNS, name).bytes)
        threading.Thread(target=self.loop, daemon=True).start()

    def raw(self, pid, d=b""):
        p = vi(pid) + d
        with self.lock: self.s.sendall(vi(len(p)) + p)

    def send(self, n, d=b""): self.raw(sb("play", n), d)
    def cmd(self, c): self.send("chat_command", st_(c))
    def click(self, e): self.send("interact", vi(e) + vi(0) + bytes(2))  # entity, main hand, location(0), not sneaking

    def loop(self):
        try:
            while True:
                r = s = 0
                while True:
                    x = self.f.read(1)
                    if not x: return
                    r |= (x[0] & 127) << s; s += 7
                    if not x[0] & 128: break
                b = self.f.read(r); pid, o = rvi(b)
                self.on(cb(self.state).get(pid, "?"), b[o:])
        except Exception as e:
            self.err = repr(e)

    def on(self, n, d):
        if n in ("disconnect", "login_disconnect"): self.err = "kicked: " + repr(d[:300]); return
        if self.state == "login":
            if n == "login_finished":
                self.raw(sb("login", "login_acknowledged")); self.state = "configuration"
                self.raw(sb("configuration", "client_information"),
                         st_("ko_kr") + b"\x04" + vi(0) + b"\x01\x7f" + vi(1) + b"\x00\x01" + vi(0))
        elif self.state == "configuration":
            if n == "registry_data" and b"minecraft:dialog" in d[:40]: self.dialog_reg = d
            elif n == "update_tags": self.tags = d
            elif n == "select_known_packs": self.raw(sb("configuration", "select_known_packs"), vi(0))
            elif n == "keep_alive": self.raw(sb("configuration", "keep_alive"), d)
            elif n == "ping": self.raw(sb("configuration", "pong"), d)
            elif n == "code_of_conduct": self.raw(sb("configuration", "accept_code_of_conduct"))
            elif n == "finish_configuration":
                self.raw(sb("configuration", "finish_configuration")); self.state = "play"
        else:
            if n == "keep_alive": self.send("keep_alive", d)
            elif n == "player_position":
                tid, o = rvi(d); x, y, z, _, _, _, yr, xr = struct.unpack(">6d2f", d[o:o + 56])
                self.send("accept_teleportation", vi(tid) + struct.pack(">3d2f", x, y, z, yr, xr))
                if not self.ready.is_set(): self.send("player_loaded"); self.ready.set()
            elif n == "chunk_batch_finished": self.send("chunk_batch_received", struct.pack(">f", 20.0))
            elif n == "add_entity":
                eid, o = rvi(d); typ, _ = rvi(d, o + 16)
                if typ == FRAME: self.frames.append(eid)
            elif n == "show_dialog": self.dialogs += 1; self.window = d.decode("utf-8", "replace")
            elif n == "set_score" and b"museum.pt" in d and self.name.encode() in d: self.tab = d.decode("utf-8", "replace")
            elif n == "clear_dialog": self.clears += 1
            elif n == "system_chat": self.chat.append(d.decode("utf-8", "replace"))

    def close(self):
        try: self.s.shutdown(2); self.s.close()
        except OSError: pass


class Server:
    def __init__(self, packs_at_start=True, fresh=True, jar=JAR):
        if fresh:
            shutil.rmtree(os.path.join(SRV, "world"), ignore_errors=True)
            os.makedirs(os.path.join(SRV, "world", "datapacks"))
            if packs_at_start: shutil.copy(PACK, os.path.join(SRV, "world", "datapacks", "Complete Collection.zip"))
        if not os.path.exists(EULA) or "eula=true" not in open(EULA).read():
            sys.exit(f"Minecraft EULA(https://aka.ms/MinecraftEULA)에 동의하면 {EULA} 에 eula=true 를 직접 적어 주세요.")
        if PART > 1: shutil.copy(EULA, SRV)  # 사용자가 동의해 둔 파일을 같은 테스트 서버의 다른 폴더에도 사용
        open(os.path.join(SRV, "server.properties"), "w").write(
            f"server-ip=127.0.0.1\nserver-port={PORT}\nwhite-list=false\nonline-mode=false\nenforce-secure-profile=false\n"
            "network-compression-threshold=-1\npause-when-empty-seconds=0\nlevel-type=minecraft\\:flat\nlevel-seed=12345\n"
            "view-distance=4\nsimulation-distance=4\nspawn-protection=0\ngamemode=creative\ndifficulty=peaceful\n")
        java = glob.glob(os.path.join(ROOT, "tools", "jre", "*", "bin", "java.exe"))[0]
        self.p = subprocess.Popen([java, "-Dstdout.encoding=UTF-8", "-Xmx2G", "-jar", jar, "nogui"], cwd=SRV,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  encoding="utf-8", errors="replace")
        self.q = queue.Queue()
        threading.Thread(target=lambda: [self.q.put(l) for l in self.p.stdout], daemon=True).start()
        self.boot = self.until(r"Done \(", 240)
        self.cmd("whitelist off", 1)

    def until(self, pat, t):
        out, end = [], time.time() + t
        while time.time() < end:
            try: out.append(self.q.get(timeout=0.1).rstrip())
            except queue.Empty: continue
            if re.search(pat, out[-1]): break
        return out

    def cmd(self, c, t=0.5):
        self.p.stdin.write(c + "\n"); self.p.stdin.flush()
        return "\n".join(self.until("\0", t))

    def stop(self):
        try:
            self.p.stdin.write("stop\n"); self.p.stdin.flush(); self.p.wait(90)
        except Exception:
            self.p.kill()


FAILS = []
def check(name, ok, extra=""):
    if not ok: FAILS.append(name)
    print("  [%s] %s %s" % ("PASS" if ok else "FAIL", name, "" if ok else str(extra)[-400:]), flush=True)


def part_main():
    S = Server()
    try:
        bad = [l for l in S.boot if re.search("Failed to load|Couldn't|Parsing error", l)]
        check("pack loads cleanly", not bad, bad)
        found = lambda: S.cmd("data get storage museum:data found")
        count = lambda: int(re.search(r"has (-?\d+)", S.cmd("scoreboard players get #items museum.stat")).group(1))

        print("item frames (console)")
        S.cmd("forceload add -32 -32 63 63", 4); S.cmd("fill 0 -60 1 8 -58 1 minecraft:stone")
        fr = 'summon minecraft:item_frame %d -60 0 {Facing:2b,Fixed:1b,Tags:["%s"]%s}'
        S.cmd(fr % (0, "nat", ',Item:{id:"minecraft:elytra",count:1}'))
        check("pre-filled frame is NOT counted", "elytra" not in found() and count() == 0)
        S.cmd(fr % (1, "mine", "")); S.cmd('data modify entity @e[tag=mine,limit=1] Item set value {id:"minecraft:diamond",count:1}')
        check("filling an empty frame counts", "minecraft:diamond" in found() and count() == 1)
        S.cmd("data remove entity @e[tag=nat,limit=1] Item"); S.cmd('data modify entity @e[tag=nat,limit=1] Item set value {id:"minecraft:elytra",count:1}')
        check("take out and put back counts", "elytra" in found() and count() == 2)
        S.cmd('function museum:admin/unmark {id:"minecraft:elytra"}'); log = S.cmd("data get storage museum:log", 1)
        check("unmark removes record, count and log", "elytra" not in found() and count() == 1 and "i:minecraft:elytra" not in log)
        S.cmd(fr % (3, "nat2", ',Item:{id:"minecraft:bow",count:1}')); S.cmd("function museum:admin/rescan_items", 1)
        check("rescan skips pre-filled, keeps placed", "bow" not in found() and "diamond" in found())
        S.cmd(fr % (5, 'museum.seen","old', ',Item:{id:"minecraft:clock",count:1}'))
        check("1.0.0 frame outside End City kept", "clock" in found())

        S.cmd("data remove entity @e[tag=mine,limit=1] Item", 1.6)
        S.cmd('data modify entity @e[tag=mine,limit=1] Item set value {id:"minecraft:music_disc_cat",count:1}')
        check("displayed frame can be emptied and reused", "music_disc_cat" in found())
        log = S.cmd("data get storage museum:log list[0].description")
        check("same-named item has its own name in the log", "음반: " in log and "jukebox_song.minecraft.cat" in log, log)
        n = lambda w: (S.cmd('function museum:search/run {q:"%s"}' % w), S.cmd("execute store result score #x museum.tmp run data get storage museum:tmp res"),
                       int(re.search(r"has (-?\d+)", S.cmd("scoreboard players get #x museum.tmp")).group(1)))[2]
        a1, a2, a3 = n("음반"), n("보초"), n("c418")
        check("search finds discs by old name, templates and songs by new name", a1 >= 22 and a2 >= 1 and a3 >= 10, (a1, a2, a3))

        print("mobs / areas")
        S.cmd("execute positioned 0 -60 -8 run function museum:admin/area_add {w:16,h:8}")
        S.cmd("summon minecraft:pig 2 -60 -6 {NoAI:1b}"); S.cmd("summon minecraft:zombie 40 -60 40 {NoAI:1b,PersistenceRequired:1b}", 3)
        m = S.cmd("data get storage museum:data mobs")
        check("mob inside area counted, outside not", "pig" in m and "zombie" not in m, m)
        S.cmd("function museum:admin/rescan_mobs", 2)
        check("rescan keeps mobs in area", "pig" in S.cmd("data get storage museum:data mobs"))

        print("players")
        a = Bot("BotA"); a.ready.wait(25); time.sleep(1)
        check("real client can join", a.ready.is_set(), a.err)
        if not a.ready.is_set(): return
        time.sleep(1.5)
        check("first join: progress line, no 'since last time' line",
              any("현재 진행률" in c for c in a.chat) and not any("지난 접속 이후" in c for c in a.chat), a.chat[-3:])
        check("ESC-menu window sent to joining player", b"museum:menu" in a.dialog_reg and b"pause_screen_additions" in a.tags)

        def join(n):
            b = Bot(n); b.ready.wait(25); time.sleep(1.5); return b

        def leave(b): b.close(); time.sleep(1.5)
        has = lambda n, adv: "Test passed" in S.cmd(f"execute if entity @a[name={n},advancements={{minecraft:{adv}=true}}]")

        def crit(n, adv, c):
            pr = '{type:"minecraft:entity_properties",entity:"this",predicate:{"minecraft:type_specific/player":{advancements:{"minecraft:%s":{"%s":true}}}}}' % (adv, c)
            return "Test passed" in S.cmd(f"execute as {n} if predicate {pr}")
        S.cmd("advancement grant BotA only minecraft:story/mine_stone"); time.sleep(2)
        b = join("BotB")
        check("individual mode shares nothing", not has("BotB", "story/mine_stone")); leave(b)
        S.cmd("function museum:admin/set_shared {v:1}", 1)
        S.cmd("advancement grant BotA only minecraft:nether/root")
        S.cmd("advancement grant BotA only minecraft:adventure/adventuring_time minecraft:badlands"); time.sleep(2.5)
        leave(a)
        check("achiever is offline", "Test passed" in S.cmd("execute unless entity @a"))
        S.cmd(fr % (7, "off1", "")); S.cmd('data modify entity @e[tag=off1,limit=1] Item set value {id:"minecraft:gold_ingot",count:1}')
        b = join("BotB"); time.sleep(2)
        j = [c for c in b.chat if "지난 접속 이후" in c]
        check("rejoin: shows advancements +2 (shared) and items +1 since last time",
              len(j) == 1 and "발전과제 +2" in j[0] and "아이템 +1" in j[0] and "몹 +0" in j[0], b.chat[-4:])
        check("rejoin: hover lists exactly the new names",
              len(j) == 1 and "item.minecraft.gold_ingot" in j[0] and "advancements.nether.root.title" in j[0]
              and "advancements.story.mine_stone.title" in j[0] and "minecraft.diamond" not in j[0] and "없음" in j[0], j)
        pg = [c for c in b.chat if "현재 진행률" in c]
        check("rejoin: progress line with counts and percent", len(pg) == 1 and re.search(r"몹 \d+/\d+ \(\d+%\)", pg[0]) is not None, pg)
        check("shared: offline achiever's advancement given", has("BotB", "nether/root") and has("BotB", "story/mine_stone"))
        check("shared: partial criterion given", crit("BotB", "adventure/adventuring_time", "minecraft:badlands"))
        check("shared: no separate summary line on join, gamerule restored", sum("개를 받았습니다" in c for c in b.chat) == 0
              and "true" in S.cmd("gamerule show_advancement_messages"), b.chat[-3:])
        S.cmd("advancement grant BotB only minecraft:adventure/adventuring_time minecraft:desert"); time.sleep(2.5); leave(b)
        a = join("BotA"); time.sleep(2)
        check("shared: criterion reaches player never online together", crit("BotA", "adventure/adventuring_time", "minecraft:desert"))
        b = join("BotB"); time.sleep(1.5); b.chat.clear()
        # 두 과제를 한꺼번에 줘야 1초마다 도는 검사 한 번에 같이 잡힌다
        S.cmd("advancement grant BotA only minecraft:end/root\nadvancement grant BotA only minecraft:story/smelt_iron", 2.5)
        check("while online: shared summary line still shown", sum("개를 받았습니다" in c for c in b.chat) == 1, b.chat[-3:])
        leave(b)
        S.cmd("function museum:admin/set_shared {v:0}", 1)

        print("windows (non-OP)")
        a.cmd("trigger museum"); time.sleep(1)
        check("menu opens", a.dialogs >= 1, (a.dialogs, a.err))
        for v, nm in [(1001, "advancements"), (2001, "items"), (3001, "mobs"), (2, "detail list"), (4001, "detail"),
                      (5001, "log"), (3, "playtime"), (10000000, "consonant search"), (10740800, "ㄷㅇㅇ"), (9000, "settings"), (8, "text search")]:
            k = a.dialogs; a.cmd(f"trigger museum set {v}"); time.sleep(0.8)
            check(f"window: {nm}", a.dialogs == k + 1)
        check("Tab list: total playtime when the real time is unknown", "전체 " in a.tab and "분" in a.tab, a.tab)
        a.cmd("trigger museum set 3"); time.sleep(0.8)
        check("playtime window lists offline players too; no real time without official login", "BotB" in a.window and "BotA" in a.window and "실제 시각을 아직" in a.window)
        kinds = {}
        for v, t, nm in [(5001, "", ""), (6001, "a", " – 발전과제"), (7001, "i", " – 아이템"), (8001, "m", " – 몹")]:
            k = a.dialogs; a.cmd(f"trigger museum set {v}"); time.sleep(0.8)
            cnt = lambda q: int((re.findall(r"[Cc]ount: (\d+)", S.cmd(f"execute if data storage museum:tmp list[{q}]", 0.3)) or ["0"])[-1])
            kinds[t] = cnt(""); only = cnt('{t:"%s"}' % t) if t else kinds[t]
            check(f"log category{nm or ' (all)'}: opens, shows only its kind", a.dialogs == k + 1 and "달성 기록" + nm in a.window
                  and kinds[t] == only > 0 and f"set {5001 + 1000 * (('', 'a', 'i', 'm').index(t) + 1) % 4000 if t else 6001}" in a.window, (kinds, only, a.window[:300]))
        check("log categories add up", kinds[""] == kinds["a"] + kinds["i"] + kinds["m"], kinds)
        k = a.clears; a.cmd("trigger museum set 9"); time.sleep(0.8)
        check("close", a.clears == k + 1)

        print("real right-clicks")
        S.cmd("tp BotA 1.5 -60 -0.5", 1); S.cmd("fill -1 -60 2 4 -57 2 minecraft:stone")

        def frame(x, item=None):
            a.frames.clear()
            S.cmd('summon minecraft:item_frame %d -59 1 {Facing:2b,block_pos:[I;%d,-59,1],Tags:["pf%d"]%s}'
                  % (x, x, x, ',Item:{id:"minecraft:%s",count:1}' % item if item else ""), 0.8)
            return a.frames[-1] if a.frames else None
        hold = lambda it: S.cmd("item replace entity BotA weapon.mainhand with minecraft:" + it)
        e = frame(0); hold("apple"); a.click(e); time.sleep(0.8)
        check("player fills empty frame -> recorded", "minecraft:apple" in found(), e)
        e = frame(1, "trident"); hold("stick"); a.click(e); time.sleep(0.8)
        rot = S.cmd("data get entity @e[tag=pf1,limit=1] ItemRotation")
        check("player rotates pre-filled frame -> not recorded", "trident" not in found() and "1b" in rot, rot)
        S.cmd("tick freeze"); e = frame(2); hold("emerald"); a.click(e); time.sleep(0.8)
        check("fill before any tick (lag) -> recorded", "minecraft:emerald" in found())
        S.cmd("data remove entity @e[tag=pf2,limit=1] Item"); hold("bread"); a.click(e); time.sleep(0.8)
        check("quick swap in a displayed frame -> recorded", "minecraft:bread" in found()); S.cmd("tick unfreeze")
        S.cmd("op BotA", 1); hold("apple"); a.cmd("function museum:admin/unmark_hand"); time.sleep(1)
        check("undo held item (OP)", "minecraft:apple" not in found())
        o = S.cmd("scoreboard players get BotA museum.pt")
        check("playtime counts", re.search(r"has [1-9]", o) is not None, o)
        leave(a)
        print("ESC-menu registration")
        check("pack present at start -> no warning", "has 1" in S.cmd("scoreboard players get #menu_ok museum.tmp"))
    finally:
        S.stop()


def part_end_ship():
    S = Server()
    try:
        print("real End City ship")
        done = False
        for i in range(30):
            px, pz = 1600 + (i % 6) * 640, -1600 + (i // 6) * 640
            o = S.cmd(f"execute in minecraft:the_end positioned {px} 64 {pz} run locate structure minecraft:end_city", 2)
            mm = re.search(r"\[(-?\d+), ~, (-?\d+)\]", o)
            if not mm: continue
            x, z = int(mm[1]), int(mm[2])
            S.cmd(f"execute in minecraft:the_end run forceload add {x-112} {z-112} {x+112} {z+112}", 3)
            for _ in range(15):
                if "passed" in S.cmd(f"execute in minecraft:the_end if loaded {x-100} 64 {z-100} if loaded {x+100} 64 {z+100}", 1.2): break
            time.sleep(1)
            o = S.cmd('execute in minecraft:the_end as @e[type=minecraft:item_frame,distance=0..] run data get entity @s Tags', 2)
            S.cmd("execute in minecraft:the_end run forceload remove all", 1)
            if "entity data" in o:
                done = True
                check("End ship elytra frame is natural, not recorded", "museum.natural" in o and "museum.placed" not in o, o)
                break
        check("an End ship was found", done)
    finally:
        S.stop()


def part_late_install():
    S = Server(packs_at_start=False)
    try:
        shutil.copy(PACK, os.path.join(SRV, "world", "datapacks", "Complete Collection.zip")); S.cmd("reload", 6)
        check("pack added + /reload -> warning", "has 0" in S.cmd("scoreboard players get #menu_ok museum.tmp"))
        b = Bot("BotC"); b.ready.wait(25); time.sleep(1)
        check("(that is why: window not sent then)", b"museum:menu" not in b.dialog_reg)
        S.cmd('data modify storage museum:log list append value {type:"minecraft:item",item:{id:"minecraft:music_disc_mall"},'
              'description:{contents:[{text:"x"},{translate:"item.minecraft.music_disc_mall"},{text:"t"}],width:300}}')
        n0 = len([c for c in b.chat if "현재 진행률" in c]); S.cmd("reload", 6); time.sleep(1.5)
        check("old log entry gets its distinct name", "jukebox_song.minecraft.mall" in S.cmd("data get storage museum:log list"))
        tot = [re.findall(r"[Cc]ount: (\d+)", S.cmd("execute if data storage museum:log " + q)) for q in ("list[]", 'list[{type:"minecraft:item"}]')]
        check("loading creates no broken log entries", tot[0] == tot[1] and tot[0], tot)
        check("/reload does not count as a join", len([c for c in b.chat if "현재 진행률" in c]) == n0)
        S.cmd("save-all flush", 1.5); S.p.kill(); S.p.wait(); time.sleep(1)
        S = Server(fresh=False); b = Bot("BotC"); b.ready.wait(25); time.sleep(3)
        check("join message after a crash, once", sum("현재 진행률" in c for c in b.chat) == 1 and sum("지난 접속 이후" in c for c in b.chat) == 1, b.chat[-3:])
        b.close()
    finally:
        S.stop()


PARTS = [part_main, part_end_ship, part_late_install]

if __name__ == "__main__":
    if PART:
        PARTS[PART - 1]()
        sys.exit(1 if FAILS else 0)
    print(f"MC {VER['id']} (protocol {VER['protocol_version']}) · pack {os.path.basename(PACK)}", flush=True)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    runs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), PACK, f"--jar={JAR}", f"--part={n}"], env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
            for n in range(1, len(PARTS) + 1)]
    outs = [None] * len(runs)
    ths = [threading.Thread(target=lambda i=i: outs.__setitem__(i, runs[i].communicate()[0])) for i in range(len(runs))]
    [t.start() for t in ths]; [t.join() for t in ths]
    text = "".join(outs); print(text, end="")
    crashed = [n + 1 for n, r in enumerate(runs) if r.returncode and "[FAIL]" not in outs[n]]
    print("\n통과:", text.count("[PASS]"), "· 실패:", text.count("[FAIL]"), f"· 중단된 부분: {crashed}" if crashed else "")
    sys.exit(1 if any(r.returncode for r in runs) else 0)
