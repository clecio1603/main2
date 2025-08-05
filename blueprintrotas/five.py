from flask import Blueprint, send_file, send_from_directory, current_app, session, redirect, url_for, render_template, request, render_template_string, jsonify # type: ignore
import sys
import os
from flask_cors import CORS  # Importa o CORS
import sqlite3
from datetime import datetime, timedelta

def consultar_por_nome(nome_busca):
    # Conectando ao banco SQLite
    conn = sqlite3.connect('config/meu_banco.db')
    cursor = conn.cursor()

    try:
        # Executando a consulta com filtro
        cursor.execute("SELECT * FROM clientes WHERE nome = ?", (nome_busca,))
        resultados = cursor.fetchall()

        # Exibindo os resultados
        if resultados:
            for linha in resultados:
                chave, nome, datainicial, datafim = linha
                print(f"Chave: {chave}, Nome: {nome}, Data Inicial: {datainicial}, Data Fim: {datafim}")
                return f"Chave: {chave}, Nome: {nome}, Data Inicial: {datainicial}, Data Fim: {datafim}"
        else:
            print(f"Nenhum registro encontrado com o nome '{nome_busca}'.")
    except sqlite3.Error as e:
        print(f"Erro ao consultar dados: {e}")
    finally:
        conn.close()
        
def consultar_por_chave(chavepes):
    # Conectando ao banco SQLite
    conn = sqlite3.connect('config/meu_banco.db')
    cursor = conn.cursor()

    try:
        # Executando a consulta com filtro
        cursor.execute("SELECT * FROM clientes WHERE chave = ?", (chavepes,))
        resultados = cursor.fetchall()

        # Exibindo os resultados
        if resultados:
            for linha in resultados:
                chave, nome, datainicial, datafim = linha
                print(f"Chave: {chave}, Nome: {nome}, Data Inicial: {datainicial}, Data Fim: {datafim}")
                return datafim
        else:
            return False
    except sqlite3.Error as e:
        print(f"Erro ao consultar dados: {e}")
    finally:
        conn.close()
        
def inserir_dados_no_banco(chave, nome, datainicial, datafim):
    # Definindo o SQL para inserir dados
    sql = """
    INSERT INTO clientes (chave, nome, datainicial, datafim)
    VALUES (?, ?, ?, ?);
    """
    
    # Conectando ao banco SQLite
    conn = sqlite3.connect('config/meu_banco.db')
    cursor = conn.cursor()

    try:
        # Executando o SQL para inserir os dados
        cursor.execute(sql, (chave, nome, datainicial, datafim))
        conn.commit()  # Confirmando a transação
        print("Dados inseridos com sucesso!")
    except sqlite3.Error as e:
        print(f"Erro ao inserir dados: {e}")
    finally:
        # Fechando a conexão com o banco
        conn.close()

def inserir_dados_no_banco2(chave, nome, tipodeservidor, estado, municipio,telefone,email):
    try:
        conn = sqlite3.connect('config/meu_banco.db')
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO registros (chave, nome, tipodeservidor, estado, municipio, telefone, email)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (chave, nome, tipodeservidor, estado, municipio,telefone,email))

        conn.commit()
        print("Registro inserido com sucesso!")
    except sqlite3.Error as e:
        print("Erro ao inserir:", e)
    finally:
        conn.close()

def criar_tabela_no_banco(db_nome):
    # Definindo o conteúdo SQL para criar a tabela
    sql = """
    CREATE TABLE IF NOT EXISTS clientes (
        chave TEXT PRIMARY KEY,
        nome TEXT NOT NULL,
        datainicial DATE,
        datafim DATE
    );
    """
    sql2 = """
    CREATE TABLE IF NOT EXISTS registros (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telefone TEXT NOT NULL,
        email TEXT NOT NULL,
        chave TEXT NOT NULL,
        nome TEXT NOT NULL,
        tipodeservidor TEXT NOT NULL,
        estado TEXT NOT NULL,
        municipio TEXT NOT NULL
    );
    """
    
    # Conectando ao banco SQLite (se o banco não existir, ele será criado)
    conn = sqlite3.connect(db_nome)
    cursor = conn.cursor()

    try:
        # Executando o SQL para criar a tabela
        cursor.execute(sql)
        cursor.execute(sql2)
        conn.commit()  # Confirmando a transação
        print("Tabela criada ou já existe!")
    except sqlite3.Error as e:
        print(f"Erro ao executar SQL: {e}")
    finally:
        # Fechando a conexão com o banco
        conn.close()
        
criar_tabela_no_banco('config/meu_banco.db')
        
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'supportpython')))

five_bp = Blueprint('five', __name__)
CORS(five_bp)  # Habilita o CORS para todo o aplicativo

senhas = ['senhajjj']

@five_bp.route('/clienteexterno', methods=['POST'])
def clienteexterno():
    # Pega os dados do formulário
    phone = False
    email = False
    nome = False
    agree = False
    chavekey = False
    tipodeservidor = False
    estado = False
    municipio = False
    for key, value in request.form.items():
        print(f"{key}: {value}")
        if 'email' in key:
            email = value
        if 'nomedapessoa' in key:
            nome = value
        if 'phone' in key:
            phone = value
        if 'chavekey' in key:
            chavekey = value
        if 'agree' in key:
            if str(value) == 'on':
                agree = 'on'
        if 'estado' in key:
            estado = value
        if 'municipio' in key:
            municipio = value
        if 'tipo-servidor' in key:
            tipodeservidor = value
                
    # Verifica se os dados são válidos (isso pode ser feito de diversas maneiras)
    if chavekey and phone and email and nome and agree and estado and municipio:
        # Retorna true se os dados forem válidos
        print(phone,email,nome,agree)
        consulta = consultar_por_chave(chavekey)
        if consulta == False:
            return jsonify(False)
        
        print(consulta)
        data_alvo = datetime.strptime(str(consulta), "%Y-%m-%d").date()
        # Pega a data de hoje
        hoje = datetime.today().date()
        # Verifica se hoje é mais velho (anterior) que a data alvo
        if hoje > data_alvo:
            print("Hoje é mais velho que a data alvo.")
            return jsonify(False)
        else:
            inserir_dados_no_banco2(chavekey,nome,tipodeservidor,estado,municipio,phone,email)
            print("Hoje é igual ou mais novo que a data alvo.")
            return jsonify(True)
        
    else:
        print('deu erro')
        
        # Caso contrário, retorna false
        return jsonify(False)

@five_bp.route('/consultarclienteexterno', methods=['POST'])
def consultarclienteexterno():
    # Pega os dados do formulário
    dic = {}
    for key, value in request.form.items():
        dic.update({f"{key}":f"{value}"})
    print(dic)
    if dic['senha'] in senhas:
        gn = consultar_por_nome(dic['nome'])
        return jsonify(gn)
    else:
        return jsonify(False)

@five_bp.route('/cadastrarclienteexterno', methods=['POST'])
def cadastrarclienteexterno():
    dic = {}
    # Pega os dados do formulário
    for key, value in request.form.items():
        dic.update({f"{key}":f"{value}"})
    print(dic)
    
    if dic['senha'] in senhas:
        if dic ['colaborador'] and dic['chave'] and dic['senha'] :
            # Data de hoje
            hoje = datetime.today()
            # Data 30 dias depois
            data_30_dias = hoje + timedelta(days=30)
            # Convertendo para o formato yyyy-mm-dd
            hoje_formatada = hoje.strftime('%Y-%m-%d')
            data_30_dias_formatada = data_30_dias.strftime('%Y-%m-%d')
            inserir_dados_no_banco(dic['chave'], dic['colaborador'], hoje_formatada, data_30_dias_formatada)
            return jsonify(f'Cadastrado com sucesso! {hoje_formatada} / {data_30_dias_formatada}')
    else:
        return jsonify('Senha incorreta')

@five_bp.route('/clienteexternocalculo', methods=['GET','POST'])
def clienteexternocalculo():
    return render_template('acessoexterno/sitecalculo/index.html')

@five_bp.route('/clienteexternocadastro', methods=['GET','POST'])
def clienteexternocadastro():
    return render_template('acessoexterno/sitecadastrastro/index.html')

@five_bp.route('/clienteexternobetacalculo', methods=['GET','POST'])
def clienteexternobetacalculo():
    return render_template('acessoexterno/betacalculo/index.html')