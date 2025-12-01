# Importando a biblioteca SOCKET
import socket

# ----------------------------------------------------------------------
HOST_IP_SERVER = '192.168.1.188'    # Definindo o IP do servidor
HOST_PORT      = 50000              # Definindo a porta
TUPLA_SERVER   = (HOST_IP_SERVER, HOST_PORT)

BUFFER_SIZE    = 10                 # Tamanho do buffer (MANTIDO EM 10)
CODE_PAGE      = 'utf-8'            # Definindo a página de
                                    # codificação de caracteres
# ----------------------------------------------------------------------

# Criando o socket (socket.AF_INET -> IPV4 / socket.SOCK_DGRAM -> UDP)
sockClient = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

print('\n\nPara sair digite SAIR...\n\n')

while True:
    # Informando a mensagem a ser enviada para o servidor
    strMensagem = input('Digite a mensagem: ')

    # Saindo do Cliente quando digitar SAIR
    if strMensagem.lower().strip() == 'sair': break

    # Enviando o tamanho da mensagem ao servidor
    bytesTamanhoMensagem = str(len(strMensagem)).encode(CODE_PAGE)
    sockClient.sendto(bytesTamanhoMensagem, TUPLA_SERVER)
    
    # Enviando a mensagem ao servidor      
    sockClient.sendto(strMensagem.encode(CODE_PAGE), TUPLA_SERVER)

    # Recebendo o tamanho da mensagem de retorno. Usamos o BUFFER_SIZE inicial 
    bytesTamanhoRetorno, tuplaOrigem = sockClient.recvfrom(BUFFER_SIZE)
    intTamanhoRetorno = int(bytesTamanhoRetorno.decode(CODE_PAGE))
    
    # Definindo o tamanho do buffer de leitura para a mensagem real
    tamanho_leitura = max(BUFFER_SIZE, intTamanhoRetorno) # Garante que a leitura seja de pelo menos BUFFER_SIZE (10)

    # Recebendo a mensagem de retorno com o tamanho de leitura novo
    bytesMensagemRetorno, tuplaOrigem = sockClient.recvfrom(tamanho_leitura)

    strNomeHost = socket.gethostbyaddr(tuplaOrigem[0])[0].split('.')[0].upper()
    print(f'{tuplaOrigem} -> {strNomeHost}: {bytesMensagemRetorno.decode(CODE_PAGE)}')

# Fechando o socket
sockClient.close()