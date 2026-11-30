# TP3 – Redes II (CUBIC vs BBR e 0-RTT)

## Executar
```bash
sudo modprobe tcp_bbr          # BBR precisa estar no kernel do host (Docker usa o kernel do host)
pip install -r requirements.txt
python3 run_n3.py              # sobe contêineres, roda E01–E06 x5, gera results/*.csv e gráficos, limpa tc
```
Requer Docker Compose v2 e openssl. Se o aviso "curl sem HTTP3" aparecer, troque a imagem base de `Dockerfile.client`
por uma build de curl com HTTP/3 (ex.: `ymuski/curl-http3`).



