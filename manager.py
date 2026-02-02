import socket
import struct
import json
import threading

# Dicionário global para armazenar agentes conectados { "Endereço": socket_obj }
agentes_ativos = {}

def tratar_comunicacao(conn, comando, param=None):
    try:
        # 1. Enviar o comando (1 byte)
        conn.sendall(comando.encode('utf-8'))
        
        # 2. Se for comando 'P', enviar o PID (4 bytes)
        if comando == 'P' and param:
            conn.sendall(struct.pack('!I', int(param)))

        # 3. RECEBER O TAMANHO (Exatamente 4 bytes)
        raw_size = conn.recv(4)
        if not raw_size: return {"erro": "Agente desconectado"}
            
        size = struct.unpack('!I', raw_size)[0]

        # 4. RECEBER O JSON
        data = b""
        while len(data) < size:
            chunk = conn.recv(min(size - len(data), 4096))
            if not chunk: break
            data += chunk
            
        return json.loads(data.decode('utf-8'))
    except Exception as e:
        return {"erro": str(e)}

def aguardar_agentes():
    """Thread que fica aceitando novas conexões de agentes"""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(('0.0.0.0', 45678)) # O gerente ouve na porta 45678
    server.listen(10)
    
    while True:
        conn, addr = server.accept()
        id_agente = f"{addr[0]}:{addr[1]}"
        agentes_ativos[id_agente] = conn
        print(f"\n[+] Novo Agente conectado: {id_agente}")
        print("Pressione ENTER para atualizar o menu...")

def iniciar_gerente():
    # Inicia a thread de escuta em background
    thread_escuta = threading.Thread(target=aguardar_agentes, daemon=True)
    thread_escuta.start()

    print("[*] Gerente iniciado. Aguardando agentes se reportarem...")

    while True:
        if not agentes_ativos:
            input("\nNenhum agente conectado. Pressione ENTER para verificar novamente...")
            continue

        print("\n--- AGENTES CONECTADOS ---")
        lista_ips = list(agentes_ativos.keys())
        for i, ip in enumerate(lista_ips):
            print(f"[{i}] {ip}")
        
        try:
            alvo = input("\nEscolha o índice do agente (ou 'S' para sair): ")
            if alvo.upper() == 'S': break
            
            idx = int(alvo)
            ip_escolhido = lista_ips[idx]
            sock = agentes_ativos[ip_escolhido]

            print(f"\nMenu ({ip_escolhido}): [G]eral, [P]rocesso, [C]PU, [M]emoria, [H]ardware, [V]oltar")
            opcao = input("Escolha: ").upper()

            if opcao == 'V': continue
            
            param = None
            if opcao == 'P':
                param = input("Digite o PID: ")

            resultado = tratar_comunicacao(sock, opcao, param)
            
            # Se der erro de conexão, remove o agente da lista
            if isinstance(resultado, dict) and "erro" in resultado:
                print(f"[-] Erro: {resultado['erro']}. Removendo agente.")
                del agentes_ativos[ip_escolhido]
            else:
                print("\n--- RESPOSTA ---")
                print(json.dumps(resultado, indent=4))

        except (ValueError, IndexError):
            print("Seleção inválida.")
        except Exception as e:
            print(f"Ocorreu um erro: {e}")

if __name__ == "__main__":
    iniciar_gerente()