import socket, json, struct
from funções import *

# Porta padrão do Gerente
PORT = 45678

def StartAgent(manager_ip):
    # O Agente agora tenta se CONECTAR ao endereço do Gerente
    ADDR = (manager_ip, PORT)
    
    try:
        # Criamos o socket como CLIENTE
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        print(f"[*] Tentando conectar ao Gerente em {manager_ip}:{PORT}...")
        sock.connect(ADDR)
        print(f"[+] Conectado ao Gerente com sucesso!")

        try:
            while True:
                # O Agente fica esperando o comando de 1 byte vindo do Gerente
                comando_raw = sock.recv(1)
                if not comando_raw:
                    print("[-] Conexão encerrada pelo Gerente.")
                    break
                
                comando = comando_raw.decode('utf-8')
                resposta_dict = {}

                # Lógica de processamento de comandos
                if comando == 'G':
                    resposta_dict = json.loads(GetProcs()) 
                elif comando == 'P':
                    # Recebe o PID (4 bytes)
                    pid_data = sock.recv(4)
                    if len(pid_data) < 4: break
                    pid = struct.unpack('!I', pid_data)[0]
                    resposta_dict = GetEspecificProc(pid)
                elif comando == 'C':
                    resposta_dict = json.loads(GetTopCPU())
                elif comando == 'M':
                    resposta_dict = json.loads(GetTopMemory())
                elif comando == 'H':
                    # Certifique-se que sua função GetHardware() retorne um DICIONÁRIO
                    # Se retornar string JSON, use json.loads(GetHardware())
                    resposta_dict = GetHardware()
                
                # Prepara o envio do JSON de volta
                json_payload = json.dumps(resposta_dict).encode('utf-8')
                tamanho_payload = struct.pack('!I', len(json_payload))
                
                # Envia o cabeçalho de 4 bytes + o conteúdo JSON
                sock.sendall(tamanho_payload + json_payload)

        except (ConnectionResetError, BrokenPipeError):
            print(f"[-] Perda de conexão com o Gerente.")
        finally:
            sock.close()

    except Exception as e:
        print(f"[-] Não foi possível conectar ao Gerente: {e}")

if __name__ == "__main__":
    # Supondo que sua função IpCheck() peça o IP do Gerente ao usuário
    # ou valide um IP passado.
    MANAGER_IP = IpCheck()     
    StartAgent(MANAGER_IP)