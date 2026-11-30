# Terceira Avaliação – Redes de Computadores II

## Análise Experimental de TCP CUBIC vs. BBR e HTTP/2 vs. HTTP/3

**Universidade Federal do Piauí (UFPI)**  
**Campus Senador Helvídio Nunes de Barros – CSHNB**  
**Disciplina:** Redes de Computadores II

---

## 1. Sobre o projeto

Este projeto tem como objetivo realizar uma análise experimental de mecanismos de controle de congestionamento TCP e protocolos HTTP modernos, utilizando um ambiente de rede virtualizado com Docker.

São investigados dois cenários principais:

- Comparação entre os algoritmos de controle de congestionamento TCP CUBIC e TCP BBR.
- Comparação do tempo de resposta entre HTTP/2 e HTTP/3, considerando conexões QUIC novas e reutilizadas.

A infraestrutura utiliza contêineres Docker, emulação de condições de rede com `tc netem` e scripts Python para automatizar os experimentos e analisar os resultados.

Os experimentos são executados automaticamente, com cinco repetições para cada cenário.

## 2. Objetivos

### 2.1 Objetivo geral

Avaliar experimentalmente o comportamento de diferentes mecanismos de transporte e protocolos de aplicação em condições controladas de rede.

### 2.2 Objetivos específicos

- Comparar o desempenho do TCP CUBIC e TCP BBR.
- Avaliar os efeitos de atraso e perda de pacotes na vazão TCP.
- Investigar o comportamento do HTTP/2 e HTTP/3.
- Comparar o tempo até o primeiro byte (TTFB).
- Avaliar o impacto da reutilização de conexões QUIC.
- Automatizar a execução dos experimentos.
- Gerar gráficos e tabelas para interpretação dos resultados.

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3 | Automação e análise dos experimentos |
| Docker | Virtualização do ambiente experimental |
| Docker Compose | Orquestração dos contêineres |
| Linux/WSL2 | Ambiente de execução |
| TCP CUBIC | Algoritmo de controle de congestionamento |
| TCP BBR | Algoritmo de controle de congestionamento |
| HTTP/2 | Protocolo de aplicação |
| HTTP/3 | Protocolo de aplicação baseado em QUIC |
| QUIC | Protocolo de transporte utilizado pelo HTTP/3 |
| TLS 1.3 | Segurança da comunicação |
| Caddy | Servidor web |
| iperf3 | Testes de vazão TCP |
| tc netem | Emulação de atraso e perda de pacotes |
| Matplotlib | Geração de gráficos |
| Pandas | Processamento dos dados experimentais |

## 4. Arquitetura do ambiente experimental

O ambiente utiliza três contêineres conectados por uma rede Docker do tipo bridge.

| Contêiner | Endereço IP | Função |
|---|---|---|
| server_tcp_cc | 172.20.0.10 | Servidor TCP utilizado nos testes de vazão |
| server_http3_quic | 172.20.0.30 | Servidor web Caddy com suporte a HTTP/2 e HTTP/3 |
| client_bench | 172.20.0.50 | Cliente responsável pela execução dos testes |

A rede Docker utiliza a sub-rede `172.20.0.0/16`.

Os contêineres que precisam modificar parâmetros de rede recebem a capacidade `NET_ADMIN`, permitindo a utilização de ferramentas como `tc`.

### 4.1 Fluxo geral

1. O Docker Compose cria a rede e os contêineres.
2. O cliente inicia as conexões com os servidores.
3. O script de automação configura as condições de rede.
4. Os experimentos são executados.
5. Os dados coletados são armazenados em arquivos CSV.
6. O script de análise processa os dados.
7. São gerados gráficos e tabelas para interpretação.

## 5. Cenários experimentais

O projeto possui seis experimentos, divididos em dois blocos.

### 5.1 Bloco A – Controle de congestionamento TCP

O primeiro bloco compara o comportamento dos algoritmos CUBIC e BBR em diferentes condições de rede.

| Experimento | Algoritmo | Condição | Características |
|---|---|---|---|
| E01 | TCP CUBIC | LAN | Atraso aproximado de 1 ms de RTT, sem perda |
| E02 | TCP CUBIC | WAN | Atraso aproximado de 50 ms de RTT e perda de 2% |
| E03 | TCP BBR | WAN | Atraso aproximado de 50 ms de RTT e perda de 2% |

As métricas analisadas são:

- Vazão média;
- Desvio-padrão da vazão;
- Total de retransmissões TCP.

O objetivo é observar como as condições de rede influenciam o desempenho dos algoritmos de controle de congestionamento.

### 5.2 Bloco B – Comparação HTTP/2 e HTTP/3

O segundo bloco avalia o tempo até o primeiro byte (TTFB) em diferentes condições de estabelecimento e reutilização de conexão.

| Experimento | Protocolo | Condição |
|---|---|---|
| E04 | HTTP/2 | Conexão nova |
| E05 | HTTP/3 Cold | Nova conexão QUIC |
| E06 | HTTP/3 Warm | Reutilização de conexão QUIC |

Os testes são realizados em uma condição de rede WAN com aproximadamente 50 ms de RTT, sem perda configurada.

A principal métrica analisada é o TTFB, que representa o tempo entre a solicitação do recurso e o recebimento do primeiro byte da resposta.

**Observação importante sobre o E06:** o experimento avalia a reutilização de uma conexão QUIC já estabelecida. Portanto, o resultado deve ser interpretado como HTTP/3 Warm, e não como comprovação experimental de 0-RTT em uma nova conexão.

## 6. Requisitos para execução

Para executar o projeto, é necessário possuir:

- Windows 10 ou Windows 11;
- WSL2 com Ubuntu instalado;
- Docker Desktop;
- Integração do Docker Desktop com a distribuição Ubuntu;
- Python 3;
- Git, caso deseje clonar o repositório.

O Docker Desktop deve estar aberto e em execução antes de iniciar os experimentos.

### 6.1 Verificar as instalações

No terminal Ubuntu/WSL, execute:

```bash
python3 --version
docker --version
docker compose version
```

Os comandos devem retornar as versões instaladas.

## 7. Obtenção do projeto

Clone o repositório:

```bash
git clone https://github.com/wagnerka00/Terceira-Avalia-ao-RedesII.git
```

Entre na pasta do projeto:

```bash
cd Terceira-Avalia-ao-RedesII
```

Caso o projeto já esteja baixado e extraído, entre diretamente na pasta que contém os arquivos `run_n3.py`, `analyze_n3.py` e `docker-compose.yml`.

Exemplo de caminho no WSL:

```bash
cd "/mnt/c/Users/SEU_USUARIO/Downloads/TP3_Redes2_Aluno1_Aluno2/TP3"
```

Substitua `SEU_USUARIO` pelo nome do usuário do Windows e ajuste o caminho conforme a localização do projeto.

Confira os arquivos:

```bash
ls
```

## 8. Preparação do ambiente Python

Recomenda-se utilizar um ambiente virtual para instalar as dependências sem interferir em outras instalações Python.

Crie o ambiente virtual:

```bash
python3 -m venv .venv
```

Ative o ambiente:

```bash
source .venv/bin/activate
```

Atualize o pip:

```bash
python -m pip install --upgrade pip
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Caso o módulo `venv` não esteja instalado no Ubuntu:

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip
```

Depois, crie e ative novamente o ambiente virtual.

## 9. Configuração do TCP BBR

O experimento E03 utiliza o algoritmo TCP BBR.

Antes de iniciar os testes, execute:

```bash
sudo modprobe tcp_bbr
```

Verifique os algoritmos de controle de congestionamento disponíveis:

```bash
sysctl net.ipv4.tcp_available_congestion_control
```

O resultado deve incluir `bbr`.

Caso o algoritmo não apareça, verifique a disponibilidade do módulo no kernel utilizado pelo WSL.

## 10. Execução dos experimentos

Antes de executar o projeto:

1. Abra o Docker Desktop.
2. Aguarde a inicialização completa.
3. Abra o terminal Ubuntu/WSL.
4. Entre na pasta do projeto.
5. Ative o ambiente virtual.
6. Verifique a disponibilidade do TCP BBR.

Execute o script principal:

```bash
python3 run_n3.py
```

O arquivo `run_n3.py` é responsável por automatizar os experimentos.

Durante a execução, o script realiza as configurações necessárias, inicia os testes, coleta os dados e executa a etapa de análise prevista na implementação.

Cada experimento possui cinco repetições.

**Importante:**

- Não feche o terminal durante a execução.
- Não execute duas instâncias do script simultaneamente.
- Aguarde a finalização de todos os experimentos.
- Não modifique manualmente as configurações de rede durante os testes.

## 11. Análise dos resultados

O projeto possui um segundo script responsável pelo processamento dos dados coletados.

O arquivo `analyze_n3.py` realiza a análise dos resultados e gera os arquivos utilizados na avaliação experimental.

Para executar a análise separadamente, utilize:

```bash
python3 analyze_n3.py
```

Essa etapa pode ser executada novamente para gerar os resumos e gráficos a partir dos dados disponíveis.

## 12. Resultados experimentais

Os resultados devem ser interpretados considerando as condições de rede de cada experimento.

### 12.1 Bloco A – TCP CUBIC e BBR

A comparação permite observar:

- O comportamento do CUBIC em uma condição de rede com baixa latência;
- A redução de desempenho do CUBIC em uma condição com maior atraso e perda;
- O comportamento do BBR na mesma condição WAN;
- As diferenças de vazão e retransmissões entre os algoritmos.

### 12.2 Bloco B – HTTP/2 e HTTP/3

A comparação permite observar:

- O tempo de resposta do HTTP/2;
- O custo de estabelecimento de uma nova conexão QUIC;
- O comportamento do HTTP/3 com reutilização de conexão;
- A influência do reaproveitamento de conexão no TTFB.

A interpretação dos resultados deve considerar também o desvio-padrão e a quantidade de repetições realizadas.

## 13. Arquivos de resultados

Os dados e arquivos gerados pelos experimentos ficam organizados no diretório `results/`.

Para visualizar o conteúdo:

```bash
ls -lh results/
```

Os arquivos CSV armazenam os dados experimentais e os resumos estatísticos. Os arquivos de imagem representam os gráficos gerados pela análise, e a tabela LaTeX permite utilizar os resultados em documentos acadêmicos.

Os nomes exatos dos arquivos gerados podem ser conferidos diretamente no diretório `results/`.

## 14. Estrutura do projeto

A estrutura geral do projeto é organizada da seguinte maneira:

```text
Terceira-Avalia-ao-RedesII/
│
├── certs/
│   └── Certificados utilizados pelo servidor
│
├── results/
│   └── Dados e resultados experimentais
│
├── site/
│   └── Arquivos disponibilizados pelo servidor web
│
├── Caddyfile
│
├── docker-compose.yml
│
├── run_n3.py
│
├── analyze_n3.py
│
├── requirements.txt
│
└── README.md
```

### Principais arquivos

**docker-compose.yml**

Define os serviços, a rede Docker e as configurações necessárias para executar o ambiente experimental.

**run_n3.py**

Script responsável pela automação dos experimentos, configuração das condições de rede e coleta dos dados.

**analyze_n3.py**

Script responsável pelo processamento dos dados, análise estatística e geração dos gráficos e tabelas.

**Caddyfile**

Arquivo de configuração do servidor web Caddy.

**requirements.txt**

Lista as dependências Python necessárias para executar os scripts.

**certs/**

Armazena os certificados utilizados pelo servidor.

**site/**

Contém os arquivos disponibilizados pelo servidor web.

**results/**

Armazena os dados coletados e os resultados gerados durante os experimentos.

## 15. Solução de problemas

### 15.1 Docker não encontrado

Caso apareça:

```text
docker: command not found
```

Verifique se:

- O Docker Desktop está aberto;
- A integração WSL está habilitada;
- A distribuição Ubuntu está configurada nas opções do Docker Desktop.

Feche e abra novamente o terminal Ubuntu após alterar as configurações.

### 15.2 Erro no Docker Compose

Verifique a instalação:

```bash
docker compose version
```

Certifique-se de utilizar o Docker Desktop com suporte ao Docker Compose.

### 15.3 BBR não disponível

Execute:

```bash
sudo modprobe tcp_bbr
sysctl net.ipv4.tcp_available_congestion_control
```

Se o algoritmo continuar indisponível, verifique a versão do kernel e o suporte ao módulo.

### 15.4 Erro na instalação das dependências

Verifique se o ambiente virtual está ativado.

O terminal deve apresentar `(.venv)` no início da linha.

Execute novamente:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 15.5 Erros de permissão relacionados ao tc

O `tc netem` é utilizado para emular as condições de rede.

Os contêineres que precisam modificar configurações de rede devem possuir a capacidade `NET_ADMIN`, conforme definida no Docker Compose.

Verifique a mensagem de erro e as configurações dos serviços.

### 15.6 Contêineres permaneceram ativos após uma interrupção

Na pasta do projeto, execute:

```bash
docker compose down
```

Esse comando encerra e remove os contêineres e a rede criada pelo Docker Compose.

Ele não apaga os arquivos de resultados armazenados no diretório `results/`.

## 16. Encerramento

Após a conclusão dos experimentos, os dados coletados podem ser utilizados para análise, comparação e elaboração dos gráficos e tabelas apresentados no relatório.

O projeto demonstra, em um ambiente controlado, diferenças de comportamento entre algoritmos de controle de congestionamento e protocolos de aplicação modernos.

A automação permite repetir os experimentos e organizar os resultados para facilitar a análise experimental.

## 17. Autoria

**Wagner Kauan Mendes dos Santos**

Universidade Federal do Piauí – UFPI  
Campus Senador Helvídio Nunes de Barros – CSHNB

Disciplina: Redes de Computadores II

Repositório GitHub:

https://github.com/wagnerka00/Terceira-Avalia-ao-RedesII