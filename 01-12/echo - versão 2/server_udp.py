import socket

# ----------------------------------------------------------------------
HOST_IP_SERVER  = '192.168.1.188'           # Definindo o IP do servidor (vazio significa aceitar conexões em todas as interfaces)
HOST_PORT       = 50000                     # Definindo a porta

BUFFER_SIZE     = 10                        # Tamanho do buffer 
CODE_PAGE       = 'utf-8'                   # Definindo a página de 
                                            # codificação de caracteres
# ----------------------------------------------------------------------

# Criando o socket (socket.AF_INET -> IPV4 / socket.SOCK_DGRAM -> UDP)
sockServer = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Ligando o socket à porta
sockServer.bind( (HOST_IP_SERVER, HOST_PORT) ) 

# Definindo um timeout (tempo de vida) para o socket
sockServer.settimeout(0.5)

print('\nRecebendo Mensagens...')
print('Pressione CTRL+C para sair do servidor...\n')
print('-'*100 + '\n')

try:
    while True:
        try:
            # Usamos o BUFFER_SIZE (10) para ler o tamanho, que é um número pequeno
            byteTamanhoMensagem, tuplaCliente = sockServer.recvfrom(BUFFER_SIZE)
            
            try:
                # Tenta converter o dado recebido para inteiro
                tamanho_str = byteTamanhoMensagem.decode(CODE_PAGE)
                intTamanhoMensagem = int(tamanho_str)
                
            except ValueError:
                # O dado recebido não é um número. Significa que o pacote de mensagem 
                # (exemplo: 'teste' chegou antes do pacote de tamanho)
                print(f"AVISO: Pacote inválido recebido de {tuplaCliente}. Dado: '{tamanho_str}'. Descartando e esperando o tamanho.")
                continue

            # Se chegou aqui, intTamanhoMensagem é um número válido

            # Define o tamanho de leitura: BUFFER_SIZE ou o tamanho real da mensagem, o que for maior.
            tamanho_leitura = max(BUFFER_SIZE, intTamanhoMensagem) 

            # Recebe a mensagem real usando o tamanho de leitura ajustado
            byteMensagem, tuplaCliente = sockServer.recvfrom(tamanho_leitura)

        except socket.timeout:
            continue
        else:
            # Obtendo o nome (HOST) do cliente
            strNomeHost = socket.gethostbyaddr(tuplaCliente[0])[0].split('.')[0].upper()

            # Imprimindo a mensagem recebida convertendo de bytes para string
            strMensagem = byteMensagem.decode(CODE_PAGE)
            print(f'{tuplaCliente} -> {strNomeHost}: {strMensagem}')

            # Invertendo a mensagem
            bytesMensagemRetorno = strMensagem[::-1].encode(CODE_PAGE)

            # Enviando o tamanho da mensagem de retorno ao cliente
            bytesTamanhoRetorno = str(len(bytesMensagemRetorno)).encode(CODE_PAGE)
            sockServer.sendto(bytesTamanhoRetorno, tuplaCliente)
            
            # Devolvendo a mensagem de retorno ao cliente
            sockServer.sendto(bytesMensagemRetorno, tuplaCliente)

except KeyboardInterrupt:
    print('\nAVISO: Foi Pressionado CTRL+C...\nSaindo do Servidor...\n\n')
finally:
    # Fechando o socket
    sockServer.close()
    print('Servidor finalizado com sucesso...\n\n')