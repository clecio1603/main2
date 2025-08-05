from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory, jsonify, send_file # type: ignore
from flask_session import Session
from datetime import datetime
import os
import uuid
import time
from PyPDF2 import PdfReader # type: ignore
import fakeredis # type: ignore
import json
import supportpython.novosdadosplanilha as projet
import supportpython.bancodedadosop as bankop
import supportpython.leitorfichas as leitorfichas # type: ignore
import supportpython.operadoresextramain as operador # type: ignore
import supportpython.leitorplanilha as planilha
import redis
try:
    versiculodia = operador.versiculo() #pega o versiculo do dia!
except:
    versiculodia = 'O senhor é nosso pastor, e nada nós faltará. (INTERNET CAIU)'
def convert_date_format(date_str):
    year_month = date_str.split('-')
    converted_date = f"{year_month[1]}-{year_month[0]}"
    return converted_date

#_______________________config flask_________________#
app = Flask(__name__, template_folder='templates')

#___________________REDIS E FAKE REDIS______________________________#
#redis original
app.config['SESSION_TYPE'] = 'redis'
app.config['SESSION_REDIS'] = redis.StrictRedis(host='127.0.0.1', port=6379)
app.config['SESSION_PERMANENT'] = False  # sessão temporária, opcional
Session(app)
app.cache = redis.StrictRedis(host='127.0.0.1', port=6379, db=0)

#fake redis ->
#app.cache = fakeredis.FakeStrictRedis() #cache

app.secret_key = os.urandom(24)
vl = bankop.cosBUID() #variavel diaslima banco de dados


# Importando e registrando o Blueprint dos arquivos, passiveis de alteração
from blueprintrotas.second import second_bp
app.register_blueprint(second_bp)

from blueprintrotas.third import third_bp
app.register_blueprint(third_bp)

from blueprintrotas.fourth import fourth_bp
app.register_blueprint(fourth_bp)

from blueprintrotas.five import five_bp
app.register_blueprint(five_bp)

from blueprintrotas.six import six_bp
app.register_blueprint(six_bp)

#COMEÇANDO FLASK
"""
@app.before_request
def get_client_ip():
    if request.headers.getlist("X-Forwarded-For"):
        ip = request.headers.getlist("X-Forwarded-For")[0]
    else:
        ip = request.remote_addr
    print(ip)
"""
@app.route('/favicon.ico')
def favicon():
    return redirect(url_for('login'))

# Rota para página inicial e Rota para lidar com o formulário submetido
@app.route('/')
def index():
    if 'nome' in session:
        return redirect(url_for('home'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'nome' in session:
        return redirect(url_for('home'))
    if request.method == 'POST':
        # Obter os dados do formulário
        nome = request.form.get('login')
        senha = request.form.get('senha')
        print(nome,senha)
        result = vl.consultar_usuario(nome, senha)

        if result is True:
            ip_address = request.remote_addr
            vl.insertregister(ip_address,nome)
            print(f'LOG-IN: IP:{ip_address}, USER: {nome}')
            session['nome'] = nome      
            app.cache.set(f'credenciaislog{session['nome']}',json.dumps(vl.retorncred()))
            app.cache.set(f'profilepic{session['nome']}', operador.searchphoto(nome))
            return redirect(url_for('home'))
        else:
            return render_template('form.html', message="Login não efetuado com sucesso")
    return render_template('form.html')

@app.route('/download_projef')
def download_file():
    # Lógica para obter o caminho do arquivo gerado
    caminho_arquivo = app.cache.get(f'projefwebcaminho{session['nome']}').decode('utf-8')
    return send_file(caminho_arquivo, as_attachment=True)

@app.route('/projef', methods=['GET','POST'])
def projef():
    if 'nome' in session:
        if request.method == 'POST':
                #selecionar valores do formulário
                numero_processo = request.form.get('numeroProcesso')
                autor = request.form.get('autor')
                reu = request.form.get('reu')
                cpf = request.form.get('cpfautor')
                tipo_processo = request.form.get('tipoProcesso')
                data_inicial = request.form.get('dataInicial')
                data_inicial_ = convert_date_format(data_inicial)
                data_final = request.form.get('dataFinal')
                data_final_ = convert_date_format(data_final)
                data_req = request.form.get('dataCumprimento')
                if data_req != '':
                    data_req_ = convert_date_format(data_req)
                else:
                    data_req_ = False
                valor_principal = request.form.get('valorPrincipal')
                incluir_decimo_terceiro = request.form.get('incluirDecimoTerceiro')
                current_directory = os.path.dirname(os.path.abspath(__file__))
                tempfiles_directory = os.path.join(current_directory, 'tempfiles\\projeftemp')
                print(tempfiles_directory)
                compilados = [numero_processo,autor,reu,tipo_processo,data_req_,data_inicial_,data_final_,valor_principal,incluir_decimo_terceiro,cpf]
                a = projet.prowefweb(tempfiles_directory)
                a.continueper(compilados)
                print(compilados)
                ##enviar arquivo
                arquivos = os.listdir(tempfiles_directory)
                arquivos = [os.path.join(tempfiles_directory, arquivo) for arquivo in arquivos if os.path.isfile(os.path.join(tempfiles_directory, arquivo))]
                arquivo_mais_recente = max(arquivos, key=os.path.getmtime)  
                caminho_arquivo = os.path.join(tempfiles_directory, arquivo_mais_recente)
                caminho_ = caminho_arquivo.replace('\\','/')
                
                app.cache.set(f'projefwebcaminho{session['nome']}',caminho_)
                print(caminho_arquivo)
                return render_template('projefdado.html',mensagem ='Relatório Emitido com Sucesso!',caminho_arquivo=caminho_)
        return render_template('projefdado.html')
    return redirect(url_for('login'))

@app.route('/inserirpdfficha', methods=['GET','POST'])
def inserirpdfficha():
    if 'nome' in session:
        # Verifica se foi enviado um arquivo PDF
        if request.method == 'POST':
            if 'pdfFile' in request.files:
                # Recebe os dados do formulário
                page = request.form['page']
                page = page.strip()
                procura = request.form['pesquisa'].strip()  
                page_ = page.split('-')
                
                #requisitando o pdf 
                pdf_file = request.files['pdfFile']
                
                random_name = str(uuid.uuid4().hex[:10])  # 10 letras aleatórias
                data_atual = datetime.now().strftime('%Y-%m-%d')
                pdf_filename = f"{random_name}_{data_atual}.pdf"
                upload_folder = 'tempfiles/pdfficha/'
                pdf_path = os.path.join(upload_folder, pdf_filename)
                pdf_file.save(pdf_path)
                
                app.cache.set(f'caminhoparaFICHA{session["nome"]}', pdf_path ) #salvar aqui o diretório onde foi armazenado a ficha
                
                a = leitorfichas.pdf(pdf_path,[procura],[int(page_[0]),int(page_[1])])
                dic = a.retornalista()
                print(f'ficha{dic}')
                app.cache.set(f'dicficha{session["nome"]}', json.dumps(dic))
                app.cache.set(f'adicionais{session["nome"]}', json.dumps(a.adicionais))
                app.cache.set(f'dataadmissao{session["nome"]}', a.retornadataadmissao()) #retorna data de admissão
                app.cache.set(f'cargahoraria{session["nome"]}', a.cargahoraria) #salva a carga horaria sem filtro
        return render_template('submenu1/leitorfichaspt1.html')
    return redirect(url_for('login'))

@app.route('/inserirpdfficha2', methods=['GET','POST'])
def inserirpdfficha2():
    if 'nome' in session:
        dados = json.loads(app.cache.get(f'dicficha{session["nome"]}'))
        return render_template('submenu1/leitorfichaspt2.html',data = dados)
    return redirect(url_for('login'))

@app.route('/inserirpdfficha3', methods=['GET','POST'])
def inserir_pdf_ficha():
    # Captura os dados JSON enviados na requisição
    data = request.get_json()
    # Extraindo informações
    nome = data.get('nome')
    app.cache.set(f'nomenafichafinan{session["nome"]}',nome)
    dados = {'nome':nome}
    tables = data.get('tables')

    # Exemplo de processamento dos dados
    for table in tables:
        year = table.get('year')
        dados.update({year:[]})
        values = table.get('data')
        for entry in values:
            value = entry.get('value')
            dados[year].append(value)
    print(dados)       
    app.cache.set(f"emissorficha{session['nome']}" , json.dumps(dados))
    return jsonify({"message": "Dados recebidos com sucesso!"})    

@app.route('/inserirpdfficha4', methods=['GET', 'POST'])
def inserirpdfficha4():
    if 'nome' in session:
        if request.method == 'POST':
            current_directory = os.path.dirname(os.path.abspath(__file__))
            current_directory_ = current_directory.replace('\\','/')

            tempfiles_directory = os.path.join(current_directory, 'tempfiles', 'pdfprog')
            tempfiles_directory_ =  os.path.join(current_directory_, 'tempfiles', 'pdfprog')
            
            tempfiles_directory_ = tempfiles_directory_.replace('\\','/')
            tempfiles_directory = f'{tempfiles_directory}\\'
            
            dataadmissao = request.form.get('dataadmissao')
            
            # Verifica qual formulário foi enviado
            if 'cpf' in request.form and 'senha' in request.form:
                # Processar os dados do Formulário 1
                cpf = request.form['cpf']
                senha = request.form['senha']
                #baixar ficha
                b = projet.emissorprogressoes(tempfiles_directory)
                b.inicio(senha,cpf)
                
                arquivos = os.listdir(tempfiles_directory)
                arquivos = [os.path.join(tempfiles_directory, arquivo) for arquivo in arquivos if os.path.isfile(os.path.join(tempfiles_directory, arquivo))]
                try:
                    arquivo_mais_recente = max(arquivos, key=os.path.getmtime)  
                except:
                    time.sleep(2)
                    arquivo_mais_recente = max(arquivos, key=os.path.getmtime)  
                    
                caminho_arquivo = os.path.join(tempfiles_directory, arquivo_mais_recente)
                caminho_ = caminho_arquivo.replace('\\','/')
                
                app.cache.set(f'caminhoparaEXTRATO{session["nome"]}', caminho_ ) # caminho onde fica armazenado o extrato de progressão, usado depois caso o usuario queira os dados

                
                a = leitorfichas.pdf2(caminho_)
                zb = a.returnresultado()
                app.cache.set(f'progressoesZZ{session['nome']}',json.dumps(zb))

            elif 'documento' in request.files:
                file = request.files['documento']
                if file.filename == '':
                    return redirect(url_for('index'))
                if file and file.filename.endswith('.pdf'):
                    # Processar o PDF do Formulário 2
                    random_name = str(uuid.uuid4().hex[:10])  # 10 letras aleatórias
                    data_atual = datetime.now().strftime('%Y-%m-%d')
                    pdf_filename = f"{random_name}_{data_atual}.pdf"
                    cb = f'{tempfiles_directory_}/{pdf_filename}'
                    file.save(cb)
                    
                    app.cache.set(f'caminhoparaEXTRATO{session["nome"]}', cb ) # caminho onde fica armazenado o extrato de progressão, usado depois caso o usuario queira os dados
                    
                    a = leitorfichas.pdf2(cb)
                    zb = a.returnresultado()
                    app.cache.set(f'progressoesZZ{session['nome']}',json.dumps(zb))

            return redirect(url_for('inserirpdfficha5'))
        
        #inicio de rota! vai checar se a váriavel menu check route abrange o necessário, esse é um metódo de rota para manipular até onde deve ir o programa
        if int(app.cache.get(f'percorrimento{session['nome']}').decode('utf-8')) < 10:
            return redirect(url_for('portal1'))
        cred = json.loads(app.cache.get(f'usuarioportal{session['nome']}'))
        if cred[0] == 'Falso':
            return render_template('submenu1/leitorfichaspt4.html', login = '', senha = '', dataadmissao = app.cache.get(f'dataadmissao{session["nome"]}').decode('utf-8'))
        else:
            #retorna com as credenciais que o usuário utilizou na inserção de ficha anterior, se é que usou.
            return render_template('submenu1/leitorfichaspt4.html', login = cred[0], senha = cred[1], dataadmissao = app.cache.get(f'dataadmissao{session["nome"]}').decode('utf-8'))
        
    return redirect(url_for('login'))

@app.route('/inserirpdfficha5', methods=['GET', 'POST'])
def inserirpdfficha5():
    if 'nome' in session:
        if request.method == 'POST':
            referencias = request.form.getlist('referencia')
            datas = request.form.getlist('data')

            # Combinar as listas em uma lista de dicionárioswdx
            dados_recebidos = [{'referencia': ref, 'data': data} for ref, data in zip(referencias, datas)]
            app.cache.set(f'progressoesTRAT{session['nome']}', json.dumps(dados_recebidos))
            
            # Você pode redirecionar ou renderizar novamente, conforme necessário
            a = operador.associarFICHAPROG(json.loads(app.cache.get(f'progressoesTRAT{session['nome']}')),json.loads(app.cache.get(f'emissorficha{session['nome']}')))
            app.cache.set(f'dadosfimZA{session['nome']}', json.dumps(a))
            #print(a)
            return redirect(url_for('inserirpdfficha6'))

        #retorna os dados de progressoesZZ, dados não tratados
        return render_template('submenu1/leitorfichaspt5.html', dados= json.loads(app.cache.get(f'progressoesZZ{session['nome']}')))

    return redirect(url_for('login'))

@app.route('/inserirpdfficha6', methods=['GET', 'POST'])
def inserirpdfficha6():
    if 'nome' in session:
        if request.method == 'POST':
            # Capturando dados do formulário
            referencias = request.form.getlist('referencia')
            valores = request.form.getlist('valor')
            datas = request.form.getlist('data')
            
            # Aqui você pode processar os dados como quiser
            lista = []
            for referencia, valor, data in zip(referencias, valores, datas):
                dic = {'referencia':referencia,'valor':valor,'data': data}
                lista.append(dic)
                # Processar os dados conforme necessário
                
            app.cache.set(f'dadosfimTT{session['nome']}',json.dumps(lista))
            print(lista)
            return redirect(url_for('petdesvio'))
        
        lista = json.loads(app.cache.get(f'dadosfimZA{session['nome']}'))
        return render_template('submenu1/leitorfichaspt6.html', lista=lista)
     
    return redirect(url_for('login'))

@app.route('/petdesvio', methods=['GET', 'POST'])
def petdesvio():
    if 'nome' in session:
        if request.method == 'POST':
            
            current_directory = os.path.dirname(os.path.abspath(__file__))
            directory = os.path.join(current_directory, 'staticdocs', 'peticaodesvio')
            menu_option = request.form.get('menu_option')
            vari = json.loads(app.cache.get(f'dadosfimTT{session['nome']}'))
            print(vari)
            
            #técnico enfermagem
            if menu_option == 'page1':
                
                plandic = os.path.join(directory,'tecenfermagem.xlsx')
                a = planilha.leitortabelaguia(plandic,vari,app.cache.get(f'dataadmissao{session["nome"]}').decode('utf-8'))
                app.cache.set(f'dadosplanilha{session['nome']}', json.dumps(a.returndic()))
                
                return redirect(url_for('petdesvio2'))
        
        elif int(app.cache.get(f'percorrimento{session['nome']}').decode('utf-8')) > 10:
            return render_template('submenu1/desviopet.html')
        else:
            redirect(url_for('portal1'))
        return redirect(url_for('login'))

@app.route('/petdesvio2', methods=['GET', 'POST'])
def petdesvio2():
    if 'nome' in session:
        mostrar_botoes = False  # Variável para controlar a exibição dos botões
        if request.method == 'POST':
            data = request.form.getlist('data[]')
            referencia = request.form.getlist('referencia[]')
            valorantigo = request.form.getlist('valorantigo[]')
            valornovo = request.form.getlist('valornovo[]')
            diferenca = request.form.getlist('diferenca[]')

            anoinicial1 = request.form.get('data_inicial')
            anofim1 = request.form.get('data_final')
            
            listadata = operador.gerar_intersecao_datas(anoinicial1,anofim1)
            print(anoinicial1,anofim1)
            # Combine os dados em uma lista de dicionários
            lista_dados = []
            for i in range(len(data)):
                if data[i] in listadata:
                    lista_dados.append({
                        'data': data[i],
                        'referencia': referencia[i],
                        'valorantigo': valorantigo[i],
                        'valornovo': valornovo[i],
                        'diferenca': diferenca[i]
                    })
            
            #arquivoexcel
            app.cache.set(f'Fdadosplanilha{session['nome']}', json.dumps(lista_dados))
            random_name = str(uuid.uuid4().hex[:10])
            current_directory = os.path.dirname(os.path.abspath(__file__))
            
            directoryexport = os.path.join(current_directory, 'tempfiles', 'excelexportar',f'{random_name}.xlsx')  #seta a planilha que vai ser enviada para o usuário
            
            directorypdfplanilha = os.path.join(current_directory, 'tempfiles', 'excelexportar',f'{random_name}.pdf') #PDF A SER ENVIADO PARA O USUÁRIO
            
            planilhacorrecao = os.path.join(current_directory, 'staticdocs', 'difevencimentos','correcaopdf.xlsx')  #Planilha correção para adicionais
            
            adicionais = json.loads(app.cache.get(f'adicionaisfiltro{session["nome"]}')) #adicionais com o filtro
            
            listadados = json.loads(app.cache.get(f'Fdadosplanilha{session['nome']}'))
            
            tabelaguia = os.path.join(current_directory, 'staticdocs', 'peticaodesvio','tecenfermagem.xlsx')  #seta a planilha que vai ser enviada para o usuário
            
            tabelainsalubridade = os.path.join(current_directory, 'staticdocs', 'peticaodesvio','insalubridade.xlsx')  #seta a planilha que vai ser enviada para o usuário
            
            dataadmissao = app.cache.get(f'dataadmissao{session["nome"]}').decode('utf-8') #data da admissão
            
            cargahorariaf = app.cache.get(f'cargahorariaf{session["nome"]}').decode('utf-8') #data da admissão
            #se for cumprimento
            if app.cache.get(f'percorrimento{session['nome']}').decode('utf-8') == '14':
                anocumprimento = request.form.get('data_citacao')
                compilados = ['7347394-20.2024.1.00.6841','Bonifacio Silva','Alexandre Silva Pinheiro','Cumprimento de sentença',anocumprimento,anoinicial1,anofim1,'100','on','242.500.530-75']
                tempfiles_directory = os.path.join(current_directory, 'tempfiles\\projeftemp')
                a = projet.prowefweb(tempfiles_directory)
                a.continueper(compilados)
                arquivos = os.listdir(tempfiles_directory)
                arquivos = [os.path.join(tempfiles_directory, arquivo) for arquivo in arquivos if os.path.isfile(os.path.join(tempfiles_directory, arquivo))]
                arquivo_mais_recente = max(arquivos, key=os.path.getmtime)  
                caminho_arquivo = os.path.join(tempfiles_directory, arquivo_mais_recente)
                caminho_ = caminho_arquivo.replace('\\','/') #caminho do arquivoprojefweb
                dic = leitorfichas.leitorprojef(caminho_)
                
                lista = dic.returnconteudo() #dos calculos feitos pelo projef!
                
                #gerarplanilha
                random_name2 = str(uuid.uuid4().hex[:10])
                directoryplan1 = os.path.join(current_directory, 'staticdocs', 'difevencimentos','vaziapdf.xlsx') #seta a planilha vazia a ser alterada
                directoryplan = os.path.join(current_directory, 'tempfiles', 'excelexportar',f'{random_name2}.xlsx') #seta a planilha com os dados projef
                directoryplan2 = os.path.join(current_directory, 'tempfiles', 'excelexportar',f'{random_name2}inserido.xlsx') #seta a planilha com os dados projef e também para receber os dados do cliente

                planilha.criadorplanilhaprojef(directoryplan1,directoryplan,lista)
                #criado a planilha com os dados do projef -------- ok 

                print(listadados)
                #iniciar o gerador de planilha
                b = planilha.leitordiferencavencimentos(listadados,directoryplan,directoryplan2,app.cache.get(f'nomenafichafinan{session["nome"]}').decode('utf-8'),adicionais,planilhadecorrecao=planilhacorrecao,tabelaguia=tabelaguia,insalubridadeguia=tabelainsalubridade,dataadmissao=dataadmissao,cargahoraria = cargahorariaf)
                b.inicio()
                
                d = operador.exceltopdf(directoryplan2,directorypdfplanilha)
                excel_file = os.path.basename(directoryplan2)
                pdf_file = os.path.basename(directorypdfplanilha)

            #se for inicial
            else:
                directoryplan = os.path.join(current_directory, 'staticdocs', 'difevencimentos','diferencavencimentospdf.xlsx') #seta a planilha padrão a ser alterada
                #iniciar o gerador de planilha 
                b = planilha.leitordiferencavencimentos(listadados,directoryplan,directoryexport,app.cache.get(f'nomenafichafinan{session["nome"]}').decode('utf-8'),adicionais,planilhadecorrecao=planilhacorrecao,tabelaguia=tabelaguia,insalubridadeguia=tabelainsalubridade,dataadmissao=dataadmissao, cargahoraria = cargahorariaf)
                b.inicio()
                
                d = operador.exceltopdf(directoryexport,directorypdfplanilha)
                excel_file = os.path.basename(directoryexport)
                pdf_file = os.path.basename(directorypdfplanilha)
            
            #----------# COMPACTAÇÃO
            acompactar = [] # ---> fase de compactar os doucmentos finais
            
            diretorioexportar = f'{current_directory}/tempfiles/excelexportar'
            documentoexcel = f'{diretorioexportar}/{excel_file}'
            acompactar.append(documentoexcel)
            
            decimos = f"{documentoexcel.replace('.xlsx','decimos.xlsx')}"
            if os.path.exists(decimos):
                acompactar.append(decimos)
            
            adicionalferias = f"{documentoexcel.replace('.xlsx','adicionalferias.xlsx')}"
            if os.path.exists(adicionalferias):
                acompactar.append(adicionalferias)
            
            insalubridade = f"{documentoexcel.replace('.xlsx','insalubridade.xlsx')}"
            if os.path.exists(insalubridade):
                acompactar.append(insalubridade)
            
            noturno = f"{documentoexcel.replace('.xlsx','noturno.xlsx')}"
            if os.path.exists(noturno):
                acompactar.append(noturno)
                
            namezip = f'{random_name}.zip' #NOME DO DOCUMENTO ZIP A SER ENVIADO
            arquivozip = f'{diretorioexportar}/{namezip}' #LOCAL DO ZIP COMPACTADO
            
            b = operador.compactar_arquivos(acompactar,arquivozip)
            
            mostrar_botoes = True
            
        if mostrar_botoes != False: #ou seja metódo post ligado, com alguma documentação gerada
            if app.cache.get(f'percorrimento{session['nome']}').decode('utf-8') == '14':
                return render_template('submenu1/desviopet2.html', data=json.loads(app.cache.get(f'Fdadosplanilha{session['nome']}')), mostrar_botoes=mostrar_botoes, pdf_file=pdf_file, excel_file=namezip,cumprimento = 'x')
            else:
                return render_template('submenu1/desviopet2.html', data=json.loads(app.cache.get(f'Fdadosplanilha{session['nome']}')), mostrar_botoes=mostrar_botoes, pdf_file=pdf_file, excel_file=namezip)
            
        else:
            if app.cache.get(f'percorrimento{session['nome']}').decode('utf-8') == '14':
                return render_template('submenu1/desviopet2.html', data= json.loads(app.cache.get(f'dadosplanilha{session['nome']}')),cumprimento = 'x')
            else:
                return render_template('submenu1/desviopet2.html', data= json.loads(app.cache.get(f'dadosplanilha{session['nome']}')))
            
    return redirect(url_for('login'))

@app.route('/downloadpetdesvio2/<filename>', methods=['GET'])
def downloadpetdesvio2(filename):
    print(f'DOC NAME->{filename}')
    if 'nome' in session:  # Verifica se o usuário está logado
        current_directory = os.path.dirname(os.path.abspath(__file__))  
        # Monta o caminho completo do arquivo
        directoryexport = os.path.join(current_directory, 'tempfiles', 'excelexportar', filename)  

        # Verifica se o arquivo existe
        if not os.path.isfile(directoryexport):
            return "Arquivo não encontrado", 404

        # Envia o arquivo para download
        return send_file(directoryexport, as_attachment=True)
    else:
        return redirect(url_for('login'))  # Redireciona para a página de login se o usuário não estiver logado
        
@app.route('/portalprocura', methods=['GET', 'POST'])
def portalprocura():
    if 'nome' in session:
        if request.method == 'POST':
            login = request.form.get('login')
            senha = request.form.get('senha')
            tipo = request.form.get('tipo')
            ano_inicio = request.form.get('ano_inicio')
            ano_fim = request.form.get('ano_fim')
            inicio = request.form.get('inicio')
            fim = request.form.get('fim')
            print(f'Login: {login}, Senha: {senha}, Tipo: {tipo}, Ano Início: {ano_inicio}, Ano Fim: {ano_fim}')
            app.cache.set(f'usuarioportal{session["nome"]}',json.dumps([login,senha]))
            #criando o diretorio para cuidar da operação
            random_name = str(uuid.uuid4().hex[:10])  # 10 letras aleatórias
            diretorio_atual = os.path.dirname(os.path.abspath(__file__))
            caminho_tempfiles = os.path.join(diretorio_atual, 'tempfiles', 'pdffichaportal',random_name)
            if not os.path.exists(caminho_tempfiles):
                os.makedirs(caminho_tempfiles)
            
            lista = []
            for a in range(int(ano_inicio),int(ano_fim)+1):
                lista.append(a)
            
            termos = request.form.get('contracheques')  
            
            if termos == 'on':
                #emissor CONTRACHEQUE
                inicio = request.form.get('inicio')
                fim = request.form.get('fim')
                mensagem = 'Sucesso ao baixar contracheques!'
                try:
                    a = projet.emissorficha2(caminho_tempfiles,login,senha,[ano_inicio,ano_fim,inicio,fim]) #instanciar valores dentro da lista
                    wbo = a.inicio() #começar webselenium
                except:
                    mensagem = 'Erro ao baixar fichas, conteúdo incompleto, contacte o administrador'
                    wbo = 'Erro ao baixar fichas, conteúdo incompleto'
                if wbo == 'Erro de Login':
                    return render_template('erros/errodelogin.html', login = login, senha = senha, link = '/identificareenviarficha')
                a.juntar_pdfs_da_pasta('pdfunido.pdf')
            else:
                a = projet.emissorficha(caminho_tempfiles,login,senha,lista) #instanciar valores dentro da lista
                wbo = a.inicio() #começar webselenium
                print(wbo)
                if wbo == 'Erro de Login':
                    return 'Erro de login'
                a.juntar_pdfs_da_pasta('pdfunido.pdf')
            
            caminho_pdf = os.path.join(caminho_tempfiles, 'pdfunido.pdf')
            
            app.cache.set(f'caminhoparaFICHA{session["nome"]}', caminho_pdf ) #salvar aqui o diretório onde foi armazenado a ficha
            
            with open(caminho_pdf, 'rb') as arquivo_pdf:
                leitor_pdf = PdfReader(arquivo_pdf)
                numero_de_paginas = len(leitor_pdf.pages)

            # Armazena o intervalo de páginas
            intervalo_paginas = [1, int(numero_de_paginas)]  # A primeira página é 1 e a última é o total
            c = leitorfichas.pdf(caminho_pdf,[tipo],intervalo_paginas)
            
            a = c.retornalista()
            
            app.cache.set(f'adicionais{session["nome"]}', json.dumps(c.adicionais))
            app.cache.set(f'dataadmissao{session["nome"]}', c.retornadataadmissao())
            app.cache.set(f'dicficha{session["nome"]}', json.dumps(a))
            return redirect(url_for('inserirpdfficha2'))
        return render_template('submenu1/leitorfichas1.2.html')
    return redirect(url_for('login'))

@app.route('/inserirmodo', methods=['GET', 'POST'])
def inserirmodo():
    if 'nome' in session:
        app.cache.set(f'usuarioportal{session["nome"]}', json.dumps(['Falso'])) #setar as credenciais que o usuário colocou do servidor como falso
        return render_template('submenu1/leitorfichasintermed.html')
    return redirect(url_for('login'))

@app.route('/inserirmodocorrecao', methods=['GET', 'POST'])
def inserirmodocorrecao():
    if 'nome' in session:
        return render_template('submenu1/leitorfichasintermed2.html')
    return redirect(url_for('login'))

@app.route('/home', methods=['GET', 'POST'])
def home():
    if 'nome' in session:
        foto = app.cache.get(f'profilepic{session['nome']}')
        lista = json.loads(app.cache.get(f'credenciaislog{session['nome']}'))
        print(lista)
        return render_template('home.html', nome=lista[4], nomedoarquivo= foto.decode('utf-8'),mensagem=versiculodia)
    return redirect(url_for('login'))

@app.route('/usuario', methods=['GET', 'POST'])
def usuario():
    if 'nome' in session:
        nomedoarquivo = app.cache.get(f'profilepic{session['nome']}').decode('utf-8')
        x = vl.retorncred()
        x = json.loads(app.cache.get(f'credenciaislog{session['nome']}'))

        if request.method == 'POST':
            nome = request.form['nome']
            senha = request.form['senha']
            ##### atualizar imagem
            if 'image' in request.files:
                file = request.files['image']
                if file and operador.allowed_file(file.filename):
                    filename = f'{x[1]}.png'  # Nome do arquivo para salvar
                    upload = 'static/profilepic'
                    file_path = os.path.join(upload, filename)
                    if os.path.exists(file_path):
                        os.remove(file_path)
                    print('salvando nova foto')
                    file.save(file_path)
            # Faça algo com os dados recebidos, como salvar no banco de dados
            vl.atualizarsenha(nome,senha)
            return render_template('perfil.html', login=x[1], mensagem = 'Inserido com sucesso!',nomedoarquivo = nomedoarquivo)
        return render_template('perfil.html', login=x[1], nomedoarquivo = nomedoarquivo)
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.pop('nome', None)  # Remove o nome do usuário da sessão
    vl.deslog()
    return redirect(url_for('login'))

@app.route('/enviar_dados_e_pdf', methods=['POST','GET'])
def receber_dados_e_pdf():
    if 'nome' in session:
        # Verifica se foi enviado um arquivo PDF
        if 'pdfFile' in request.files:
            # Recebe os dados do formulário
            numero = request.form['numero']
            texto = request.form['texto']
            
            pdf_file = request.files['pdfFile']
            random_name = str(uuid.uuid4().hex[:10])  # 10 letras aleatórias
            data_atual = datetime.now().strftime('%Y-%m-%d')
            pdf_filename = f"{random_name}_{data_atual}.pdf"
            upload_folder = 'archupload/pdf/'
            pdf_path = os.path.join(upload_folder, pdf_filename)
            pdf_file.save(pdf_path)
            
            return render_template('vizualizadorpdf.html')
        return render_template('vizualizadorpdf.html')
    return redirect(url_for('login'))

@app.route('/identificareenviarficha', methods=['POST','GET'])
def identificareenviarficha():
    if 'nome' in session:
        if request.method == 'POST':
            login = request.form.get('login')
            senha = request.form.get('senha')
            ano_inicio = request.form.get('ano_inicio')
            ano_fim = request.form.get('ano_fim')
            print(f'Login: {login}, Senha: {senha}, Ano Início: {ano_inicio}, Ano Fim: {ano_fim}')
            app.cache.set(f'usuarioportal{session["nome"]}',json.dumps([login,senha]))
            #criando o diretorio para cuidar da operação
            random_name = str(uuid.uuid4().hex[:10])  # 10 letras aleatórias
            diretorio_atual = os.path.dirname(os.path.abspath(__file__))
            caminho_tempfiles = os.path.join(diretorio_atual, 'tempfiles', 'pdffichaportal',random_name)
            if not os.path.exists(caminho_tempfiles):
                os.makedirs(caminho_tempfiles)
            
            lista = []
            for a in range(int(ano_inicio),int(ano_fim)+1):
                lista.append(a)
                
            termos = request.form.get('contracheques')    
            print(termos)
            
            if termos == 'on':
                #emissor CONTRACHEQUE
                inicio = request.form.get('inicio')
                fim = request.form.get('fim')
                mensagem = 'Sucesso ao baixar contracheques!'
                try:
                    a = projet.emissorficha2(caminho_tempfiles,login,senha,[ano_inicio,ano_fim,inicio,fim]) #instanciar valores dentro da lista
                    wbo = a.inicio() #começar webselenium
                except:
                    mensagem = 'Erro ao baixar fichas, conteúdo incompleto, contacte o administrador'
                    wbo = 'Erro ao baixar fichas, conteúdo incompleto'
                if wbo == 'Erro de Login':
                    return render_template('erros/errodelogin.html', login = login, senha = senha, link = '/identificareenviarficha')
                a.juntar_pdfs_da_pasta('pdfunido.pdf')
            
            else:
                #emissor FICHA
                mensagem = 'Sucesso ao baixar fichas!'
                try:
                    a = projet.emissorficha(caminho_tempfiles,login,senha,lista) #instanciar valores dentro da lista
                    wbo = a.inicio() #começar webselenium
                except:
                    mensagem = 'Erro ao baixar fichas, conteúdo incompleto, contacte o administrador'
                    wbo = 'Erro ao baixar fichas, conteúdo incompleto'
                if wbo == 'Erro de Login':
                    return render_template('erros/errodelogin.html', login = login, senha = senha, link = '/identificareenviarficha')
                a.juntar_pdfs_da_pasta('pdfunido.pdf')
            
            caminhodownload = f'{str(caminho_tempfiles).replace('\\','/')}/pdfunido.pdf'
            app.cache.set(f'fichacaminhos{session['nome']}',caminhodownload)
            return render_template('submenu1/extrairficha.html', mensagem = mensagem,   caminho_diretorio = caminhodownload)
        return render_template('submenu1/extrairficha.html')
    return redirect(url_for('login'))

@app.route('/download_fichas',methods=['POST','GET'])
def download_fichas():
    if 'nome' in session:
        # Lógica para obter o caminho do arquivo gerado
        #caminho_arquivo = app.cache.get(f'fichacaminhos{session['nome']}').decode('utf-8')
        diretorio_recebido = request.form.get('diretorio')
        return send_file(diretorio_recebido, as_attachment=True)
    return redirect(url_for('login'))

@app.route('/identificareenviarprog', methods=['POST','GET'])
def identificareenviarprog():
    if 'nome' in session:
        if request.method == 'POST':
            cpf = request.form['cpf']
            senha = request.form['senha']
    
            current_directory = os.path.dirname(os.path.abspath(__file__))
            current_directory_ = current_directory.replace('/',r'\\')
            
            tempfiles_directory = os.path.join(current_directory_, 'tempfiles', 'pdffichaportal')

            a = projet.emissorprogressoes(tempfiles_directory)
            b = a.inicio(senha,cpf) #se der errado resulta em erro de login
            
            if b == 'Erro de Login':
                return render_template('erros/errodelogin.html', login = cpf, senha = senha, link = '/identificareenviarprog')
            
            arquivos = [os.path.join(tempfiles_directory, arquivo) for arquivo in os.listdir(tempfiles_directory) if os.path.isfile(os.path.join(tempfiles_directory, arquivo))]

            # Encontra o arquivo mais recente com base no tempo de modificação
            arquivo_mais_recente = max(arquivos, key=os.path.getmtime)
            app.cache.set(f'progressaocaminhos{session['nome']}',arquivo_mais_recente)
            return render_template('submenu1/extrairprog.html',mensagem=f'Documento gerado com sucesso!')
        return render_template('submenu1/extrairprog.html')
    return redirect(url_for('login'))

@app.route('/download_prog')
def download_prog():
    # Lógica para obter o caminho do arquivo gerado
    caminho_arquivo = app.cache.get(f'progressaocaminhos{session['nome']}').decode('utf-8')
    return send_file(caminho_arquivo, as_attachment=True)

@app.route('/atualizarinicialx', methods=['POST','GET'])
def atualizarinicialx():
    if 'nome' in session:
        data_atual = datetime.now()
        # Formata a data no formato mês/ano
        mes_ano = data_atual.strftime('%m/%Y')
        operador.atualizar_last_atualizacao_indice(mes_ano)
        
        tm = mes_ano.split('/')
        oldano = int(int(tm[1])-5)
        mes_anoold = f'{tm[0]}/{oldano}'
        
        print(mes_anoold,mes_ano)
        compilados = ['7347394-20.2024.1.00.6841','Bonifacio Silva','Alexandre Silva Pinheiro','Inicial','000000',mes_anoold,mes_ano,'50','on','242.500.530-75']
        
        current_directory = os.path.dirname(os.path.abspath(__file__))
        tempfiles_directory = os.path.join(current_directory, 'tempfiles\\projefatualizarinicial')

        a = projet.prowefweb(tempfiles_directory)
        a.continueper(compilados)
        
        ##enviar arquivo
        
        arquivos = os.listdir(tempfiles_directory)
        arquivos = [os.path.join(tempfiles_directory, arquivo) for arquivo in arquivos if os.path.isfile(os.path.join(tempfiles_directory, arquivo))]
        arquivo_mais_recente = max(arquivos, key=os.path.getmtime)  
        
        caminho_arquivo = os.path.join(tempfiles_directory, arquivo_mais_recente)
        caminho_ = caminho_arquivo.replace('\\','/')
        
        alista = leitorfichas.leitorprojef(caminho_)
        lista = alista.returnconteudo()
        print(lista)
        directoryplan2 = os.path.join(current_directory, 'staticdocs', 'difevencimentos','vaziainicial.xlsx') #seta a planilha vazia a ser alterada
        directoryplan1 = os.path.join(current_directory, 'staticdocs', 'difevencimentos','diferencavencimentospdf.xlsx') #seta a planilha vazia a ser alterada
        planilha.criadorplanilhaprojef(directoryplan2,directoryplan1,lista)
        return redirect(url_for('portal1'))
    return redirect(url_for('login'))

@app.route('/captarplanilhainicial')
def captarplanilhainicial():
    if 'nome' in session:
        # Lógica para obter o caminho do arquivo gerado
        current_directory = os.path.dirname(os.path.abspath(__file__))
        directoryplan2 = os.path.join(current_directory, 'staticdocs', 'difevencimentos','diferencavencimentospdf.xlsx') #seta a planilha vazia a ser alterada
        return send_file(directoryplan2, as_attachment=True)
    return redirect(url_for('login'))

@app.route('/portal1', methods=['POST','GET'])
def portal1():
    if 'nome' in session:
        if request.method == 'POST':
            menu_option = request.form.get('menu_option')
            if menu_option == 'page1': #Cálculo de Petição Inicial
                app.cache.set(f'percorrimento{session['nome']}', 15)
                return redirect(url_for('second.inicialcalculproprio'))#second é da rota blueprints
            elif menu_option == 'func2': #Cálculo de Petição Inicial
                app.cache.set(f'percorrimento{session['nome']}', 14)
                return redirect(url_for('inserirmodo'))
            elif menu_option == 'func3':
                return redirect(url_for('identificareenviarficha'))
            elif menu_option == 'func4':
                return redirect(url_for('identificareenviarprog'))
            elif menu_option == 'func5':
                return redirect(url_for('atualizarinicialx'))
            elif menu_option == 'func6':
                return redirect(url_for('captarplanilhainicial'))
            elif menu_option == 'func7':
                return redirect(url_for('second.calculojbs'))
            elif menu_option == 'func8':
                return redirect(url_for('second.calculojbs2'))
            else:
                return redirect(url_for('home'))
        return render_template('submenu1/menu1.html', datalast = operador.last_atualizacao_indice())
    return redirect(url_for('login'))
# Função para executar o servidor Flask

def run():
    port = 5001  # Porta do servidor Flask
    #port = input('PORT:')
    #app.run(host='0.0.0.0', port=port, debug=True)
    app.run(host='0.0.0.0', port=port, debug=True,ssl_context=('certificate.pem', 'private_key.pem')) 

if __name__ == '__main__':
    run()
