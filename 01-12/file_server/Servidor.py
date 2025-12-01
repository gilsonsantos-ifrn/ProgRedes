import socket

# ----------------------------------------------------------------------
HOST_IP_SERVER = '192.168.1.188'        # Usando localhost para testes. Mude para o seu IP se for usar em rede.
HOST_PORT      = 50000                  # Definindo a porta
BUFFER_SIZE    = 1024                   # Tamanho do buffer (para chunks de arquivo)
CODE_PAGE      = 'utf-8'                # Codificação de caracteres
EOF_MARKER     = b'FIM_DO_ARQUIVO_UDP'  # Marcador para indicar o fim do arquivo
# ----------------------------------------------------------------------

# Criando o socket (socket.AF_INET -> IPV4 / socket.SOCK_DGRAM -> UDP)
sockServer = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Ligando o socket à porta
try:
    sockServer.bind( (HOST_IP_SERVER, HOST_PORT) )
    print(f'Servidor ativo em {HOST_IP_SERVER}:{HOST_PORT}')
except Exception as e:
    print(f'ERRO ao ligar o socket: {e}')
    exit()

print('\nAguardando solicitações de arquivos...')
print('Pressione CTRL+C para sair do servidor...\n')
print('-'*100 + '\n')

def send_file(filename, client_address):
    """Lê um arquivo em chunks e envia cada chunk ao cliente via UDP."""
    try:
        # Abre o arquivo em modo de leitura binária
        with open(filename, 'rb') as f:
            print(f"INFO: Enviando arquivo '{filename}' para {client_address}")
            
            # Laço para ler e enviar o arquivo em pedaços (chunks)
            while True:
                # Lê um pedaço do arquivo
                bytes_read = f.read(BUFFER_SIZE)
                
                # Se não há mais bytes para ler, sai do loop
                if not bytes_read:
                    break
                
                # Envia o pedaço lido ao cliente
                sockServer.sendto(bytes_read, client_address) 
                
        # Envia o marcador de fim de arquivo (EOF)
        sockServer.sendto(EOF_MARKER, client_address)
        print(f"SUCESSO: Transferência de '{filename}' concluída para {client_address}")

    except FileNotFoundError:
        print(f"ERRO: Arquivo '{filename}' não encontrado.")
        error_msg = f"ERRO: Arquivo '{filename}' não encontrado no servidor.".encode(CODE_PAGE)
        sockServer.sendto(error_msg, client_address)
        # Envia o EOF_MARKER para o cliente parar de esperar dados
        sockServer.sendto(EOF_MARKER, client_address)
        
    except Exception as e:
        print(f"ERRO inesperado durante o envio: {e}")
        # Envia o EOF_MARKER em caso de erro
        sockServer.sendto(EOF_MARKER, client_address)

try:
    while True:
        try:
            # Recebendo a solicitação do cliente (o nome do arquivo)
            byteMensagem, tuplaCliente = sockServer.recvfrom(BUFFER_SIZE)
            
            # Decodifica a mensagem para obter o nome do arquivo
            filename = byteMensagem.decode(CODE_PAGE).strip()
            
            print(f'\nSOLICITAÇÃO: Cliente {tuplaCliente} solicitou o arquivo: "{filename}"')
            
            # Chama a função para enviar o arquivo
            send_file(filename, tuplaCliente)
            
        except socket.timeout:
            continue
        except socket.error as e:
             # Ignora Timeouts de recvfrom se não foi setado no socket
             if 'timed out' not in str(e):
                print(f"ERRO no socket (recvfrom): {e}")
                break
        except Exception as e:
            print(f"ERRO geral: {e}")
            break

except KeyboardInterrupt:
    print('\nAVISO: Foi Pressionado CTRL+C...\nSaindo do Servidor...\n\n')
finally:
    # Fechando o socket
    sockServer.close()
    print('Servidor finalizado com sucesso...\n\n')