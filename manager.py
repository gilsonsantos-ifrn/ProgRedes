import socket, struct, json, threading

agentes_conectados = {}

def handle_agente(conn, addr):
    ip_agente = addr[0]
    print(f"\n[+] Novo agente registrado: {ip_agente}")
    agentes_conectados[ip_agente] = conn
    try:
        while True:
            if conn.fileno() == -1: break # Conexão fechada
    except:
        pass
    del agentes_conectados[ip_agente]
    print(f"\n[-] Agente {ip_agente} saiu.")

def enviar_comando(ip, comando, param=None):
    if ip not in agentes_conectados:
        print("Agente não encontrado.")
        return

    conn = agentes_conectados[ip]
    try:
        # Envia comando (1 byte)
        conn.send(comando.encode('utf-8'))
        
        # Se for comando 'P', envia o PID em 4 bytes
        if comando == 'P' and param:
            conn.send(struct.pack('!I', int(param)))

        # Recebe o tamanho da resposta (4 bytes)
        raw_size = conn.recv(4)
        if not raw_size: return
        size = struct.unpack('!I', raw_size)[0]

        # Recebe o JSON completo baseado no tamanho
        data = b""
        while len(data) < size:
            packet = conn.recv(size - len(data))
            if not packet: break
            data += packet
        
        return json.loads(data.decode('utf-8'))
    except Exception as e:
        print(f"Erro na comunicação: {e}")
        return None

def menu_interativo():
    while True:
        print("\n--- GERENTE DE AGENTES ---")
        print(f"Agentes ativos: {list(agentes_conectados.keys())}")
        print("Comandos: G (Geral), P (Proc Específico), C (Top CPU), M (Top Mem), H (Hardware), Q (Sair)")
        
        escolha = input("Selecione [Comando] [IP] (ex: G 192.168.1.5): ").split()
        if not escolha: continue
        
        cmd = escolha[0].upper()
        if cmd == 'Q': break
        
        if len(escolha) < 2:
            print("Formato inválido. Use: COMANDO IP")
            continue
            
        target_ip = escolha[1]
        
        if cmd == 'P':
            pid = input("Digite o PID: ")
            res = enviar_comando(target_ip, cmd, pid)
        else:
            res = enviar_comando(target_ip, cmd)
            
        print(json.dumps(res, indent=4))

# Thread para aceitar conexões de agentes
def accept_connections():
    
    MANAGER_IP = "192.168.1.188"
    PORT = 45678
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((MANAGER_IP, PORT))
    server.listen()
    print(f"Servidor gerente rodando em {MANAGER_IP}:{PORT}")
    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_agente, args=(conn, addr), daemon=True)
        thread.start()

if __name__ == "__main__":
    # Inicia escuta em background
    threading.Thread(target=accept_connections, daemon=True).start()
    menu_interativo()