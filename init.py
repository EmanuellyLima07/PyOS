# IMPORTS
import time
import sys
import random

# ESTRUTURAS DE DADOS DO KERNEL

tabela_processos = [] # Tabela Global de Processos (RAM)
pid_counter = 1000
max_processos = 5
impressora_ocupada = False
pid_impressora = None
scanner_ocupado = False
pid_scanner = None
mensagens = {}

class PCB: # BLOCO DESCRITOR DE PROCESSO (Process Control Block)
    def __init__(self, nome, prioridade="média"):
        global pid_counter
        self.pid = pid_counter
        self.nome = nome
        self.estado = "PRONTO"  # Estados: PRONTO, EXECUTANDO, TERMINADO, BLOQUEADO, ZUMBI
        self.prioridade = prioridade
        self.ciclos_restantes = random.randint(2, 6) # Define quantos ciclos de CPU o processo precisa.
        pid_counter += 1

# FUNÇÕES E ESCALONADOR

def boot(): # SIMULADOR DE INICIALIZAÇÃO DO SISTEMA
    
    print("Iniciando PyOS Kernel v2.0...")
    time.sleep(1)
    print("Carregando módulos de memória [OK]")
    time.sleep(0.5)
    print("Iniciando escalonador de processos [OK]")
    time.sleep(0.5)
    print("Bem-vindo ao terminal.\nDigite 'help' para comandos.\n")

def spawn_process(nome, prioridade="média"): # Cria um novo processo e adiciona na tabela (RAM)
    
    if len(tabela_processos) >= max_processos:
        print("[Kernel] ERRO: Limite máximo de processos atingido (Out of Memory).")
        return
    
    novo_processo = PCB(nome, prioridade)
    tabela_processos.append(novo_processo)
    print(f"[Kernel] Processo '{nome}' criado com PID {novo_processo.pid}")
    

def escalonador_tick(): # Simula um ciclo (quantum) do processador executando a fila (Round Robin)
    prontos = [p for p in tabela_processos if p.estado == "PRONTO"]

    if not prontos:
        print("[CPU] Ociosa (Idle). Nenhum processo na fila de prontos.")
        return
    
    prioridade = {
        "alta": 0,
        "média": 1,
        "baixa": 2
    }
    
    prontos.sort(key=lambda p: prioridade.get(p.prioridade, 1))

    processo_atual = prontos[0]

    # CHAVEAMENTO DE CONTEXTO: Entrando na CPU
    processo_atual.estado = "EXECUTANDO"
    print(f"\n[CPU] Executando PID {processo_atual.pid} ({processo_atual.nome})...")
    time.sleep(1)
    
    # Decrementa o trabalho necessário (simula que ele fez progresso)
    processo_atual.ciclos_restantes -= 1
    
    # Verifica se o processo terminou seu trabalho
    if processo_atual.ciclos_restantes <= 0:
        processo_atual.estado = "ZUMBI"
        print(f"[Kernel] Processo PID {processo_atual.pid} terminou e entrou no estado ZUMBI.")
        
    else:
        # CHAVEAMENTO DE CONTEXTO: Saindo da CPU por preempção (acabou o tempo dele)
        processo_atual.estado = "PRONTO"
        # Tira do início da fila e coloca no final (Round Robin)
        tabela_processos.remove(processo_atual)
        tabela_processos.append(processo_atual)
        print(f"[Kernel] Chaveamento de contexto. PID {processo_atual.pid} pausado e movido para o fim da fila.")

def block_process(pid):
    for p in tabela_processos:
        if p.pid == pid:
            p.estado = "BLOQUEADO"
            print(f"[Kernel] Processo PID {pid} bloqueado.")
            return
        
    print(f"[Kernel] ERRO:Processo PID {pid} não encontrado.")

def unblock_process(pid):
    for p in tabela_processos:
        if p.pid == pid and p.estado == "BLOQUEADO":
            p.estado = "PRONTO"
            print(f"[Kernel] Processo PID {pid} desbloqueado.")
            return
        
    print(f"[Kernel] ERRO: Processo PID {pid} não encontrado.")

def run_process():
    print("[Kernel] Inicializando processos...\n")

    while any(p.estado in ["PRONTO", "EXECUTANDO"] for p in tabela_processos):
        escalonador_tick()
        time.sleep(0.5) 

    print("\n[Kernel] Todos os processos foram executados.")
    limpar_zumbis()

def use_impressora(pid):
    global impressora_ocupada, pid_impressora
    
    if impressora_ocupada:
        print(f"[Kernel] Impressora ocupada. PID {pid} bloqueado.")
        block_process(pid)
        return
    
    impressora_ocupada = True
    pid_impressora = pid
    print(f"[Kernel] PID {pid} está usando a impressora.")

def release_impressora():
    global impressora_ocupada, pid_impressora
    
    if not impressora_ocupada:
        print(f"[Kernel] Impressora já está livre.")
        return
    
    pid_antigo = pid_impressora

    impressora_ocupada = False
    pid_impressora = None
    print(f"[Kernel] PID {pid_antigo} liberou a impressora. Impressora disponível.")

    for p in tabela_processos:
        if p.estado == "BLOQUEADO":
            p.estado = "PRONTO"
    
def use_scanner(pid):
    global scanner_ocupado, pid_scanner
    
    if scanner_ocupado:
        print(f"[Kernel] Scanner ocupado pelo PID {pid_scanner}.")
        return

    scanner_ocupado = True
    pid_scanner = pid
    print(f"[Kernel] PID {pid} está usando o scanner.")

def release_scanner():
    global scanner_ocupado, pid_scanner
    
    if not scanner_ocupado:
        print(f"[Kernel] Scanner já está livre.")
        return
    
    pid_antigo = pid_scanner

    scanner_ocupado = False
    pid_scanner = None
    print(f"[Kernel] PID {pid_antigo} liberou o scanner. Scanner disponível.")

def detect_deadlock():
    if impressora_ocupada and scanner_ocupado:
        print("[Kernel ALERTA] DEADLOCK DETECTADO!")
        print(f"PID {pid_impressora} e PID {pid_scanner} estão bloqueados esperando um pelo outro.")

def limpar_zumbis():
    global tabela_processos
    zumbis = [p for p in tabela_processos if p.estado == "ZUMBI"]
    
    if not zumbis:
        print("[Kernel] Nenhum processo zumbi para limpar.")
        return
    
    tabela_processos = [p for p in tabela_processos if p.estado != "ZUMBI"]

    print("[Kernel] Processos zumbis removidos.")

def fork_process(pid):
    for p in tabela_processos:
        if p.pid == pid:
            if len(tabela_processos) >= max_processos:
                print("[Kernel] ERRO: Out of Memory.")
                return
            clone = PCB(p.nome,p.prioridade)
            clone.ciclos_restantes = p.ciclos_restantes
            tabela_processos.append(clone)

            print(f"[Kernel] Processo PID {pid} clonado com sucesso.")
            print(f"Novo PID: {clone.pid}")
            return
    print(f"[Kernel] ERRO: PID {pid} não encontrado.")

def send_message(origem, destino, mensagem):
    if not any(p.pid == destino for p in tabela_processos):
        print("[Kernel] PID destino não encontrado.")
        return

    if destino not in mensagens:
        mensagens[destino] = []
    mensagens[destino].append(f"Mensagem de PID {origem}: {mensagem}")
    print("[Kernel] Mensagem enviada.")

def read_messages(pid):
    if pid not in mensagens:
        print("[Kernel] Sem mensagens para este PID.")
        return
    print("\n= = = CAIXA DE MENSAGENS: = = =")

    for msg in mensagens[pid]:
        print(msg)
    mensagens[pid] = []

# INTERFACE COM O USUÁRIO (SHELL)

def shell(): # O laço principal que aguarda comandos do usuário
    global tabela_processos
    
    while True:
        try:
            # O Prompt do nosso SO
            comando = input("root@pyos:~# ").strip().lower().split()
            
            # Evita erro se o usuário apertar Enter vazio
            if not comando:
                continue
                
            acao = comando[0]
            
            if acao == "exit":
                print("Desligando o sistema...")
                break
                
            elif acao == "help":
                print("Comandos disponíveis:")
                print("  spawn [nome] - Cria um novo processo")
                print("  ps           - Lista os processos ativos")
                print("  cpu          - Executa 1 ciclo do processador (Escalonador)")
                print("  run                 - Executa todos os processos")
                print("  block [PID]         - Bloqueia processo")
                print("  unblock [PID]       - Desbloqueia processo")
                print("  use_impressora      - Solicita impressora")
                print("  release_impressora  - Libera impressora")
                print("  use_scanner         - Solicita scanner")
                print("  release_scanner     - Libera scanner")
                print("  deadlock            - Detecta deadlock")
                print("  wait                - Remove processos zumbis")
                print("  fork [PID]          - Clona processo")
                print("  send                - Envia mensagem IPC")
                print("  read                - Lê mensagens IPC")
                print("  kill [PID]   - Encerra um processo à força")
                print("  clear        - Limpa a tela")
                print("  exit         - Desliga o sistema")
                
            elif acao == "clear":
                print("\033[H\033[J", end="")  # Código ANSI para limpar terminal
                
            elif acao == "spawn":
                if len(comando) > 1:
                    prioridade = "média"

                    if len(comando) > 2:
                        prioridade = comando[2]
                    spawn_process(comando[1], prioridade)
                else:
                    print("Uso correto: spawn [nome] [prioridade]")
                    
            elif acao == "ps": # Formatação em colunas para ficar parecido com o Linux
                print(f"{'PID':<6} | {'NOME':<12} | {'ESTADO':<12} | {'CICLOS RESTANTES'} | {'PRIORIDADE'}")
                print("-" * 55)
                for p in tabela_processos:
                    print(f"{p.pid:<6} | {p.nome[:12]:<12} | {p.estado:<12} | {p.ciclos_restantes} | {p.prioridade}")
                if not tabela_processos:
                    print("Nenhum processo em execução.")
                    
            elif acao == "kill":
                if len(comando) > 1:
                    try:
                        alvo = int(comando[1])
                        # Recria a lista mantendo todos, exceto o alvo
                        tabela_processos = [p for p in tabela_processos if p.pid != alvo]
                        print(f"[Kernel] Sinal SIGKILL enviado. PID {alvo} destruído.")
                    except ValueError:
                        print("ERRO: O PID deve ser um número inteiro.")
                else:
                    print("Uso correto: kill [PID]")
                    
            elif acao == "cpu":
                escalonador_tick()

            elif acao == "block":
                if len(comando) > 1:
                    block_process(int(comando[1]))
            
            elif acao == "unblock":
                if len(comando) > 1:
                    unblock_process(int(comando[1]))

            elif acao == "run":
                run_process()

            elif acao == "use_impressora":
                if len(comando) > 1:
                    use_impressora(int(comando[1]))
            
            elif acao == "release_impressora":
                release_impressora()

            elif acao == "use_scanner":
                if len(comando) > 1:
                    use_scanner(int(comando[1]))

            elif acao == "release_scanner":
                release_scanner()

            elif acao == "wait":
                limpar_zumbis()

            elif acao == "deadlock":
                detect_deadlock()
            
            elif acao == "fork":
                if len(comando) > 1:
                    fork_process(int(comando[1]))

            elif acao == "send":
                if len(comando) > 3:
                    origem = int(comando[1])
                    destino = int(comando[2])
                    mensagem = " ".join(comando[3:])
                    send_message(origem, destino, mensagem)
            elif acao == "read":
                if len(comando) > 1:
                    read_messages(int(comando[1]))
            

            else:
                print(f"bash: {acao}: comando não encontrado. Digite 'help'.")
                
        # Intercepta o Ctrl+C para não "quebrar" o simulador com erro feio
        except KeyboardInterrupt:
            print("\nPor favor, use 'exit' para sair do PyOS.")

# INÍCIO DO SISTEMA

if __name__ == "__main__":
    boot()
    shell()