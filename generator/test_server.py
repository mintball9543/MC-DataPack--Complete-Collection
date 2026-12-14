"""
로컬 테스트 서버로 데이터팩을 자동 검사합니다.
- dist/Complete Collection 를 테스트 월드에 넣고 서버를 띄운 뒤
- 명령어 파일(test_commands.txt)의 명령을 차례로 실행하고 출력/오류를 보여줍니다.

사용법: python test_server.py [명령어파일] [--jar=경로/server.jar] [--keep]
명령어 파일 규칙: 한 줄에 명령 하나, '#' 주석, 'wait 20' = 20틱(1초) 대기
"""
import glob
import os
import queue
import shutil
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
SRV = os.path.join(ROOT, "tools", "testserver")
PACK = os.path.join(ROOT, "dist", "Complete Collection")

PROPS = """server-ip=127.0.0.1
online-mode=false
level-type=minecraft\\:flat
spawn-protection=0
max-players=2
server-port=25599
pause-when-empty-seconds=0
enable-rcon=false
motd=museum test
view-distance=4
simulation-distance=4
"""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cmds_file = args[0] if args else os.path.join(HERE, "test_commands.txt")
    fresh = "--keep" not in sys.argv
    java = glob.glob(os.path.join(ROOT, "tools", "jre", "*", "bin", "java.exe"))[0]
    jar = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--jar=")),
               os.path.join(ROOT, "tools", "server", "server.jar"))
    if fresh and os.path.exists(os.path.join(SRV, "world")):
        shutil.rmtree(os.path.join(SRV, "world"))
    os.makedirs(os.path.join(SRV, "world", "datapacks"), exist_ok=True)
    dst = os.path.join(SRV, "world", "datapacks", "Complete Collection")
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(PACK, dst)
    eula = os.path.join(SRV, "eula.txt")
    if not os.path.exists(eula) or "eula=true" not in open(eula).read():
        sys.exit(f"테스트 서버를 쓰려면 Minecraft EULA(https://aka.ms/MinecraftEULA)에 직접 동의해야 합니다.\n"
                 f"{eula} 파일에 eula=true 라고 적어 주세요.")
    open(os.path.join(SRV, "server.properties"), "w").write(PROPS)

    p = subprocess.Popen([java, "-Xmx2G", "-jar", jar, "nogui"], cwd=SRV, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    q = queue.Queue()
    threading.Thread(target=lambda: [q.put(l) for l in p.stdout], daemon=True).start()

    def drain(timeout):
        end = time.time() + timeout
        lines = []
        while time.time() < end:
            try:
                lines.append(q.get(timeout=0.1).rstrip())
            except queue.Empty:
                pass
        return lines

    # 시작 대기
    boot = []
    t0 = time.time()
    while time.time() - t0 < 180:
        try:
            l = q.get(timeout=1).rstrip()
        except queue.Empty:
            continue
        boot.append(l)
        if "Done (" in l:
            break
    for l in boot:
        if any(k in l for k in ("ERROR", "WARN", "museum", "Failed", "rror")) and "Unsafe" not in l:
            print("BOOT|", l)
    print("BOOT| server ready")
    for l in drain(2):
        print("   |", l)

    for raw in open(cmds_file, encoding="utf-8"):
        c = raw.strip()
        if not c or c.startswith("#"):
            continue
        if c.startswith("wait "):
            out = drain(int(c.split()[1]) / 20)
            for l in out:
                print("   |", l)
            continue
        print(">>>", c)
        p.stdin.write(c + "\n")
        p.stdin.flush()
        for l in drain(0.6):
            print("   |", l)
    p.stdin.write("stop\n")
    p.stdin.flush()
    for l in drain(8):
        if "ERROR" in l or "WARN" in l:
            print("   |", l)
    p.wait(timeout=60)


if __name__ == "__main__":
    main()
