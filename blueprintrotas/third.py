from flask import Blueprint, send_file, current_app, session, redirect, url_for, render_template, request, render_template_string, jsonify # type: ignore
import os
import openai
import random
import string
from datetime import datetime
import zipfile
from pathlib import Path
import time
import whisper
from pydub import AudioSegment
import shutil
import tiktoken
import sys
import multiprocessing

iakey = 'falseapikey'
iaopen = openai.OpenAI(api_key=iakey)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'supportpython')))

third_bp = Blueprint('third', __name__)

def dividir_texto_por_tokens(texto, limite_tokens=6000):
    # Inicializando o codificador (use o modelo que está sendo usado)
    enc = tiktoken.get_encoding("cl100k_base")  # Modelo GPT-3.5, altere conforme necessário
    tokens = enc.encode(texto)
    
    partes = []
    for i in range(0, len(tokens), limite_tokens):
        partes.append(enc.decode(tokens[i:i + limite_tokens]))
    
    return partes

def apagar_diretorio(diretorio):
    """
    Função para apagar um diretório e todos os seus conteúdos.
    
    :param diretorio: O caminho do diretório a ser apagado.
    """
    try:
        # Verifica se o diretório existe
        if os.path.exists(diretorio) and os.path.isdir(diretorio):
            shutil.rmtree(diretorio)  # Remove o diretório e tudo que está dentro dele
            print(f'Diretório "{diretorio}" apagado com sucesso!')
        else:
            print(f'O diretório "{diretorio}" não existe ou não é um diretório válido.')
    except Exception as e:
        print(f'Ocorreu um erro ao tentar apagar o diretório: {e}')
        
def compactar_diretorio_em_zip(diretorio_origem, arquivo_destino):
    """
    Compacta um diretório em um arquivo ZIP.
    
    :param diretorio_origem: Caminho do diretório a ser compactado.
    :param arquivo_destino: Caminho completo do arquivo ZIP de destino.
    """
    if not os.path.isdir(diretorio_origem):
        raise ValueError(f"O caminho {diretorio_origem} não é um diretório válido.")
    
    # Certifica-se de que o destino termine com '.zip'
    if not arquivo_destino.endswith('.zip'):
        arquivo_destino += '.zip'
    
    with zipfile.ZipFile(arquivo_destino, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(diretorio_origem):
            for file in files:
                file_path = os.path.join(root, file)
                # Adiciona os arquivos no zip sem os diretórios completos
                arcname = os.path.relpath(file_path, start=diretorio_origem)
                zipf.write(file_path, arcname)
    
    print(f"Diretório {diretorio_origem} foi compactado para {arquivo_destino}")
    
def ler_arquivo_txt(caminho_arquivo):
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8') as arquivo:
            conteudo = arquivo.read()
        return conteudo
    except FileNotFoundError:
        return "Arquivo não encontrado. Erro de transcrição."
    
def pegarreunioes(diretorio='C:/reunioes/pastas',buscarnome=False):
    listafinal = []
    # Listar todos os itens no diretório
    itens = os.listdir(diretorio)
    # Filtrar apenas os diretórios
    pastas = [item for item in itens if os.path.isdir(os.path.join(diretorio, item))]
    
    if buscarnome != False:
        pastas = [pasta for pasta in pastas if buscarnome.lower() in pasta.lower()]
    
    for a in pastas:
        listafinal.append({'diretorio':f'{diretorio}/{a}','nome':a,'txt':ler_arquivo_txt(f'{diretorio}/{a}/{a}resumo.txt')})
        #print(listafinal)
    return listafinal

def gerar_nome_aleatorio():
    # Obtém a data e hora atual
    agora = datetime.now()
    ano = agora.year
    mes = agora.month
    dia = agora.day
    hora = agora.hour
    minuto = agora.minute
    
    # Gera 3 letras aleatórias
    letras_aleatorias = ''.join(random.choices(string.ascii_uppercase, k=3))
    
    # Monta o nome com as informações coletadas
    nome_aleatorio = f"{ano}-{mes:02d}-{dia:02d}-{hora:02d}-{minuto:02d}-{letras_aleatorias}"
    
    return nome_aleatorio

def dividir_texto_por_palavras(texto, limite_palavras=4050):
    palavras = texto.split()
    partes = []
    
    for i in range(0, len(palavras), limite_palavras):
        partes.append(' '.join(palavras[i:i + limite_palavras]))
    
    return partes

def gerar_ata_da_reuniao(transcricao,extraprompt):
    
    promptinicio = f"""
    Produza uma ATA detalhado com todos os pontos destacados durante o TRECHO DA REUNIÃO, de maneira MINUCIOSA, análitica, extensa e prolixa, -(ESTE é O INICIO DA REUNIÃO, não finalize a reunião, se for resumir, fale que está resumindo este trecho em especifico), identifique as pessoas que estão falando e estão na reunião pelos nomes, a data, o local (Apenas se você souber) e coloque no inicio, destacando os mais importantes que foram abordados, de maneira clara, fazendo distribuição em tópicos com parágrafos e posteriormente a explicação longa e detalhada, emitindo um relatório detalhado {extraprompt} ->  A partir do texto a seguir:
    """
    
    promptmeio = f"""
    Produza um resumo detalhado com todos os pontos destacados durante o TRECHO DA REUNIÃO, de maneira MINUCIOSA, análitica, extensa e prolixa, -(ESTE JÁ É UM OUTRO TRECHO DA REUNIÃO,não finalize a reunião,fale que está resumindo este trecho em especifico) -destacando os mais importantes que foram abordados, de maneira clara, fazendo distribuição em tópicos com parágrafos e posteriormente a explicação longa e detalhada, emitindo um relatório detalhado  {extraprompt} ->  A partir do texto a seguir:
    """
    
    promptfim = f"""
    Produza uma final de ATA finalizando e detalhado com todos os pontos destacados durante o TRECHO DA REUNIÃO, de maneira MINUCIOSA, análitica, extensa e prolixa, (ESTE é O FIM DA REUNIÃO, finalize a reunião E PULE A INTRODUÇÃO,fale que está resumindo este trecho em especifico) -destacando os mais importantes que foram abordados, de maneira clara, fazendo distribuição em tópicos com parágrafos e posteriormente a explicação longa e detalhada, emitindo um relatório detalhado {extraprompt} ->  A partir do texto a seguir:
    """
    
    promptone = f"""
    Produza uma ATA detalhado com todos os destacados durante o TRECHO DA REUNIÃO, de maneira MINUCIOSA, análitica, extensa e prolixa, se for resumir, fale que está resumindo este trecho em especifico), identifique as pessoas que estão falando e estão na reunião, a data, o local (Apenas se você souber) e coloque no inicio, destacando os mais importantes que foram abordados, de maneira clara, fazendo distribuição em tópicos com parágrafos e posteriormente a explicação longa e detalhada, emitindo um relatório detalhado {extraprompt} ->  A partir do texto a seguir:
    """
    
    # Dividindo a transcrição em partes menores para evitar exceder o limite de tokens
    partes_divididas = dividir_texto_por_tokens(transcricao)
    
    # Inicializa a ata
    ata_completa = "A seguir está a ata da reunião:\n\n"
    
    for i, parte in enumerate(partes_divididas):
        
        #quando houver apenas um texto
        if len(partes_divididas) == 1:
            prompt_contexto = f"{promptone}\n\n{parte}"
            
        # Contexto dinâmico para cada parte
        if i == 0:
            prompt_contexto = f"{promptinicio}\n\n{parte}"

        elif i == len(partes_divididas) - 1:
        # Se for a última parte
            prompt_contexto = f"{promptfim}\n\n{parte}"
        
        else:
            prompt_contexto = f"PARTE {i+1} DA REUNIÃO, SIGA O SEGUINTE PROMPT:{promptmeio}\n\n{parte}"

        # Atualiza o contexto com a parte atual e a resposta do modelo
        mensagem = [{'role': 'user', "content": prompt_contexto}]

        # Chama a API para gerar a resposta
        response = iaopen.chat.completions.create(
            model="gpt-3.5-turbo-0125",  # Ou use o modelo que preferir
            messages=mensagem,
            temperature=0.1,  # Ajuste para maior ou menor criatividade
            stream=False,
            max_tokens=4096,
        )

        # Captura a resposta da IA
        resposta = response.choices[0].message.content

        print(resposta)

        # Adiciona a resposta da IA ao corpo da ata
        
        if i == 1:
            ata_completa += resposta + "\n\n"
        elif i == len(partes_divididas) - 1:
            ata_completa += resposta + "\n\n" + f'Parte Final'
        else:
            ata_completa += resposta + "\n\n" + f'Parte:{i}'

    # Fecha a ata com uma conclusão
    ata_completa += "A reunião foi encerrada com os pontos discutidos e as conclusões estabelecidas."

    return ata_completa

def resumereuniao(mensagem,versao,temperatura = 0,stream=False):
    reposta = iaopen.chat.completions.create(
        model=versao,
        messages=mensagem,
        temperature=temperatura,
        stream=stream,
        )
    
    return reposta

def transcreve_audio(caminho_audio, language='pt', response_format='text'):
    with open(caminho_audio, 'rb') as arquivo_audio:
        transcricao = iaopen.audio.transcriptions.create(
            model='whisper-1',
            language=language,
            response_format=response_format,
            file=arquivo_audio,
        )
    return transcricao

def transcreve_audio_localmente(caminho_audio, modelo="large", lingua="pt"):
    #base / small / large / medium
    # Carrega o modelo especificado (pode demorar na primeira vez)
    modelo_whisper = whisper.load_model(modelo)
    
    # Transcreve o áudio
    resultado = modelo_whisper.transcribe(caminho_audio, language=lingua)
    return resultado["text"]

def dividir_audio(caminho_audio, duracao_pedaco_ms=600000):
    """
    Divide o áudio em pedaços menores.

    Args:
        caminho_audio (str): Caminho para o arquivo de áudio.
        duracao_pedaco_ms (int): Duração de cada pedaço em milissegundos. 
                                 Exemplo: 300000 ms = 5 minutos.

    Returns:
        list: Lista de caminhos para os arquivos de áudio divididos.
    """
    # Carrega o áudio
    audio = AudioSegment.from_file(caminho_audio)
    
    # Divide o áudio em pedaços
    pedacos = []
    for i in range(0, len(audio), duracao_pedaco_ms):
        pedaco = audio[i:i + duracao_pedaco_ms]
        caminho_pedaco = f"{caminho_audio}_parte{i//duracao_pedaco_ms + 1}.webm"
        pedaco.export(caminho_pedaco, format="webm")
        pedacos.append(caminho_pedaco)

    return pedacos

def transcrever_audio_em_partes(caminho_audio, language='pt', response_format='text'):
    """
    Divide o áudio em partes menores e transcreve cada parte usando a API Whisper.

    Args:
        caminho_audio (str): Caminho para o arquivo de áudio original.
        language (str): Idioma do áudio (padrão: 'pt').
        response_format (str): Formato da transcrição (padrão: 'text').

    Returns:
        str: Transcrição completa concatenada de todas as partes.
    """
    # Divide o áudio em partes
    partes_audio = dividir_audio(caminho_audio)

    # Lista para armazenar as transcrições
    transcricoes = []

    # Transcreve cada parte
    for parte in partes_audio:
        with open(parte, 'rb') as arquivo_audio:
            transcricao = iaopen.audio.transcriptions.create(
                model='whisper-1',
                language=language,
                response_format=response_format,
                file=arquivo_audio,
            )
            transcricoes.append(transcricao)

        # Remove o arquivo temporário para economizar espaço
        os.remove(parte)

    # Concatena todas as transcrições
    return "\n".join(transcricoes)

def uploadaudioassist(nomealeatorio,file_path,extraprompt,pasta):
    
    #transcricaodoaudio = transcrever_audio_em_partes(file_path) -- #aqui é usado a API do chat GPT
    transcricaodoaudio = transcreve_audio_localmente(file_path)
    '''
    model = 'gpt-3.5-turbo-0125'
    mensagem = [{'role': 'user', 
                 'content': f'{prompt} {extraprompt}:  " {transcricaodoaudio} "'}]
    
    resposta = resumereuniao(mensagem,model)
    '''
    resposta = gerar_ata_da_reuniao(transcricaodoaudio,extraprompt)
    
    diretoriotranscricao = f'{pasta}/{nomealeatorio}trans.txt'
    
    with open(diretoriotranscricao, "w", encoding="utf-8") as arquivo:
        arquivo.write(transcricaodoaudio)

    diretorioresumo = f'{pasta}/{nomealeatorio}resumo.txt'
    
    with open(diretorioresumo, "w", encoding="utf-8") as arquivo:
        #arquivo.write(resposta.choices[0].message.content) aqui é para resumo comum
        arquivo.write(resposta) #aqui é para resumo com separação de áudio e texto
        
# Função para processar o áudio completo
@third_bp.route('/upload_audio', methods=['GET','POST'])
def upload_audio():
    
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file in the request'}), 400
    
    print('enviando transcrição')

    audio_file = request.files['audio']
    name = request.form['name']  # Captura o nome enviado pelo formulário
    categoria = request.form['categoria']  # Captura o nome enviado pelo formulário
    extraprompt = request.form['extraprompt']  # Captura o nome enviado pelo formulário
    
    print(extraprompt)
    
    if extraprompt != None:
        extraprompt = f'COMANDO EXTRA: {extraprompt}'
    else:
        extraprompt = ''
    
    print(extraprompt)
    
    print(name)
    if audio_file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    
    # Salvar o arquivo temporariamente
    nomealeatorio = f'{categoria}{gerar_nome_aleatorio()}{str(name).strip()}'
            
    pasta = f'C:/reunioes/pastas/{nomealeatorio}'
    #criar pasta
    if not os.path.exists(pasta):
        os.makedirs(pasta)
        print(f"Pasta '{pasta}' criada com sucesso!")
    else:
        print(f"A pasta '{pasta}' já existe.")
        
    file_path = f'{pasta}/chunc.webm' #lm .caminho do áudio
    audio_file.save(file_path)
    
    p = multiprocessing.Process(target=uploadaudioassist, args=(nomealeatorio, file_path, extraprompt,pasta))
    p.start()  # Inicia o processo em segundo plano
    
    return jsonify({
            'status': 'success',
            'message': f'Áudio enviado para processamento. {nomealeatorio}'
        })
    
@third_bp.route('/menuaudio', methods=['GET','POST'])
def menuaudio():
    if request.method == 'POST':
        senha = request.form.get('senha')
        print(senha)
        if senha == 'LiderançaDL2014':
            session['estado'] = 'logado'
            
    if 'estado' in session:
        print(session['estado'])
        return render_template('reunioes/audiocapturar.html')
    else:
        print('não logado')
        return render_template('reunioes/form.html')

@third_bp.route('/verreunioes', methods=['GET','POST'])
def verreunioes():
    if request.method == 'POST':
        titulo = request.form.get('titulo')
        return render_template('reunioes/verreunioes.html',dados=pegarreunioes(buscarnome=titulo))
    else:
        return render_template('reunioes/verreunioes.html',dados=pegarreunioes())

@third_bp.route('/downloadreunioes', methods=['GET','POST'])
def downloadreunioes():
    diretorio = request.form.get('diretorio')
    zipname = diretorio.split('/')[-1]
    zipfile = f'C:/reunioes/tempjunk/{zipname}'
    print(f'{zipfile}.zip')
    compactar_diretorio_em_zip(diretorio,zipfile)
    zipfile = Path(zipfile).resolve()
    return send_file(f'{zipfile}.zip', as_attachment=True, mimetype='application/zip')  

@third_bp.route('/apagarreuniao', methods=['POST'])
def apagar_reuniao():
    diretorio = request.form.get('diretorio')

    print(diretorio)
    apagar_diretorio(diretorio)
    return redirect(url_for('verreunioes'))

'''
def runflask():
     #app.run(host="0.0.0.0",port=7078,debug=False)
     app.run(host="0.0.0.0", port=7078, ssl_context=('certificate.pem', 'private_key.pem'))
     session.clear()
     
runflask()
'''