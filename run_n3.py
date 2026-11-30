#!/usr/bin/env python3
"""TP3 Redes II - automação: sobe contêineres, aplica tc netem, roda E01..E06 (5 reps),
exporta CSV brutos em results/, limpa as interfaces e (opcionalmente) derruba o ambiente."""
import csv, json, subprocess, sys, time, shutil
from pathlib import Path

REPS = 5
IPERF_T = 15
SRV_TCP, SRV_H3, CLI = "server_tcp_cc", "server_http3_quic", "client_bench"
URL = "https://172.20.0.30/1kb.bin"
OUT = Path("results"); OUT.mkdir(exist_ok=True)

def sh(cmd, check=True, timeout=None):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode != 0:
        raise RuntimeError(f"Falhou: {cmd}\n{r.stderr}")
    return r

def tc_clear():
    for c in (SRV_TCP, SRV_H3, CLI):
        sh(f"docker exec --privileged {c} tc qdisc del dev eth0 root", check=False)

def tc_apply(containers, delay_ms, loss_pct=0):
    """Aplica netem no egress de CADA contêiner informado. Como o netem só atua na saída,
    para RTT = 2*delay_ms é preciso aplicar nas DUAS pontas (cliente e servidor)."""
    tc_clear()
    loss = f" loss {loss_pct}%" if loss_pct else ""
    for c in containers:
        sh(f"docker exec --privileged {c} tc qdisc add dev eth0 root netem delay {delay_ms}ms{loss}")

# ---------- setup ----------
def setup():
    if not Path("certs/server.crt").exists():
        sh('openssl req -x509 -newkey rsa:2048 -nodes -keyout certs/server.key -out certs/server.crt '
           '-days 30 -subj "/CN=172.20.0.30" -addext "subjectAltName=IP:172.20.0.30"')
        Path("certs/server.key").chmod(0o644)
    Path("site/1kb.bin").write_bytes(__import__("os").urandom(1024))
    sh("docker compose up -d --build")
    time.sleep(5)
    h3 = sh(f"docker exec {CLI} curl -V").stdout
    if "HTTP3" not in h3:
        print("AVISO: o curl do cliente não lista HTTP3. Troque a imagem base em Dockerfile.client "
              "por uma build com HTTP/3 (ex.: ymuski/curl-http3).")
    cc = Path("/proc/sys/net/ipv4/tcp_available_congestion_control")
    if cc.exists() and "bbr" not in cc.read_text():
        print("AVISO: BBR não aparece no kernel do host. Rode: sudo modprobe tcp_bbr")

# ---------- Bloco A ----------
def iperf_once(algo):
    r = sh(f"docker exec {CLI} iperf3 -c 172.20.0.10 -t {IPERF_T} -C {algo} -J", timeout=IPERF_T + 30)
    d = json.loads(r.stdout)
    s = d["end"]["sum_sent"]
    return s["bits_per_second"] / 1e6, s.get("retransmits", 0)

def bloco_a():
    plan = [("E01", "cubic", "LAN", 0.5, 0), ("E02", "cubic", "WAN", 25, 2), ("E03", "bbr", "WAN", 25, 2)]
    rows = []
    for tid, algo, scen, d, l in plan:
        tc_apply([SRV_TCP, CLI], d, l)
        time.sleep(1)
        for rep in range(1, REPS + 1):
            mbps, rtx = iperf_once(algo)
            print(f"{tid} rep{rep}: {mbps:.2f} Mbps, {rtx} retx")
            rows.append(dict(id=tid, rep=rep, algoritmo=algo, cenario=scen, vazao_mbps=mbps, retransmissoes=rtx))
            time.sleep(2)
    with open(OUT / "blocoA_raw.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

# ---------- Bloco B ----------
FMT = "%{time_starttransfer} %{time_connect} %{time_appconnect} %{http_version}\\n"

def parse(line):
    t, c, a, v = line.split()
    return float(t) * 1000, float(c) * 1000, float(a) * 1000, v

def curl_h2():
    r = sh(f'docker exec {CLI} curl -sk --http2 --tlsv1.3 -o /dev/null -w "{FMT}" {URL}')
    return parse(r.stdout.strip().splitlines()[-1])

def curl_h3_cold():
    r = sh(f'docker exec {CLI} curl -sk --http3-only -o /dev/null -w "{FMT}" {URL}')
    return parse(r.stdout.strip().splitlines()[-1])


def curl_h3_warm():
    """Duas requisições HTTP/3 sequenciais no mesmo processo curl.
    A segunda pode reutilizar a conexão QUIC persistente.
    """
    cmd = (
        f'docker exec {CLI} curl -sk --http3-only '
        f'-o /dev/null -w "{FMT}" {URL} '
        f'--next -sk --http3-only '
        f'-o /dev/null -w "{FMT}" {URL}'
    )
    lines = sh(cmd).stdout.strip().splitlines()

    if len(lines) < 2:
        raise RuntimeError(f"E06: esperadas duas medições, recebidas: {lines}")

    return parse(lines[-1])


def bloco_b():
    tc_apply([SRV_H3, CLI], 25, 0)
    time.sleep(1)
    plan = [("E04", "HTTP/2 (TCP+TLS1.3)", curl_h2), ("E05", "HTTP/3 Cold", curl_h3_cold),
            ("E06", "HTTP/3 Warm/Resumption", curl_h3_warm)]
    rows = []
    for tid, modo, fn in plan:
        for rep in range(1, REPS + 1):
            ttfb, conn, app, ver = fn()
            print(f"{tid} rep{rep}: TTFB={ttfb:.1f} ms (connect={conn:.1f}, appconnect={app:.1f}, {ver})")
            rows.append(dict(id=tid, rep=rep, modo=modo, ttfb_ms=ttfb, connect_ms=conn,
                             appconnect_ms=app, http_version=ver))
            time.sleep(1)
    with open(OUT / "blocoB_raw.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

if __name__ == "__main__":
    try:
        setup()
        bloco_a()
        bloco_b()
    finally:
        tc_clear()
        print("Interfaces limpas (tc qdisc del).")
        if "--keep" not in sys.argv:
            sh("docker compose down", check=False)
    sh(f"{sys.executable} analyze_n3.py")
