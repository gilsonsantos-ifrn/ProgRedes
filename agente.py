import socket, json, struct
from funções import *

AGENT_IP  = socket.gethostbyname(socket.gethostname())
MANAGER_IP = None
PORT = 45678

def StartAgent():
    ADDR = ("0.0.0.0", PORT)
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(ADDR)
    server.listen()
    print(f"[*] Agente online em {ADDR[0]}:{ADDR[1]}")

    while True:
        conn, addr = server.accept()
        print(f"[+] Gerente conectado: {addr}")
        
        try:
            while True:
                comando = conn.recv(1).decode('utf-8')
                if not comando: break

                resposta_dict = {}

                if comando == 'G':
                    resposta_dict = json.loads(GetProcs()) 
                elif comando == 'P':
                    pid_data = conn.recv(4)
                    pid = struct.unpack('!I', pid_data)[0]
                    resposta_dict = GetEspecificProc(pid)
                elif comando == 'C':
                    resposta_dict = json.loads(GetTopCPU())
                elif comando == 'M':
                    resposta_dict = json.loads(GetTopMemory())
                elif comando == 'H':
                    resposta_dict = GetHardware()
                
                json_payload = json.dumps(resposta_dict).encode('utf-8')
                tamanho_payload = struct.pack('!I', len(json_payload))
                
                conn.sendall(tamanho_payload + json_payload)

        except ConnectionResetError:
            print(f"[-] Gerente {addr} desconectado abruptamente.")
        finally:
            conn.close()

if __name__ == "__main__":   
    MANAGER_IP = IpCheck()    
    StartAgent()