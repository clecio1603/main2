import sqlite3
from datetime import datetime
from flask import Blueprint, send_file, send_from_directory, current_app, session, redirect, url_for, render_template, request, render_template_string, jsonify, Response # type: ignore
import os
from flask_cors import CORS  # Importa o CORS
import sqlite3
from datetime import datetime, timedelta
import sys
import random
import string
import json
import openpyxl
from openpyxl.utils import get_column_letter

localdaspastas = 'C:\\inssbdp'

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'supportpython')))

six_bp = Blueprint('six', __name__)
CORS(six_bp)  # Habilita o CORS para todo o aplicativo

def exportar_rotinas_para_excel(lista_rotinas, nome_arquivo="rotinas_exportadas.xlsx"):
    """
    Recebe uma lista de rotinas (lista de listas) e exporta para um arquivo Excel.
    
    Parâmetros:
        lista_rotinas: list[list] — Lista de registros de rotina
        nome_arquivo: str — Nome do arquivo de saída (padrão: "rotinas_exportadas.xlsx")
    """
    # Cabeçalhos correspondentes aos dados
    cabecalhos = [
        "ID Rotina", "ID Cliente", "Inativo",
        "Observação", "Pasta", "Última Movimentação",
        "ID Cliente (Rep)", "Protocolo", "Nome",
        "CPF", "Nascimento", "Senha",
        "Tipo Benefício", "Usuário que cadastrou"
    ]
    
    # Criar workbook e worksheet
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Rotinas"

    # Escreve os cabeçalhos
    for col_num, cabecalho in enumerate(cabecalhos, start=1):
        ws.cell(row=1, column=col_num, value=cabecalho)

    # Escreve os dados linha por linha
    for row_num, rotina in enumerate(lista_rotinas, start=2):
        for col_num, valor in enumerate(rotina, start=1):
            ws.cell(row=row_num, column=col_num, value=valor)

    # Ajuste simples de largura das colunas
    for col in ws.columns:
        max_length = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max_length + 2

    # Salva o arquivo
    wb.save(nome_arquivo)

def listar_documentos(localdaspastas):
    try:
        # Lista apenas arquivos (ignora subpastas)
        arquivos = [
            nome for nome in os.listdir(localdaspastas)
            if os.path.isfile(os.path.join(localdaspastas, nome))
        ]
        return arquivos
    except Exception as e:
        return [f"Erro ao acessar o diretório: {e}"]

def alternar_status(id_rotina):
    conexao = sqlite3.connect("config/insschecker.db")
    cursor = conexao.cursor()

    try:
        # Obter o status atual
        cursor.execute("SELECT status FROM rotina WHERE id = ?", (id_rotina,))
        resultado = cursor.fetchone()

        if resultado is None:
            print("Registro não encontrado.")
            return

        status_atual = resultado[0]
        novo_status = not bool(status_atual)

        # Atualizar o status
        cursor.execute("UPDATE rotina SET status = ? WHERE id = ?", (novo_status, id_rotina))
        conexao.commit()

        print(f"Status atualizado para: {novo_status}")

    except Exception as e:
        print(f"Erro ao alterar status: {e}")
    finally:
        conexao.close()
        
def atualizar_cliente(id_cliente, protocolo, nome, nascimento, senha):
    conn = sqlite3.connect("config/insschecker.db")  # seu arquivo de banco de dados
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE clientes 
        SET protocolo = ?, nome = ?, nascimento = ?, senha = ?
        WHERE id = ?
    ''', (protocolo, nome, nascimento, senha, id_cliente))
    
    conn.commit()
   
def obterlogs(pesquisa_id):
    conexao = sqlite3.connect("config/insschecker.db")
    cursor = conexao.cursor()
    cursor.execute("""
        SELECT id, pesquisa_id, data, informacoes, sucesso 
        FROM logs 
        WHERE pesquisa_id = ?
        ORDER BY data DESC
    """, (pesquisa_id,))
    
    resultados = cursor.fetchall()
    conexao.close()
    return resultados

def buscarrotina(parametroday:int):
    """Se parametroday == 0, busca todas rotinas, se negativo, dá erro, qualquer número positivo é um parametro de retorno"""
    conn = sqlite3.connect('config/insschecker.db')
    cursor = conn.cursor()

    if parametroday == 0:
        cursor.execute('''
            SELECT *
            FROM rotina
            WHERE ultimamov IS NOT NULL
            ORDER BY date(ultimamov) ASC
        ''')
        
    else:
        cursor.execute(f'''
            SELECT *
            FROM rotina
            WHERE ultimamov IS NOT NULL
            ORDER BY date(ultimamov) DESC
            LIMIT {parametroday}
        ''')

    registros = cursor.fetchall()

    conn.close()
    return registros

def buscarrotinaid(idrotina):
    conn = sqlite3.connect('config/insschecker.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM rotina WHERE cliente_id = ? ', (idrotina,))
    resultado = cursor.fetchall()
    conn.close()
    return resultado

def gerarpastanome(tamanho_aleatorio=14):
    caracteres = string.ascii_letters + string.digits
    ano = datetime.now().strftime("%y")  # pega ano com 2 dígitos, ex: "25"
    parte_aleatoria = ''.join(random.choice(caracteres) for _ in range(tamanho_aleatorio))
    return parte_aleatoria + ano

def buscaeretorno(campo, valor):
    # Campos permitidos para evitar SQL injection
    campos_permitidos = ['id','protocolo', 'nome', 'cpf', 'nascimento', 'senha', 'beneficio']
    
    if campo not in campos_permitidos:
        raise ValueError("Campo inválido!")

    conn = sqlite3.connect('config/insschecker.db')
    cursor = conn.cursor()
    
    # Consulta com interpolação segura (evitando SQL injection)
    query = f"SELECT * FROM clientes WHERE {campo} = ?"
    cursor.execute(query, (valor,))
    resultados = cursor.fetchall()
    
    conn.close()
    return resultados

def inserir_rotina(cliente_id, status, observacao, pastas,mov = '-'):
    conn = sqlite3.connect('config/insschecker.db')
    cursor = conn.cursor()

    cursor.execute("PRAGMA foreign_keys = ON")

    cursor.execute('''
        INSERT INTO rotina (cliente_id, status, observacao, pastas, ultimamov)
        VALUES (?, ?, ?, ?, ?)
    ''', (cliente_id, status, observacao, pastas, mov))

    conn.commit()
    conn.close()
    print("Rotina inserida com sucesso.")

def inserir_log(pesquisa_id, informacoes, sucesso, data=None):
    conn = sqlite3.connect('config/insschecker.db')
    cursor = conn.cursor()

    cursor.execute("PRAGMA foreign_keys = ON")

    # Se data não for fornecida, usa a data/hora atual
    if data is None:
        data = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute('''
        INSERT INTO logs (pesquisa_id, data, informacoes, sucesso)
        VALUES (?, ?, ?, ?)
    ''', (pesquisa_id, data, informacoes, sucesso))

    conn.commit()
    conn.close()
    print("Log inserido com sucesso.")


def inserirbd(protocolo, nome, cpf, nascimento, senha, beneficio,user):
    conn = sqlite3.connect('config/insschecker.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO clientes (protocolo, nome, cpf, nascimento, senha, beneficio,user)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (protocolo, nome, cpf, nascimento, senha, beneficio,user))
    
    id_gerado = cursor.lastrowid
    
    conn.commit()
    conn.close()
    
    print("Cliente inserido com sucesso!")
    return id_gerado
    
    
def bdinsschecker():
    # Cria (ou abre) o banco de dados
    conn = sqlite3.connect('config/insschecker.db')
    cursor = conn.cursor()

    # Cria a tabela 'clientes'
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        protocolo TEXT NOT NULL,
        nome TEXT NOT NULL,
        cpf TEXT NOT NULL,
        nascimento TEXT NOT NULL,
        senha TEXT NOT NULL,
        beneficio TEXT NOT NULL,
        user TEXT NOT NULL
    )
    ''')
    conn.commit()
    
    # Ativa chaves estrangeiras
    cursor.execute("PRAGMA foreign_keys = ON")

    # Cria a tabela 'pesquisa' com chave estrangeira para 'clientes'
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rotina (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            status BOOLEAN,
            observacao TEXT,
            pastas TEXT,
            ultimamov DATE,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE
        )
    ''')
    
    # Salva as alterações após criar 'rotina'
    conn.commit()
    
    cursor.execute("PRAGMA foreign_keys = ON")

    # Criação da tabela 'logs'
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pesquisa_id INTEGER NOT NULL,
            data DATE NOT NULL,
            informacoes TEXT,
            sucesso BOOLEAN,
            FOREIGN KEY (pesquisa_id) REFERENCES pesquisa(id) ON DELETE CASCADE
        )
    ''')

    conn.commit()
    conn.close()

    print("Banco de dados e tabelas INSS.")
    
bdinsschecker()

@six_bp.route('/cadastroinssver', methods=['POST','GET'])
def cadastroinssver():
    if 'nome' in session:
        cachex = current_app.cache
        lista = json.loads(cachex.get(f'credenciaislog{session['nome']}'))
        data_hoje = datetime.now().strftime('%Y-%m-%d')
        if request.method == 'POST':
            nome = request.form.get('nome')
            protocoloreq = request.form.get('protocoloreq')
            cpf = request.form.get('cpf')
            nascimento = request.form.get('nascimento')
            senha = request.form.get('senha')
            beneficio = request.form.get('beneficio')
            arquivo = request.files.get('inputPDF')
            idc = inserirbd(protocoloreq,nome,cpf,nascimento,senha,beneficio,lista[1])
            nomepasta = gerarpastanome()
            inserir_rotina(idc,True,'Validação de login',nomepasta,data_hoje)
            os.mkdir(f'C:/inssbdp/{nomepasta}')
            if arquivo != None:
                arquivo.save(f'C:/inssbdp/{nomepasta}/protocolo.pdf')

            return f'sucesso'
        return render_template('inssverificador/cadastro.html')
    return redirect(url_for('login'))

@six_bp.route('/acompanharcadastrosinss', methods=['POST','GET'])
def acompanharcadastrosinss():
    if 'nome' in session:
        finallist = []
        lista = buscarrotina(50)
        for a in lista:
            lista2 = buscaeretorno('id',a[1])
            clienteid = lista2[0][0]
            protocolocliente = lista2[0][1]
            nomecliente = lista2[0][2]
            cpfcliente = lista2[0][3]
            datadenascimento = lista2[0][4]
            senha = lista2[0][5]
            tipo = lista2[0][6]
            
            status = a[2]
            observacao = a[3]
            ultimamov = a[5]
            finallist.append({'idcliente':clienteid,'protocolocliente':protocolocliente,'nomecliente':nomecliente,'cpfcliente':cpfcliente,'senha':senha,'tipo':tipo,'status':status,'ultimamov':ultimamov,'observacao':observacao})
        #return Response(str(finallist), content_type='text/html; charset=utf-8') 
        return render_template('inssverificador/painellista.html',data=finallist)
    return redirect(url_for('login'))

@six_bp.route('/acompanharcadastrosinssind/<param>', methods=['POST', 'GET'])
def acompanharcadastrosinssind(param):
    if 'nome' in session:
        if request.method == 'POST':
            dados = request.form.to_dict()
            if dados.get('nomecliente') and dados.get('senha') and dados.get('protocolocliente') and dados.get('datadenascimento'):
                print(dados['nomecliente'], dados['senha'], dados['protocolocliente'], dados['datadenascimento'])
                atualizar_cliente(dados['idcliente'],dados['protocolocliente'],dados['nomecliente'],dados['datadenascimento'],dados['senha'])
        lista = buscaeretorno('id',param)
        rotina = buscarrotinaid(lista[0][0])
        lista = lista[0]
        rotina = rotina[0]
        arquivos = rotina[4]
        localdaspastas2 = f'{localdaspastas}\\{arquivos}'
        pastas = listar_documentos(localdaspastas2)
        dic = {'idcliente':lista[0],'protocolocliente':lista[1],'nomecliente':lista[2],'cpfcliente':lista[3],'datadenascimento':lista[4],'senha':lista[5],'tipo':lista[6],'usuarioquecadastrou':lista[7],
            'idconsulta':rotina[0],'consultativa':rotina[2],'status':rotina[3],'dataultimamov':rotina[5],'pasta':rotina[4],'documentos':pastas}
        return render_template('inssverificador/consultaindividual.html', dados=dic)
        #return f"Você passou: {param}"
    return redirect(url_for('login'))

@six_bp.route('/returnlogs/<param>/<paramvolta>', methods=['POST', 'GET'])
def returnlogs(param,paramvolta):
    if 'nome' in session:
        lista = buscaeretorno('id',param)
        rotina = buscarrotinaid(lista[0][0])
        idedesejado = rotina[0][0]
        listaaretornar = obterlogs(idedesejado)
        return render_template('inssverificador/logs.html', logs=listaaretornar, paramvolta = paramvolta)
    return redirect(url_for('login'))
    
@six_bp.route('/returndocinss/<param1>/<param2>', methods=['POST','GET'])
def returndocinss(param1,param2):
    if 'nome' in session:
        arquivo = f'{localdaspastas}\\{param1}\\{param2}'
        return send_file(arquivo, as_attachment=True)
    return redirect(url_for('login'))

@six_bp.route('/painellistinssnomes')
def painellistinssnomes():
    if 'nome' in session:
        termo = request.args.get('q', '')  # pega o termo da query string
        conn = sqlite3.connect('config/insschecker.db')
        cursor = conn.cursor()
        cursor.execute("SELECT nome, id FROM clientes WHERE nome LIKE ? LIMIT 15", (f'%{termo}%',))
        resultados = [{'nome': row[0], 'id': row[1]} for row in cursor.fetchall()]
        conn.close()
        return jsonify(resultados)
    
@six_bp.route('/alterarstatusconsulta', methods=['POST'])
def alterarstatusconsulta():
    if 'nome' in session:
        data = request.get_json()
        idcliente = data.get("idcliente")
        print(idcliente)
        alternar_status(idcliente)
        return jsonify({"success": True, "idcliente": idcliente})
    return redirect(url_for('login'))
    
@six_bp.route('/exportartudoplanilhainss', methods=['GET'])
def exportartudoplanilhainss():
    if 'nome' in session:
        listafinal = []
        lista = buscarrotina(0)
        for a in lista:
            lista2 = buscaeretorno('id',a[1])
            listafinal.append(list(a)+list(lista2[0]))
            
        nomearquivo= f'{gerarpastanome()}.xlsx'
        current_directory = os.path.dirname(os.path.abspath(__file__))
        diretorio_pai = os.path.dirname(current_directory)
        diretorio_ate_diretorio = os.path.dirname(diretorio_pai)
        diretorio_absoluto = os.path.abspath(diretorio_ate_diretorio) 
        excelfile = os.path.join(diretorio_absoluto,f'servidordiaslima\\tempfiles\\temp\\{nomearquivo}')
        
        exportar_rotinas_para_excel(listafinal,nome_arquivo=excelfile)
        return send_file(excelfile, as_attachment=True)
    
    
    return redirect(url_for('login'))