import socket
import os
import time

# ----------------------------------------------------------------------
HOST_IP_SERVER = '192.168.1.188'        # Definindo o IP do servidor 
HOST_PORT      = 50000                  # Definindo a porta
BUFFER_SIZE    = 1024                   # Tamanho do buffer (igual ao do servidor)
CODE_PAGE      = 'utf-8'                # Codificação de caracteres
EOF_MARKER     = b'FIM_DO_ARQUIVO_UDP'  # Marcador de fim de arquivo
# ----------------------------------------------------------------------

# Criando o socket (socket.AF_INET -> IPV4 / socket.SOCK_DGRAM -> UDP)
sockClient = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

print('\n--- Cliente UDP de Transferência de Arquivos ---\n')

while True:
    # Informando o nome do arquivo a ser solicitado
    strMensagem = input('Digite o nome do arquivo para baixar (ou SAIR): ')

    # Saindo do Cliente quando digitar SAIR
    if strMensagem.lower().strip() == 'sair': 
        break

    filename_request = strMensagem.strip()
    
    if not filename_request:
        print("Nome do arquivo não pode ser vazio.")
        continue

    # Enviando a solicitação do nome do arquivo
    print(f"INFO: Solicitando o arquivo '{filename_request}' ao servidor...")
    
    try:
        bytesMensagem = filename_request.encode(CODE_PAGE) 
        sockClient.sendto(bytesMensagem, (HOST_IP_SERVER, HOST_PORT))
    except Exception as e:
        print(f"ERRO ao enviar solicitação: {e}")
        continue
        
    # Preparando para receber o arquivo
    received_filename = "RECEIVED_" + os.path.basename(filename_request)
    file_bytes = 0
    start_time = time.time()
    
    print(f"INFO: Tentando receber dados e salvar como '{received_filename}'...")

    # Define um timeout para que o cliente não espere indefinidamente
    sockClient.settimeout(5.0) 

    try:
        # Abre o arquivo localmente para escrita binária
        with open(received_filename, 'wb') as f:
            while True:
                # Recebe um chunk de dados
                data, server_address = sockClient.recvfrom(BUFFER_SIZE)
                
                # Verifica se o marcador de fim de arquivo foi recebido
                if data == EOF_MARKER:
                    print("INFO: Marcador de FIM de Arquivo recebido.")
                    break
                
                # Escreve os dados recebidos no arquivo local
                f.write(data)
                file_bytes += len(data)
                
    except socket.timeout:
        print("\nAVISO: Timeout! O servidor não respondeu a tempo ou a transmissão foi interrompida.")
    except Exception as e:
        print(f"ERRO durante o recebimento/escrita do arquivo: {e}")
    else:
        end_time = time.time()
        # Se a transferência foi concluída 
        if file_bytes > 0:
            print(f'\nSUCESSO: Arquivo recebido e salvo como "{received_filename}"')
            print(f'Tamanho: {file_bytes} bytes | Tempo: {end_time - start_time:.2f}s')
        else:
            print("O arquivo salvo está vazio, removendo...")
            os.remove(received_filename) # Remove o arquivo 
            
# Fechando o socket
sockClient.close()
print('\nCliente finalizado com sucesso...\n\n')