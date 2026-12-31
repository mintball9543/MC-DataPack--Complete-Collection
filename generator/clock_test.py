"""
실제 시각과 당일 플레이타임 검사 (Windows 전용).
  python clock_test.py [팩.zip] [--jar=server.jar]

시각을 마음대로 바꿔 날짜가 넘어가는 상황을 만듭니다. 모장 서버나 실제 계정은 쓰지 않습니다.
- 26.3 : 이 PC(127.0.0.1) 안에서만 응답하는 가짜 인증 서버로 정품 인증 접속(암호화 포함)을 그대로 재현합니다.
- 26.4 이상 : 접속 암호화 방식이 바뀌어 봇이 정품 접속을 할 수 없으므로, 접속할 때 받는 프로필만 테스트용 팩으로 넣어 주고
  그 뒤(머리 아이템에서 읽기 → 해석 → 날짜 계산 → 창)는 똑같이 검사합니다.
"""
import sys
sys.argv.append("--part=6" if "26.3" in " ".join(sys.argv) else "--part=5")  # player_test 와 겹치지 않는 폴더와 포트
import base64, ctypes, datetime, http.server, json, os, re, threading, time, uuid, zipfile
import player_test as T

AUTH = 25650
KST = datetime.timezone(datetime.timedelta(hours=9))
REAL_LOGIN = "minecraft:hello" in T.PK["login"]["clientbound"]  # 예전 방식의 접속 암호화인가
NOW = [0]  # 가짜 인증 서버가 알려 줄 시각 (UTC 초)


def kst(day, h, m, s=0):
    return int(datetime.datetime(2026, 12, day, h, m, s, tzinfo=KST).timestamp())


def textures(name):
    pid = uuid.uuid3(uuid.NAMESPACE_DNS, name).hex
    t = '{\n  "timestamp" : %d,\n  "profileId" : "%s",\n  "profileName" : "%s",\n  "textures" : { }\n}' % (NOW[0] * 1000 + 768, pid, name)
    return base64.b64encode(t.encode()).decode()


# ---------------------------------------------------------------- 가짜 인증 서버
class Auth(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        q = re.search(r"username=(\w+)", self.path)
        if "hasJoined" in self.path and q:
            name = q.group(1)
            out = {"id": uuid.uuid3(uuid.NAMESPACE_DNS, name).hex, "name": name,
                   "properties": [{"name": "textures", "value": textures(name), "signature": "eA=="}]}
        elif "keys" in self.path:
            out = {"profilePropertyKeys": [], "playerCertificateKeys": [], "authenticationKeys": []}
        else:
            u = lambda p: {"uri": f"http://127.0.0.1:{AUTH}/{p}"}
            out = {"environment": "prod", "product": "minecraft", "discovery": {
                "authentication": {"endpoints": {"getPublicKeys": u("keys"), "loginXbox": u("x")}},
                "session": {"endpoints": {"getProfileById": u("profile/{profileId}"), "verify": u("hasJoined"), "join": u("join")}},
                "player": {"endpoints": {k: u("x") for k in ("updatePresence", "sendReport", "getAttributes", "getFriends", "getCertificates",
                                                                  "updateAttributes", "updateFriends", "getBlocklist")}},
                "profiles": {"endpoints": {"getManyByName": u("x"), "getByName": u("x/{name}"), "getTexture": {"validUris": [u("t/{textureId}")["uri"]]}}},
                "telemetry": {"endpoints": {}}, "signaling": {"endpoints": {}}}}
        b = json.dumps(out).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers()
        self.wfile.write(b)
    do_POST = do_GET


# ---------------------------------------------------------------- 접속 암호화 (AES-128-CFB8, Windows bcrypt)
bc = ctypes.WinDLL("bcrypt")


class Cfb8:
    def __init__(self, key):
        alg, self.k = ctypes.c_void_p(), ctypes.c_void_p()
        mode = ctypes.create_unicode_buffer("ChainingModeCFB")
        assert bc.BCryptOpenAlgorithmProvider(ctypes.byref(alg), "AES", None, 0) == 0
        assert bc.BCryptSetProperty(alg, "ChainingMode", ctypes.byref(mode), ctypes.sizeof(mode), 0) == 0
        assert bc.BCryptGenerateSymmetricKey(alg, ctypes.byref(self.k), None, 0, key, 16, 0) == 0
        self.iv = key

    def run(self, data, enc):
        out, n = ctypes.create_string_buffer(len(data)), ctypes.c_ulong()
        iv = ctypes.create_string_buffer(self.iv, 16)
        f = bc.BCryptEncrypt if enc else bc.BCryptDecrypt
        r = f(self.k, bytes(data), len(data), None, iv, 16, out, len(data), ctypes.byref(n), 0)
        assert r == 0, hex(r & 0xFFFFFFFF)
        self.iv = (self.iv + (out.raw if enc else bytes(data)))[-16:]
        return out.raw


def rsa(der, msg):
    def tlv(b, o):
        l = b[o + 1]; o += 2
        if l & 128: n = l & 127; l = int.from_bytes(b[o:o + n], "big"); o += n
        return b[o:o + l], o + l
    spki, _ = tlv(der, 0); _, o = tlv(spki, 0); bits, _ = tlv(spki, o); seq, _ = tlv(bits, 1)
    n, o = tlv(seq, 0); e, _ = tlv(seq, o); n, e = int.from_bytes(n, "big"), int.from_bytes(e, "big"); size = (n.bit_length() + 7) // 8
    pad = bytes(b or 1 for b in os.urandom(size - 3 - len(msg)))
    return pow(int.from_bytes(b"\0\2" + pad + b"\0" + msg, "big"), e, n).to_bytes(size, "big")


class AuthBot(T.Bot):
    enc = dec = None

    def raw(self, pid, d=b""):
        p = T.vi(pid) + d; p = T.vi(len(p)) + p
        with self.lock: self.s.sendall(self.enc.run(p, True) if self.enc else p)

    def on(self, n, d):
        if self.state == "login" and n == "hello":
            arr = lambda b, o: (lambda l, o2: (b[o2:o2 + l], o2 + l))(*T.rvi(b, o))
            _, o = arr(d, 0); key, o = arr(d, o); challenge, o = arr(d, o); secret = os.urandom(16)
            a, b = rsa(key, secret), rsa(key, challenge)
            self.raw(T.sb("login", "key"), T.vi(len(a)) + a + T.vi(len(b)) + b)
            self.enc, self.dec = Cfb8(secret), Cfb8(secret)
            plain, bot = self.f, self

            class Reader:
                def read(self, n):
                    b = plain.read(n)
                    return bot.dec.run(b, False) if b else b
            self.f = Reader()
        else:
            super().on(n, d)


def main():
    if REAL_LOGIN:
        threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", AUTH), Auth).serve_forever, daemon=True).start()
    popen = T.subprocess.Popen

    def online(cmd, **kw):  # 테스트 서버를 정품 인증 켜짐 + 가짜 인증 서버로 시작
        p = os.path.join(T.SRV, "server.properties"); s = open(p).read(); open(p, "w").write(s.replace("online-mode=false", "online-mode=true"))
        return popen([cmd[0], f"-Dminecraft.api.discovery.host=http://127.0.0.1:{AUTH}", *cmd[1:]], **kw)

    def inject(cmd, **kw):  # clock/read 가 머리 아이템을 만든 직후 museum:test p 의 프로필을 넣는 테스트용 팩
        root = os.path.join(T.SRV, "world", "datapacks", "zz_clocktest"); fn = "data/museum/function/clock/read.mcfunction"
        z = zipfile.ZipFile(T.PACK); lines = z.read(fn).decode().split("\n")
        i = next(k for k, l in enumerate(lines) if l.startswith("loot replace entity "))
        head = re.search(r"entity (@e\[[^]]*\])", lines[i]).group(1)
        lines.insert(i + 1, f'data modify entity {head} item.components."minecraft:profile".properties set from storage museum:test p')
        os.makedirs(os.path.dirname(os.path.join(root, fn)), exist_ok=True)
        open(os.path.join(root, fn), "w").write("\n".join(lines)); open(os.path.join(root, "pack.mcmeta"), "wb").write(z.read("pack.mcmeta"))
        return popen(cmd, **kw)
    T.subprocess.Popen = online if REAL_LOGIN else inject
    check = T.check
    S = None

    def score(who, obj): m = re.search(r"has (-?\d+)", S.cmd(f"scoreboard players get {who} museum.{obj}", 0.3)); return int(m.group(1)) if m else None

    def join(name, when=None):
        if when: NOW[0] = when
        if not REAL_LOGIN: S.cmd('data modify storage museum:test p set value [{name:"textures",value:"%s",signature:"eA=="}]' % textures(name), 0.3)
        b = (AuthBot if REAL_LOGIN else T.Bot)(name); b.ready.wait(20); time.sleep(2.3)
        if b.err: print("   ", name, b.err)
        return b

    def leave(b): b.close(); time.sleep(1.2)

    def window(b):
        """창을 열고 [(이름, 표시, 오늘, 전체)] 를 위에서부터 돌려준다."""
        k = b.dialogs; b.cmd("trigger museum set 3"); time.sleep(0.8)
        raw = S.cmd("data get storage museum:tmp pl", 0.4)
        rows = re.findall(r'text: "([●○]) ".*?text: "(\w+)".*?text: "([^"]*)".*?text: "[^"]*전체 ".*?text: "([^"]*)"', re.sub(r'text: "\\n     오늘 "', "", raw))
        head = re.search(r"현재 [\d-]+ (\d+):(\d+)", S.cmd("data get storage museum:tmp pt.body[0]", 0.3))
        return b.dialogs == k + 1 and all(r[1] in b.window for r in rows), [(n, o, d, a) for o, n, d, a in rows], tuple(map(int, head.groups())) if head else None
    n_frame = [0]

    def display(item):
        """빈 액자를 만들고 아이템을 넣은 뒤, 맨 위 달성 기록의 마지막 줄을 돌려준다."""
        n_frame[0] += 1; t = f"cf{n_frame[0]}"
        S.cmd('summon minecraft:item_frame %d -58 0 {Facing:2b,Fixed:1b,Tags:["%s"]}' % (n_frame[0], t), 0.3)
        S.cmd('data modify entity @e[tag=%s,limit=1] Item set value {id:"minecraft:%s",count:1}' % (t, item), 0.4)
        o = S.cmd("data get storage museum:log list[0]", 0.4)
        return re.search(r'text: "([^"]*⏱[^"]*)"', o).group(1) if f"minecraft:{item}" in o else o[-200:]
    try:
        S = T.Server(); S.cmd("forceload add 0 0")
        bad = [l for l in S.boot if re.search("Failed to load|Couldn't|Parsing error", l) and "key" not in l]
        check("pack loads", not bad, bad)
        a = join("BotA", kst(20, 22, 0)); ck = score("#ckT", "stat")
        check("official login works" if REAL_LOGIN else "player joins", a.ready.is_set() and not a.err, a.err)
        if not a.ready.is_set(): return
        check("clock matches the login profile", ck is not None and 0 <= ck - kst(20, 22, 0) <= 6, ck and ck - kst(20, 22, 0))
        check("no helper entity is left behind", "Test failed" in S.cmd("execute if entity @e[type=item_display]"))
        S.cmd("scoreboard players add BotA museum.pt 146400")  # 2시간 2분
        ok, r, hm = window(a); check("window: today and total, current time", ok and r == [("BotA", "●", "2시간 2분", "2시간 2분")] and hm == (22, 0), (ok, r, hm))
        check("Tab list shows today, without a label", "2시간 2분" in a.tab and "오늘" not in a.tab and "전체" not in a.tab, a.tab)
        a.cmd("trigger museum"); time.sleep(0.8); check("main menu shows today", "(오늘 2시간 2분)" in a.window)
        l = display("diamond"); check("record has the real date and time", re.match(r"\\n2026-12-20 22:0\d · ⏱ 0일 0시간 \d+분 · 게임 \d+일차$", l) is not None, l)
        S.cmd('function museum:search/run {q:"다이아몬드"}'); o = S.cmd("data get storage museum:tmp pg.body")
        check("search shows the date of a finished item", len(re.findall(r"2026-12-20 22:0\d", o)) == 1, o[-300:])
        leave(a); b = join("BotB", kst(20, 22, 30)); S.cmd("scoreboard players add BotB museum.pt 220800")  # 3시간 4분
        ok, r, hm = window(b)
        check("offline player is listed, longest first", ok and r == [("BotB", "●", "3시간 4분", "3시간 4분"), ("BotA", "○", "2시간 2분", "2시간 2분")], r)
        leave(b); b = join("BotB", kst(21, 5, 59, 48)); d0 = score("#ckD", "stat"); ok, r, hm = window(b)
        check("05:59 next morning still counts as the same day", ok and [x[2] for x in r] == ["3시간 4분", "2시간 2분"] and hm == (5, 59), (r, hm))
        for _ in range(20):
            if score("#ckD", "stat") != d0: break
            time.sleep(1)
        time.sleep(1.2); ok, r, hm = window(b)
        check("06:00 starts a new day while playing; totals stay", ok and score("#ckD", "stat") == d0 + 1 and hm == (6, 0)
              and r == [("BotB", "●", "0분", "3시간 4분"), ("BotA", "○", "0분", "2시간 2분")], (r, hm))
        check("Tab list restarts at 06:00", "0분" in b.tab and "시간" not in b.tab and "전체" not in b.tab, b.tab)
        S.cmd("scoreboard players add BotB museum.pt 12000"); ok, r, _ = window(b)
        check("today counts again after 06:00", r[0] == ("BotB", "●", "10분", "3시간 14분"), r)
        c = join("BotC", kst(20, 3, 0)); ck = score("#ckT", "stat")
        check("an older profile time never turns the clock back", ck >= kst(21, 6, 0), ck - kst(21, 6, 0)); leave(c)
        t0 = score("#ckT", "stat"); S.cmd("reload", 5); time.sleep(1.2); t1 = score("#ckT", "stat")
        check("clock keeps going through /reload", 4 <= t1 - t0 <= 12, t1 - t0)
        S.cmd("data remove storage museum:play p\ntag BotB remove museum.reg\ntag BotA remove museum.reg", 2.2)
        check("players already online are listed without rejoining", "BotB" in S.cmd("data get storage museum:play p"))
        leave(b); a = join("BotA"); ok, r, _ = window(a)
        check("a returning player is listed again, no duplicates", [x[0] for x in r] == ["BotB", "BotA"], r)
        raw = a.window; check("window text", "오전 6시 ~ 다음 날 오전 5시 59분" in raw and "접속하지 않음" in raw and "플레이타임" in raw)
        leave(a); S.stop()
        S = T.Server(fresh=False); time.sleep(1.2)
        l = display("apple"); check("no old date before the time is confirmed again", l.startswith("\\n⏱"), l)
        a = join("BotA", kst(24, 12, 0)); ok, r, hm = window(a)  # 서버가 사흘 꺼져 있었음
        check("server off for days: right time, today starts at 0", ok and hm == (12, 0) and score("#ckD", "stat") == d0 + 4
              and ("BotA", "●", "0분", "2시간 2분") in r and ("BotB", "○", "0분", "3시간 14분") in r, (r, hm))
        l = display("bread"); check("right date after days offline", l.startswith("\\n2026-12-24 12:0"), l)
        got = []
        for d in ((2027, 1, 1, 0, 5), (2028, 2, 29, 23, 40), (2028, 3, 1, 5, 7), (2030, 10, 9, 14, 30)):  # 해 넘김, 윤일, 두 자리 채우기
            t = int(datetime.datetime(*d, tzinfo=KST).timestamp())
            S.cmd(f"scoreboard players set #ckT0 museum.stat {t}\nscoreboard players operation #ckC0 museum.stat = #ckC museum.tmp", 1.4)
            S.cmd("function museum:clock/now", 0.2); got.append((re.findall(r'"([\d: -]+)"', S.cmd("data get storage museum:tmp lc.now", 0.3)) or [""])[-1])
        check("new year, leap day, padding", got == ["2027-01-01 00:05", "2028-02-29 23:40", "2028-03-01 05:07", "2030-10-09 14:30"], got)
        leave(a)
    finally:
        if S: S.stop()
        T.subprocess.Popen = popen


if __name__ == "__main__":
    print(f"MC {T.VER['id']} · 실제 시각 / 당일 플레이타임 · " + ("정품 접속 재현" if REAL_LOGIN else "프로필 주입"), flush=True)
    main()
    print("\n실패:", len(T.FAILS), T.FAILS or "")
    sys.exit(1 if T.FAILS else 0)
