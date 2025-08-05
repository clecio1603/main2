from openpyxl import load_workbook
import sqlite3
from datetime import datetime, timedelta
import random
import string

def inserir_dados_no_banco(chave, nome, datainicial, datafim):
    # Definindo o SQL para inserir dados
    sql = """
    INSERT INTO clientes (chave, nome, datainicial, datafim)
    VALUES (?, ?, ?, ?);
    """
    
    # Conectando ao banco SQLite
    conn = sqlite3.connect('meu_banco.db')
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
        
# Caminho do arquivo Excel
arquivo = 'sales_gaunwi_1748525522760.xlsx'

# Carregar a planilha
workbook = load_workbook(arquivo)

# Selecionar a aba ativa (ou pode usar workbook['NomeDaAba'])
aba = workbook.active

activies = []
# Ler todas as linhas
for linha in aba.iter_rows(values_only=True):
    cpf = linha[5]
    nome = linha[3].split(' ')
    try:    
        senha = f'{nome[0][0].lower()}{nome[1][0].lower()}{cpf[:4]}@'
    except:
        continue
    print(linha[3],linha[5],senha)
    activies.append([linha[3],linha[5],senha])

hoje = datetime.today()
# Data 30 dias depois
data_30_dias = hoje + timedelta(days=30)
# Convertendo para o formato yyyy-mm-dd
hoje_formatada = hoje.strftime('%Y-%m-%d')
data_30_dias_formatada = data_30_dias.strftime('%Y-%m-%d')
for a in activies:
    print(a[2],a[0])
    inserir_dados_no_banco(a[2],a[0], hoje_formatada, data_30_dias_formatada)
