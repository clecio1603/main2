import os
import sys
import uuid
from datetime import datetime
import locale
import sqlite3
import ast

# Defina a localidade para Português do Brasil
locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'supportpython')))

from flask import Blueprint, send_file, current_app, session, redirect, url_for, render_template, request, render_template_string, jsonify # type: ignore
import json
import passivodeprogressao as pas # type: ignore
import novosdadosplanilha as projet # type: ignore
import bancodedadosop as bankop # type: ignore
import leitorfichas as leitorfichas # type: ignore
import operadoresextramain as operador # type: ignore
import leitorplanilha as planilha # type: ignore
import leitornewpdf as leitornewpdf # type: ignore

vl = bankop.cosBUID()

cvUPLOAD_FOLDER = 'tempfiles/pdfficha'

# Definindo o Blueprint
second_bp = Blueprint('second', __name__)

# Rotas adicionais definidas neste Blueprint
@second_bp.route('/rota_alternativa', methods=['GET', 'POST'])
def rota_alternativa():
    cachex = current_app.cache
    if 'nome' in session:
        return f'Usuário logado: {json.loads(cachex.get(f'credenciaislog{session['nome']}'))}'
    else:
        return 'Usuário não está logado.'

@second_bp.route('/outra_rota', methods=['GET', 'POST'])
def outra_rota():
    return 'Outra rota do Blueprint second_bp'

@second_bp.route('/inicialcalculproprio')
def inicialcalculproprio():
    if 'nome' in session:
        return render_template('submenu1/calcinicial.html')
    return redirect(url_for('login'))

@second_bp.route('/passivosprogressoes', methods=['GET', 'POST'])
def passivosprogressoes():
    if 'nome' in session:
        cachex = current_app.cache
        if request.method == 'POST':
            if 'pdf-file' in request.files:
                pdf_file = request.files['pdf-file']
                if pdf_file and pdf_file.filename.endswith('.pdf'):
                    # Salvar o arquivo PDF no servidor
                    random_name = str(uuid.uuid4().hex[:10])
                    dir = f'{cvUPLOAD_FOLDER}/{random_name}.pdf'
                    pdf_file.save(dir)
                    # Redirecionar para a mesma página com um parâmetro de sucesso
                    a = pas.pdfPROJETO2(dir)
                    a.inicio()
                    b = a.Rdic()
                    cachex.set(f'passivoinicial{session['nome']}',json.dumps(b))
                    return redirect(url_for('second.passivosprogressoes2'))
        return render_template('submenu1/parte1correcao.html')
    return redirect(url_for('login'))

@second_bp.route('/passivosprogressoes2', methods=['GET', 'POST'])
def passivosprogressoes2():
    if 'nome' in session:
        cachex = current_app.cache
        dados = json.loads(cachex.get(f'passivoinicial{session['nome']}'))
        if request.method == "POST":
            dadosnot = []
            indices = [key.split('_')[1] for key in request.form if key.startswith('data_')]
            
            # Agora, percorremos esses índices para pegar as datas e valores
            for index in indices:
                data = request.form.get(f'data_{index}', '')
                valor = request.form.get(f'valor_{index}', '')
                tipo = request.form.get(f'tipo_{index}', '')
                # Verifique se a data é válida ou faça outros tipos de validação aqui
                              
                print(tipo,data,valor)
                try:
                    x = 0 
                    valor_float = float(valor.replace(',', '.'))  # Substitui vírgula por ponto
                    for a in dadosnot:
                        if data == a['data']:
                            a['valornovo'] = float(a['valornovo']) + valor_float
                            x = 1
                    if x == 0:
                        dadosnot.append({'data':data,'referencia':'','valorantigo':0,'valornovo':valor})
                        
                except:
                    print(f'Linha ignorada: {tipo}, {valor}, {data}')  # Adicione print para depuração
            
            for a in dadosnot:
                a['valornovo'] = locale.currency(float(a['valornovo']), grouping=True)
            
            database = request.form.get('database')
            
            if database != '': #quando tiver montante __________________________MONTANTE____________
                
                ###gerar planilha alternativa
                random_name = str(uuid.uuid4().hex[:10])
                tm = database.split('/')
                oldano = int(int(tm[1])-16)
                mes_anoold = f'{tm[0]}/{oldano}'
                compilados = ['7347394-20.2024.1.00.6841','Bonifacio Silva','Alexandre Silva Pinheiro','Inicial','000000',mes_anoold,database,'50','on','242.500.530-75']
                current_directory = os.path.dirname(os.path.abspath(__file__))
                diretorio_pai = os.path.dirname(current_directory)
                diretorio_ate_diretorio = os.path.dirname(diretorio_pai)
                diretorio_absoluto = os.path.abspath(diretorio_ate_diretorio)
                tempfiles_directory = os.path.join(diretorio_absoluto,'servidordiaslima\\tempfiles\\projefatualizarinicial')
                tyu = projet.prowefweb(tempfiles_directory,database=database)
                tyu.continueper(compilados)
                arquivos = os.listdir(tempfiles_directory)
                arquivos = [os.path.join(tempfiles_directory, arquivo) for arquivo in arquivos if os.path.isfile(os.path.join(tempfiles_directory, arquivo))]
                arquivo_mais_recente = max(arquivos, key=os.path.getmtime)  
                caminho_arquivo = os.path.join(tempfiles_directory, arquivo_mais_recente)
                caminho_ = caminho_arquivo.replace('\\','/')
                alista = leitorfichas.leitorprojef(caminho_)
                lista = alista.returnconteudo()
                print(lista)
                directoryplan2 = os.path.join(diretorio_absoluto, 'servidordiaslima','staticdocs', 'difevencimentos','vaziacorrecao.xlsx') #seta a planilha vazia a ser alterada
                directoryplan1 = os.path.join(diretorio_absoluto, 'servidordiaslima','tempfiles', 'temp',f'{random_name}corrigido{tm[0]}{tm[1]}.xlsx') #seta onde a planilha vai
                planilha.criadorplanilhaprojef(directoryplan2,directoryplan1,lista)
                ###finalizar
                
                directoryplan2 = os.path.join(diretorio_absoluto,f'servidordiaslima/tempfiles/excelexportar/{random_name}.xlsx').replace('\\','/')
                directoryplan3 = os.path.join(diretorio_absoluto,f'servidordiaslima/tempfiles/excelexportar/{random_name}.pdf').replace('\\','/')

                b = planilha.leitordiferencavencimentos(dadosnot,directoryplan1,directoryplan2,'NOME', [],database=database)
                b.inicio()
                d = operador.exceltopdf(directoryplan1,directoryplan3)
                
                #CALCULAR MONTANTE
                
                cba = operador.procurarvalorcelula(directoryplan2, ['O249'])
                
                procurarresultado = cba[0]['valor']
                
                data_atual = datetime.now()
                mes_ano_str = data_atual.strftime("%m/%Y")
                
                montante = [{'data':mes_ano_str,'referencia':'','valorantigo':0,'valornovo':procurarresultado}]
                
                directoryplan = os.path.join(diretorio_absoluto,'servidordiaslima/staticdocs/difevencimentos/correcaopdf.xlsx')
                directoryplan4= os.path.join(diretorio_absoluto,f'servidordiaslima/tempfiles/excelexportar/{random_name}2.xlsx').replace('\\','/')
                directoryplan5 = os.path.join(diretorio_absoluto,f'servidordiaslima/tempfiles/excelexportar/{random_name}2.pdf').replace('\\','/')
                
                b = planilha.leitordiferencavencimentos(montante,directoryplan,directoryplan4,'NOME', []) #converter montante
                b.inicio()
                d = operador.exceltopdf(directoryplan4,directoryplan5)
                
                directoryplan6 = os.path.join(diretorio_absoluto,f'servidordiaslima/tempfiles/excelexportar/{random_name}zipcompactado.zip').replace('\\','/') #ARQUIVO ZIP
                operador.compactar_arquivos([directoryplan2,directoryplan3,directoryplan4,directoryplan5],directoryplan6)
                
                cachex.set(f'directoryplan2{session['nome']}',directoryplan6)
                cachex.set(f'directoryplan3{session['nome']}',directoryplan6)
                
                return render_template('submenu1/calcinicial2.html', dados=dados, excel = directoryplan6, pdf = directoryplan6, mostrarbotao = True)
            
            else: #quando não tiver uma planilha base diferente e aquele calculo do montante for algo simples
                
                random_name = str(uuid.uuid4().hex[:10])
                current_directory = os.path.dirname(os.path.abspath(__file__))
                diretorio_pai = os.path.dirname(current_directory)
                diretorio_ate_diretorio = os.path.dirname(diretorio_pai)
                diretorio_absoluto = os.path.abspath(diretorio_ate_diretorio)
                
                directoryplan = os.path.join(diretorio_absoluto,'servidordiaslima/staticdocs/difevencimentos/correcaopdf.xlsx')
                directoryplan2 = os.path.join(diretorio_absoluto,f'servidordiaslima/tempfiles/excelexportar/{random_name}.xlsx').replace('\\','/')
                directoryplan3 = os.path.join(diretorio_absoluto,f'servidordiaslima/tempfiles/excelexportar/{random_name}.pdf').replace('\\','/')

                b = planilha.leitordiferencavencimentos(dadosnot,directoryplan,directoryplan2,'NOME', [])
                b.inicio()
                d = operador.exceltopdf(directoryplan2,directoryplan3)
                
                cachex.set(f'directoryplan2{session['nome']}',directoryplan2)
                cachex.set(f'directoryplan3{session['nome']}',directoryplan3)
                
                return render_template('submenu1/calcinicial2.html', dados=dados, excel = directoryplan2, pdf = directoryplan3, mostrarbotao = True)
        
        for item in dados:
            item['valor'] = item['valor'].replace('.', '')
            item['valor'] = item['valor'].replace(',', '.')      
            
        return render_template('submenu1/calcinicial2.html', dados=dados)
    
    return redirect(url_for('login'))

@second_bp.route('/download/excel')
def download_excel():
    if 'nome' in session:
        cachex = current_app.cache
        return send_file(cachex.get(f'directoryplan2{session['nome']}').decode('utf-8'), as_attachment=True)
    return redirect(url_for('login'))
    
# Rota para baixar o arquivo PDF usando o caminho completo
@second_bp.route('/download/pdf')
def download_pdf():
    if 'nome' in session:
        cachex = current_app.cache
        return send_file(cachex.get(f'directoryplan3{session['nome']}').decode('utf-8'), as_attachment=True)
    return redirect(url_for('login'))

@second_bp.route('/atualizarinicialy', methods=['POST','GET'])
def atualizarinicialy():
    if 'nome' in session:
        data_atual = datetime.now()
        # Formata a data no formato mês/ano
        mes_ano = data_atual.strftime('%m/%Y')
        
        tm = mes_ano.split('/')
        oldano = int(int(tm[1])-16)
        mes_anoold = f'{tm[0]}/{oldano}'
        
        compilados = ['7347394-20.2024.1.00.6841','Bonifacio Silva','Alexandre Silva Pinheiro','Inicial','000000',mes_anoold,mes_ano,'50','on','242.500.530-75']
        
        current_directory = os.path.dirname(os.path.abspath(__file__))

        # Obtendo o diretório pai do arquivo blueprint
        diretorio_pai = os.path.dirname(current_directory)

        # Subindo um nível
        diretorio_ate_diretorio = os.path.dirname(diretorio_pai)

        # Obtendo o diretório absoluto
        diretorio_absoluto = os.path.abspath(diretorio_ate_diretorio)
        
        
        tempfiles_directory = os.path.join(diretorio_absoluto,'servidordiaslima\\tempfiles\\projefatualizarinicial')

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
        directoryplan2 = os.path.join(diretorio_absoluto, 'servidordiaslima','staticdocs', 'difevencimentos','vaziacorrecao.xlsx') #seta a planilha vazia a ser alterada
        directoryplan1 = os.path.join(diretorio_absoluto, 'servidordiaslima','staticdocs', 'difevencimentos','correcaopdf.xlsx') #seta a planilha vazia a ser alterada
        planilha.criadorplanilhaprojef(directoryplan2,directoryplan1,lista)
        return redirect(url_for('portal1'))
    return redirect(url_for('login'))

@second_bp.route('/downloadextrato')
def downloadextrato():
    if 'nome' in session:
        cachex = current_app.cache
        return send_file(cachex.get(f'caminhoparaEXTRATO{session['nome']}').decode('utf-8'), as_attachment=True)
    return redirect(url_for('login'))

@second_bp.route('/downloadficha')
def downloadficha():
    if 'nome' in session:
        cachex = current_app.cache
        return send_file(cachex.get(f'caminhoparaFICHA{session['nome']}').decode('utf-8'), as_attachment=True)
    return redirect(url_for('login'))

@second_bp.route('/cadastrarcliente', methods=['POST','GET'])
def cadastrarcliente():
    if 'nome' in session:
        cachex = current_app.cache
        if request.method == "POST":

            lista = json.loads(cachex.get(f'credenciaislog{session['nome']}'))
             
            id = lista[0]
            nome = request.form.get('nome')
            cpf = request.form.get('cpf')
            observacoes = request.form.get('observacoes')
            tolkien = operador.tolkien(nome,cpf)
            
            vl.insert_into_clientes(id, nome, cpf,tolkien,observacoes)
            
            mensagem = f'Inserido com sucesso! Nome: {nome}, CPF: {cpf}, SENHA GERADA: {tolkien}'

            return render_template('clientes/cadastrarclientes.html',dados = mensagem )

        return render_template('clientes/cadastrarclientes.html')

    return redirect(url_for('login'))

@second_bp.route('/pesquisarcliente', methods=['POST','GET'])
def pesquisarcliente():
    if 'nome' in session:
        if request.method == "POST":

            cpf = request.form.get('cpf')
            token = request.form.get('token')
            action = request.form.get('action')

            if action == 'search_cpf':
                # Lógica para pesquisa com CPF
                a = vl.consultarclientes('cpf',cpf)

            elif action == 'search_token':
                # Lógica para pesquisa com Token
                a = vl.consultarclientes('senha',token)
            else:
                return "Ação desconhecida"
            return render_template('clientes/consultarclientes.html',dados = a)

        return render_template('clientes/consultarclientes.html')

    return redirect(url_for('login'))

@second_bp.route('/menu2', methods=['POST','GET'])
def menu2():
    if 'nome' in session:
        return render_template('clientes/menu2.html')
    return redirect(url_for('login'))

@second_bp.route('/passivosprogressoesonline', methods=['POST','GET'])
def passivosprogressoesonline():
    if 'nome' in session:
        cachex = current_app.cache
        if request.method == "POST":
            login = request.form.get('login')
            senha = request.form.get('senha')
            ano_inicio = request.form.get('ano_inicio')
            ano_fim = request.form.get('ano_fim')
            lista = []
            for a in range(int(ano_inicio),int(ano_fim)+1):
                lista.append(a)
                
            current_directory = os.path.dirname(os.path.abspath(__file__))
            # Obtendo o diretório pai do arquivo blueprint
            diretorio_pai = os.path.dirname(current_directory)
            # Subindo um nível
            diretorio_ate_diretorio = os.path.dirname(diretorio_pai)
            # Obtendo o diretório absoluto
            diretorio_absoluto = os.path.abspath(diretorio_ate_diretorio)   
            random_name = str(uuid.uuid4().hex[:10])

            tempfiles_directory = os.path.join(diretorio_absoluto,f'servidordiaslima\\tempfiles\\pdffichaportal\\{random_name}\\')
            
            if not os.path.exists(tempfiles_directory):
                os.makedirs(tempfiles_directory)
            classe = projet.calculoinicialco(tempfiles_directory,login,senha,lista)
            output_pdf = 'pdf_unido.pdf' 
            classe.juntar_pdfs_da_pasta(output_pdf)
            #a = calculoinicialco(dir,'527.901.501-68','19101973',anos)
            
            doc = os.path.join(tempfiles_directory,'pdf_unido.pdf')
            
            a = pas.pdfPROJETO2(doc)
            a.inicio()
            b = a.Rdic()
            cachex.set(f'passivoinicial{session['nome']}',json.dumps(b))
            return redirect(url_for('second.passivosprogressoes2'))
        return render_template('submenu1/calcinicial2.1.html')
    return redirect(url_for('login'))

@second_bp.route('/adicionais', methods=['GET', 'POST'])
def adicionais():
    if 'nome' in session:
        cachex = current_app.cache

        if request.method == 'POST':
            updated_data = request.form
            new_data = []
            cargahoraria = updated_data.get('cargahoraria', '')  # Obtendo a carga horária
            cargahoraria = cargahoraria.replace('@','')
            cachex.set(f'cargahorariaf{session['nome']}',cargahoraria)
            print(f'carga horaria é {cargahoraria}')
            # Iterar pelos dados enviados e criar uma nova lista
            for i in range(len(updated_data.getlist('tipo'))):
                tipo = updated_data.getlist('tipo')[i]
                data = updated_data.getlist('data')[i]
                valor = updated_data.getlist('valor')[i]
                if valor != '0,00' and valor !='0' and valor !='0,0' and tipo != '' and data != '' and valor != '': 
                    try:
                        bx = valor
                        bx = bx.replace('.','')
                        bx = bx.replace(',','.')
                        float(bx)
                        new_data.append({'tipo':tipo,'data':data,'valor':valor})
                    except:
                        pass
            # Atualiza os dados globais
            data = new_data
            print(f'adicionais filtrados: {data}')
            cachex.set(f'adicionaisfiltro{session['nome']}', json.dumps(data))
            return redirect(url_for('inserirpdfficha4'))
        
        # Renderiza a página com os dados
        dados = json.loads(cachex.get(f'adicionais{session["nome"]}'))
        cargahoraria = cachex.get(f'cargahoraria{session['nome']}').decode('utf-8')

        return render_template('submenu1/adicionais.html', data=dados, cargahoraria = cargahoraria)
    
    return redirect(url_for('login'))

@second_bp.route('/fichatoexcelpt1', methods=['GET', 'POST']) #NA PARTE DE LEITORFICHAPT2, POSSIBILIDADE DE DADOS EM EXCEL!
def fichatoexcelpt1():
    if 'nome' in session:
        cachex = current_app.cache
        # Captura os dados JSON enviados na requisição
        data = request.get_json()
        # Extraindo informações
        nome = data.get('nome')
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
        cachex.set(f"emissorficha{session['nome']}" , json.dumps(dados))
        return jsonify({"message": "Dados recebidos com sucesso!"})  
    
@second_bp.route('/fichatoexcelpt2', methods=['GET', 'POST']) #NA PARTE DE LEITORFICHAPT2, POSSIBILIDADE DE DADOS EM EXCEL! CONVERSÃO E CRIAÇÃO DO EXCEL
def fichatoexcelpt2():
    if 'nome' in session:
        random_name = str(uuid.uuid4().hex[:10])
        cachex = current_app.cache   
        dados = json.loads(cachex.get(f"emissorficha{session['nome']}"))
        current_directory = os.path.dirname(os.path.abspath(__file__))
        diretorio_pai = os.path.dirname(current_directory)
        diretorio_ate_diretorio = os.path.dirname(diretorio_pai)
        diretorio_absoluto = os.path.abspath(diretorio_ate_diretorio)
        tempfiles_directory = os.path.join(diretorio_absoluto,f'servidordiaslima/tempfiles/temp/{random_name}.xlsx') #nome do arquivoexcel
        operador.inserir_dados_em_planilha(dados,tempfiles_directory)
        return send_file(tempfiles_directory, as_attachment=True)
    return redirect(url_for('login'))

@second_bp.route("/escalasonline", methods=["GET", "POST"])
def escalasonline():
    if 'nome' in session:
        if request.method == "POST":
            nome = request.form["nome"].upper()
            data = request.form["data"].upper()
            data2 = request.form["datafim"].upper()
            local = request.form["local"].upper()
            arquivo = request.form["arquivo"]
            # Aqui você pode processar os dados (salvar em banco, exibir, etc)
            semelhantes = request.form.get('semelhantes')  
            if semelhantes == 'on':
                line1 = f'SELECT * FROM registros WHERE nome LIKE "{nome}%"'
            else:
                line1 = f'SELECT * FROM registros WHERE nome = "{nome}"'
            if data != '':
                line1 = f'{line1} AND ('
                x = operador.entremesessqlite(data,data2)
                for a in range(0,len(x)):
                    if a == 0:
                        line1 = f'{line1} data LIKE "{x[a]}"'
                    else:
                        line1 = f'{line1} OR data LIKE "{x[a]}"'
                line1 = f'{line1})'
            if local != '':
                line1 = f'{line1} AND local="{local}"'
            line1 = line1 + ';'
            
            
            print(f'começando query {line1}')
            try:
                # Conectar ao banco de dados SQLite
                conn = sqlite3.connect(r'C:\escalas\tabelaficha\registros.db') # -> ONDE FICA O BANCO DE DADOS REDIRECIONADOR
                cursor = conn.cursor()
                # Executar a query recebida
                cursor.execute(line1)
                # Buscar todos os resultados
                resultados = cursor.fetchall()
                # Fechar a conexão
                conn.close()
                # Retornar os resultados como uma lista de tuplas
                dir = r'C:/escalas/tabelaficha/pdf'#-> ONDE FICA O BANCO DE DADOS REDIRECIONADOR
                docnomes = []
                diretorios = []
                
                meses = {'JANEIRO':1, 'FEVEREIRO':2, 'MARÇO':3, 'ABRIL':4, 'MAIO':5, 'JUNHO':6, 'JULHO':7, 'AGOSTO':8, 'SETEMBRO':9, 'OUTUBRO':10, 'NOVEMBRO':11, 'DEZEMBRO':12}

                for a in resultados:
                    diretorio = a[4]
                    diretorio  = diretorio.split('pdf')[1]
                    
                    for chave, valor in meses.items():
                        if chave in diretorio:
                            diretoriocxc = diretorio.replace(chave, f"{valor} {chave}") 
                    
                    nomedevar = ''
                    for palavras in str(diretoriocxc).split('/'):
                        nomedevar = f'{nomedevar} {palavras.strip()}'
                        
                        
                    #docnomes.append(diretoriocxc.replace('/',''))
                    docnomes.append(nomedevar)
                    
                    diretorio = f'{dir}{diretorio}pdf'
                    diretorios.append(diretorio)
                
                print('docnomes',docnomes)
                current_directory = os.path.dirname(os.path.abspath(__file__))
                diretorio_pai = os.path.dirname(current_directory)
                diretorio_ate_diretorio = os.path.dirname(diretorio_pai)
                #diretorio_absoluto = os.path.abspath(diretorio_ate_diretorio)   
                tempfiles_directory = os.path.join(diretorio_pai,f'tempfiles\\temp\\{arquivo}.zip')
                
                newdir = []
                
                #iniciar o renomeador
                for a in diretorios:
                    a = a.replace('\\','/')
                    a = a.split('/')
                    line = ''
                    for cx in a:
                        line = f'{line}/{cx.lstrip()}'
                    newdir.append(line[1:])
                operador.compactar_arquivos(newdir,tempfiles_directory,docnomes)
                
                return render_template("escalas/escalas1.html", arquivo_zip=tempfiles_directory)
            except sqlite3.Error as e:
                print(f"Erro ao acessar o banco de dados: {e}")
                return None
            
        return render_template("escalas/escalas1.html")
    return redirect(url_for('login'))

@second_bp.route("/analisarescalasonline", methods=["GET", "POST"])
def analisarescalasonline():
    if 'nome' in session:
        line1 = ''
        results = []
        search_query = ''
        if request.method == 'POST':
            search_query = request.form.get('search')
            line1 = f'SELECT DISTINCT nome FROM registros WHERE nome LIKE "{search_query}%";'

            try:
                # Conectar ao banco de dados SQLite
                conn = sqlite3.connect(r'C:\escalas\tabelaficha\registros.db') # -> ONDE FICA O BANCO DE DADOS REDIRECIONADOR
                cursor = conn.cursor()
                # Executar a query recebida
                cursor.execute(line1)
                # Buscar todos os resultados
                cvc = cursor.fetchall()
                
                print(cvc)
                for a in cvc:
                    results.append(a[0])
                # Fechar a conexão
                conn.close()
                # Retornar os resultados como uma lista de tuplas

            except sqlite3.Error as e:
                print(f"Erro ao acessar o banco de dados: {e}")
                return None
            
        return render_template("escalas/procurarnomes.html", search_query=search_query, results=results)
    return redirect(url_for('login'))

@second_bp.route("/baixarescalasonline", methods=["GET", "POST"])
def baixarescalasonline():
    if 'nome' in session:
        arquivo_zip = request.args.get('arquivo_zip')
        if os.path.exists(arquivo_zip):
            return send_file(arquivo_zip, as_attachment=True)
        else:
            return "Arquivo não encontrado", 404
    return redirect(url_for('login'))

@second_bp.route("/calculojbs", methods=["GET", "POST"])
def calculojbs():
    if 'nome' in session:
        cachex = current_app.cache   

            # Verifique se o arquivo foi enviado
        if 'pdf_file' not in request.files:
            return render_template("submenu1/calcjoao.html",num='')

        random_name = str(uuid.uuid4().hex[:10])
        file = request.files['pdf_file']
        
        if file.filename == '':
            return 'Nenhum arquivo selecionado.'
        
        current_directory = os.path.dirname(os.path.abspath(__file__))
        diretorio_pai = os.path.dirname(current_directory)
        diretorio_ate_diretorio = os.path.dirname(diretorio_pai)
        diretorio_absoluto = os.path.abspath(diretorio_ate_diretorio) 
        tempfiles_directory1 = os.path.join(diretorio_absoluto,f'servidordiaslima\\tempfiles\\temp\\{random_name}')
        tempfiles_directory = os.path.join(diretorio_absoluto,f'servidordiaslima\\tempfiles\\temp\\{random_name}\\{random_name}file.pdf')
                # Salva o arquivo diretamente, sem verificar a extensão
        try:
            os.makedirs(tempfiles_directory1)
            file.save(tempfiles_directory)
        except Exception as e:
            return f'Erro ao salvar o arquivo: {str(e)}'
        
        methods = request.form.getlist("methods[]")
        # Captura os outros dados do formulário
        date = request.form['date']
        start_page = request.form['start_page']
        end_page = request.form['end_page']

        checkbox_value = request.form.get("example_checkbox")
        
        #Aqui é sobre o tipo de cálculo, se é mês a mês, ou tudo de uma vez
        if checkbox_value == "yes":
            if "metodo1" in methods:
                cachex.set(f"metodojbs{session['nome']}" , 'met1')
            else:
                cachex.set(f"metodojbs{session['nome']}" , 'met2')
            b = leitornewpdf.leitorcontracheque(tempfiles_directory,int(start_page),int(end_page),date)
            b.começar()
        else:
            b = leitornewpdf.pdfanalise(tempfiles_directory,int(start_page),int(end_page),date)
            cachex.set(f"metodojbs{session['nome']}" , 'None')
            
        return render_template("submenu1/pt1.html",descricoes=b.final, local = 'calculojbs1')
    return redirect(url_for('login'))

@second_bp.route("/calculojbs1", methods=["GET", "POST"])
def calculojbs1():
    if 'nome' in session:
        print('parte 1')
        if request.method == 'POST':
            cachex = current_app.cache               

            dados_retorno = {}
            dados_marcados = request.form.getlist('descricao')

            for desc in dados_marcados:
                valores_marcados = request.form.getlist(f"{desc}_valores")
                if valores_marcados:
                    valores_dicts = [ast.literal_eval(valor) for valor in valores_marcados]
                    dados_retorno[desc] = valores_dicts

            response_data = json.dumps(dados_retorno, ensure_ascii=False)
            response_dict = json.loads(response_data)
            
            
            #começar a gerar
            random_name = str(uuid.uuid4().hex[:10])
            current_directory = os.path.dirname(os.path.abspath(__file__))
            diretorio_pai = os.path.dirname(current_directory)
            diretorio_ate_diretorio = os.path.dirname(diretorio_pai)
            diretorio_absoluto = os.path.abspath(diretorio_ate_diretorio) 
            tempfiles_directory1 = os.path.join(diretorio_absoluto,f'servidordiaslima\\tempfiles\\temp\\{random_name}')
            finaldoc = os.path.join(diretorio_absoluto,f'servidordiaslima\\tempfiles\\temp\\{random_name}\\{random_name}finalfile.pdf')
            
            try:
                os.makedirs(tempfiles_directory1)
            except:
                return 'error'
            
            metodo = cachex.get(f'metodojbs{session['nome']}').decode('utf-8')
            
            if metodo == 'met1':
                leitornewpdf.projefaparte(response_dict,tempfiles_directory1)
            elif metodo == 'met2':
                leitornewpdf.projefaparte(response_dict,tempfiles_directory1,metodo=True)
            else:
                leitornewpdf.projefaparte(response_dict,tempfiles_directory1)
                
            operador.combinar_pdfs([tempfiles_directory1],finaldoc,lasttofirst=True)
            cachex.set(f'downloadjbs{session['nome']}', finaldoc)
            
            return render_template("submenu1/calcjoao.html",mostrar_botoes = True,num='')
    return redirect(url_for('login'))

@second_bp.route("/downloadcalculojbs", methods=["GET", "POST"])
def downloadcalculojbs():
    if 'nome' in session:
        cachex = current_app.cache   
        arquivo_zip = cachex.get(f'downloadjbs{session['nome']}').decode('utf-8')
        if os.path.exists(arquivo_zip):
            return send_file(arquivo_zip, as_attachment=True)
        else:
            return "Arquivo não encontrado", 404

@second_bp.route("/calculojbs2", methods=["GET", "POST"])
def calculojbs2():
    print('aqui')
    if 'nome' in session:
        cachex = current_app.cache               
            # Verifique se o arquivo foi enviado
        if 'pdf_file' not in request.files:
            return render_template("submenu1/calcjoao.html",num='2')

        random_name = str(uuid.uuid4().hex[:10])
        file = request.files['pdf_file']
        
        if file.filename == '':
            return 'Nenhum arquivo selecionado.'
        
        current_directory = os.path.dirname(os.path.abspath(__file__))
        diretorio_pai = os.path.dirname(current_directory)
        diretorio_ate_diretorio = os.path.dirname(diretorio_pai)
        diretorio_absoluto = os.path.abspath(diretorio_ate_diretorio) 
        tempfiles_directory1 = os.path.join(diretorio_absoluto,f'servidordiaslima\\tempfiles\\temp\\{random_name}')
        tempfiles_directory = os.path.join(diretorio_absoluto,f'servidordiaslima\\tempfiles\\temp\\{random_name}\\{random_name}file.pdf')
        finaldoc = os.path.join(diretorio_absoluto,f'servidordiaslima\\tempfiles\\temp\\{random_name}\\{random_name}finalfile.pdf')
        # Salva o arquivo diretamente, sem verificar a extensão
        try:
            os.makedirs(tempfiles_directory1)
            file.save(tempfiles_directory)
        except Exception as e:
            return f'Erro ao salvar o arquivo: {str(e)}'
        
        # Captura os outros dados do formulário
        date = request.form['date']
        start_page = request.form['start_page']
        end_page = request.form['end_page']
        
        checkbox_value = request.form.get('checkboxdg', 'off')  # saber se deseja o cálculo antigo / / Padrão para 'off' se não vier nada
        
        checkbox_value2 = request.form.get('checkboxdg2', 'off')  # saber se deseja o apenas pegar os quitados em folha / / Padrão para 'off' se não vier nada

        if checkbox_value == 'off':
            print('novo')
            
            if checkbox_value2 == 'off':
                b = leitornewpdf.leitorcalculodemais(tempfiles_directory,int(start_page),int(end_page),date,False)
            else:
                b = leitornewpdf.leitorcalculodemais(tempfiles_directory,int(start_page),int(end_page),date,True)
                
            b.comecar()
            cachex.set(f"metodojbs{session['nome']}" , 'met1')
            return render_template("submenu1/pt1.html",descricoes=b.final, local = 'calculojbs1')
        else:
            print('legado')
            b = leitornewpdf.pdfanalise2(tempfiles_directory,int(start_page),int(end_page),date)
            return render_template("submenu1/pt1.html",descricoes=b.final, local = 'calculojbs22')

    return redirect(url_for('login'))

@second_bp.route("/calculojbs22", methods=["GET", "POST"])
def calculojbs22():
    if 'nome' in session:
        print('parte2')
        if request.method == 'POST':
            cachex = current_app.cache               

            dados_retorno = {}
            dados_marcados = request.form.getlist('descricao')

            for desc in dados_marcados:
                valores_marcados = request.form.getlist(f"{desc}_valores")
                if valores_marcados:
                    valores_dicts = [ast.literal_eval(valor) for valor in valores_marcados]
                    dados_retorno[desc] = valores_dicts

            response_data = json.dumps(dados_retorno, ensure_ascii=False)
            response_dict = json.loads(response_data)
            
            
            #começar a gerar
            random_name = str(uuid.uuid4().hex[:10])
            current_directory = os.path.dirname(os.path.abspath(__file__))
            diretorio_pai = os.path.dirname(current_directory)
            diretorio_ate_diretorio = os.path.dirname(diretorio_pai)
            diretorio_absoluto = os.path.abspath(diretorio_ate_diretorio) 
            tempfiles_directory1 = os.path.join(diretorio_absoluto,f'servidordiaslima\\tempfiles\\temp\\{random_name}')
            finaldoc = os.path.join(diretorio_absoluto,f'servidordiaslima\\tempfiles\\temp\\{random_name}\\{random_name}finalfile.pdf')
            
            try:
                os.makedirs(tempfiles_directory1)
            except:
                return 'error'
            leitornewpdf.projefaparte2(response_dict,tempfiles_directory1)
            
            operador.combinar_pdfs([tempfiles_directory1],finaldoc,lasttofirst=True)
            cachex.set(f'downloadjbs{session['nome']}', finaldoc)
            
            return render_template("submenu1/calcjoao.html",mostrar_botoes = True,num='2')
    return redirect(url_for('login'))

@second_bp.route("/calculopontossistema", methods=["GET", "POST"])
def calculopontos():
    if 'nome' in session:
        return render_template("calculosprevidencia/uniao.html")   
    else:
        return render_template("calculosprevidencia/uniao.html")   
        #return redirect(url_for('login'))
@second_bp.route("/calculopedagiosistema", methods=["GET", "POST"])
def calculopedagio():
    if 'nome' in session:
        return render_template("calculosprevidencia/pedagioatualizado.html")   
    else:
        return render_template("calculosprevidencia/pedagioatualizado.html")   
        #return redirect(url_for('login'))