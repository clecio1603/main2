import win32com.client # type: ignore
import os
import pythoncom
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup # type: ignore
import random
import openpyxl
from openpyxl import load_workbook
import xlwings as xw
import zipfile
from PyPDF2 import PdfMerger
import fitz  # PyMuPDF

########################COMEÇO DAS OPERAÇÕES###########################

def associarFICHAPROG2(data, valores_dict):
    mes, ano = data.split('/')
    if ano in valores_dict:
        mes_index = int(mes) - 1  # Índice baseado em 0
        if mes_index < len(valores_dict[ano]):
            return valores_dict[ano][mes_index]
    return None

def associarFICHAPROG(referencias_datas,valores_dict):
    resultado = []
    # Percorrendo a lista de referencias e datas
    for ref_data in referencias_datas:
        data = ref_data['data']
        valor = associarFICHAPROG2(data, valores_dict)
        if valor:
            novo_dict = {'referencia': ref_data['referencia'], 'valor': valor, 'data': data}
            resultado.append(novo_dict)
            
    return resultado

'''
b = {'nome': 'ANTONIO SODRE FILHO', '2018': ['2.705,32', '2.705,32', '2.705,32', '2.705,32', '2.741,27', '2.741,27', '2.777,70', '2.777,70', '2.813,18', '2.813,18', '2.860,75', '2.860,75']}

c = [{'referencia': '10-I-H', 'data': '01/2008'}, {'referencia': '10-I-H', 'data': '02/2008'}, {'referencia': '10-I-H', 'data': '03/2008'}, {'referencia': '10-I-H', 'data': '04/2008'}, {'referencia': '10-I-H', 'data': '05/2008'}, {'referencia': '10-I-H', 'data': '06/2008'}, {'referencia': '10-I-H', 'data': '07/2008'}, {'referencia': '10-I-H', 'data': '08/2008'}, {'referencia': '10-I-H', 'data': '09/2008'}, {'referencia': '10-I-H', 'data': '10/2008'}, {'referencia': '10-I-H', 'data': '11/2008'}, {'referencia': '10-I-H', 'data': '12/2008'}, {'referencia': '10-I-H', 'data': '01/2009'}, {'referencia': '10-I-I', 'data': '02/2009'}, {'referencia': '10-I-I', 'data': '03/2009'}, {'referencia': '10-I-I', 'data': '04/2009'}, {'referencia': '10-I-I', 'data': '05/2009'}, {'referencia': '10-I-I', 'data': '06/2009'}, {'referencia': '10-I-I', 'data': '07/2009'}, {'referencia': '10-I-I', 'data': '08/2009'}, {'referencia': '10-I-I', 'data': '09/2009'}, {'referencia': '10-I-I', 'data': '10/2009'}, {'referencia': '10-I-I', 'data': '11/2009'}, {'referencia': '10-I-I', 'data': '12/2009'}, {'referencia': '10-I-I', 'data': '01/2010'}, {'referencia': '10-I-I', 'data': '02/2010'}, {'referencia': '10-I-I', 'data': '03/2010'}, {'referencia': '10-I-I', 'data': '04/2010'}, {'referencia': '10-I-I', 'data': '05/2010'}, {'referencia': '10-I-I', 'data': '06/2010'}, {'referencia': '10-I-I', 'data': '07/2010'}, {'referencia': '10-I-I', 'data': '08/2010'}, {'referencia': '10-I-I', 'data': '09/2010'}, {'referencia': '10-I-I', 'data': '10/2010'}, {'referencia': '10-I-I', 'data': '11/2010'}, {'referencia': '10-I-I', 'data': '12/2010'}, {'referencia': '10-I-I', 'data': '01/2011'}, {'referencia': '10-II-K', 'data': '02/2011'}, {'referencia': '10-II-K', 'data': '03/2011'}, {'referencia': '10-II-K', 'data': '04/2011'}, {'referencia': '10-II-K', 'data': '05/2011'}, {'referencia': '10-II-K', 'data': '06/2011'}, {'referencia': '10-II-K', 'data': '07/2011'}, {'referencia': '10-II-K', 'data': '08/2011'}, {'referencia': '10-II-K', 'data': '09/2011'}, {'referencia': '10-II-K', 'data': '10/2011'}, {'referencia': '10-II-K', 'data': '11/2011'}, {'referencia': '10-II-K', 'data': '12/2011'}, {'referencia': '10-II-K', 'data': '01/2012'}, {'referencia': '10-III-K', 'data': '02/2012'}, {'referencia': '10-III-K', 'data': '03/2012'}, {'referencia': '10-III-K', 'data': '04/2012'}, {'referencia': '10-III-K', 'data': '05/2012'}, {'referencia': '10-III-K', 'data': '06/2012'}, {'referencia': '10-III-K', 'data': '07/2012'}, {'referencia': '10-III-K', 'data': '08/2012'}, 
{'referencia': '10-III-K', 'data': '09/2012'}, {'referencia': '10-III-K', 'data': '10/2012'}, {'referencia': '10-III-K', 'data': '11/2012'}, {'referencia': '10-III-K', 'data': '12/2012'}, {'referencia': '10-III-K', 'data': '01/2013'}, {'referencia': '11-III-L', 'data': '02/2013'}, {'referencia': '11-III-L', 'data': '03/2013'}, {'referencia': '11-III-L', 'data': '04/2013'}, {'referencia': '11-III-L', 'data': '05/2013'}, {'referencia': '11-III-L', 'data': '06/2013'}, {'referencia': '11-III-L', 'data': '07/2013'}, {'referencia': '11-III-L', 'data': '08/2013'}, {'referencia': '11-III-L', 'data': '09/2013'}, {'referencia': '11-III-L', 'data': '10/2013'}, {'referencia': '11-III-L', 'data': '11/2013'}, {'referencia': '11-III-L', 'data': '12/2013'}, {'referencia': '11-III-L', 'data': '01/2014'}, {'referencia': '11-III-L', 'data': '02/2014'}, {'referencia': '11-III-L', 'data': '03/2014'}, {'referencia': '11-III-L', 'data': '04/2014'}, {'referencia': '11-III-L', 'data': '05/2014'}, {'referencia': '11-III-L', 'data': '06/2014'}, {'referencia': '11-III-L', 'data': '07/2014'}, {'referencia': '11-III-L', 'data': '08/2014'}, {'referencia': '11-III-L', 'data': '09/2014'}, {'referencia': '11-III-L', 'data': '10/2014'}, {'referencia': '11-III-L', 'data': '11/2014'}, {'referencia': '11-III-L', 'data': '12/2014'}, {'referencia': '11-III-L', 'data': '01/2015'}, {'referencia': '11-IV-L', 'data': '02/2015'}, {'referencia': '11-IV-L', 'data': '03/2015'}, {'referencia': '11-IV-L', 'data': '04/2015'}, {'referencia': '11-IV-L', 'data': '05/2015'}, {'referencia': '11-IV-L', 'data': '06/2015'}, {'referencia': '11-IV-L', 'data': '07/2015'}, {'referencia': '11-IV-L', 'data': '08/2015'}, {'referencia': '11-IV-L', 'data': '09/2015'}, {'referencia': '11-IV-L', 'data': '10/2015'}, {'referencia': '11-IV-L', 'data': '11/2015'}, {'referencia': '11-IV-L', 'data': '12/2015'}, {'referencia': '11-IV-L', 'data': '01/2016'}, {'referencia': '11-IV-L', 'data': '02/2016'}, {'referencia': '11-IV-L', 'data': '03/2016'}, {'referencia': '11-IV-L', 'data': '04/2016'}, {'referencia': '11-IV-L', 'data': '05/2016'}, {'referencia': '11-IV-L', 'data': '06/2016'}, {'referencia': '11-IV-L', 'data': '07/2016'}, {'referencia': '11-IV-L', 'data': '08/2016'}, {'referencia': '11-IV-L', 'data': '09/2016'}, {'referencia': '11-IV-L', 'data': '10/2016'}, {'referencia': '11-IV-L', 'data': '11/2016'}, {'referencia': '11-IV-L', 'data': '12/2016'}, {'referencia': '11-IV-L', 'data': '01/2017'}, {'referencia': '11-V-K', 'data': '02/2017'}, {'referencia': '11-V-K', 'data': '03/2017'}, {'referencia': '11-V-K', 'data': '04/2017'}, {'referencia': '11-V-K', 'data': '05/2017'}, {'referencia': '11-V-K', 'data': '06/2017'}, {'referencia': '11-V-K', 'data': '07/2017'}, {'referencia': '11-V-K', 'data': '08/2017'}, {'referencia': '11-V-K', 'data': '09/2017'}, {'referencia': '11-V-K', 'data': '10/2017'}, {'referencia': '11-V-K', 'data': '11/2017'}, {'referencia': '11-V-K', 'data': '12/2017'}, {'referencia': '11-V-K', 'data': '01/2018'}, {'referencia': '11-V-K', 'data': '02/2018'}, {'referencia': '11-V-K', 'data': '03/2018'}, {'referencia': '11-V-K', 'data': '04/2018'}, {'referencia': '11-V-K', 'data': '05/2018'}, {'referencia': '11-V-K', 'data': '06/2018'}, {'referencia': '11-V-K', 'data': '07/2018'}, {'referencia': '11-V-K', 'data': '08/2018'}, {'referencia': '11-V-K', 'data': '09/2018'}, {'referencia': '11-V-K', 'data': '10/2018'}, {'referencia': '11-V-K', 'data': '11/2018'}, {'referencia': '11-V-K', 'data': '12/2018'}, {'referencia': '11-V-K', 'data': '01/2019'}, {'referencia': '6-IX-K', 'data': '02/2019'}, {'referencia': '6-IX-K', 'data': '02/2019'}, {'referencia': '6-IX-K', 'data': '03/2019'}, {'referencia': '6-IX-K', 'data': '04/2019'}, {'referencia': '6-IX-K', 'data': '05/2019'}, {'referencia': '6-IX-K', 'data': '06/2019'}, {'referencia': '6-IX-K', 'data': '07/2019'}, {'referencia': '6-IX-K', 'data': '08/2019'}, {'referencia': '6-IX-K', 'data': '09/2019'}, {'referencia': '6-IX-K', 'data': '10/2019'}, {'referencia': '6-IX-K', 'data': '11/2019'}, {'referencia': '6-IX-K', 'data': '12/2019'}, {'referencia': '6-IX-K', 'data': '01/2020'}, {'referencia': '6-IX-K', 'data': '02/2020'}, {'referencia': '6-IX-K', 'data': '03/2020'}, {'referencia': '6-IX-K', 'data': '04/2020'}, {'referencia': '6-IX-K', 'data': '05/2020'}, {'referencia': '6-IX-K', 'data': '06/2020'}, {'referencia': '6-IX-K', 'data': '07/2020'}, {'referencia': '6-IX-K', 'data': '08/2020'}, {'referencia': '6-IX-K', 'data': '09/2020'}, {'referencia': '6-IX-K', 'data': '10/2020'}, {'referencia': '6-IX-K', 'data': '11/2020'}, {'referencia': '6-IX-K', 'data': '12/2020'}, {'referencia': '6-IX-K', 'data': '01/2021'}, {'referencia': '6-IX-L', 'data': '02/2021'}]

a = associarFICHAPROG(c,b)
print(a)
'''

class exceltopdf:
    def __init__(self, planilhadir, exportdir):
        # Inicializa a COM
        win32com.client.gencache.Rebuild()
        pythoncom.CoInitialize()
            
        self.o = win32com.client.Dispatch("Excel.Application")
        self.o.AskToUpdateLinks = False
        self.o.AlertBeforeOverwriting = False
        
        # Abre a planilha e seleciona a planilha "Plan2"
        wb = self.o.Workbooks.Open(planilhadir)
        sheet = wb.Sheets("Plan2")
        sheet.Select()
        
        # Exporta a planilha como PDF
        wb.ActiveSheet.ExportAsFixedFormat(0, exportdir)
        
        # Fecha o workbook sem salvar alterações
        wb.Close(SaveChanges=False)
        
        self.o.Quit()
        
        # Libera a COM
        pythoncom.CoUninitialize()
            
def usertest():
    planilhadir = r'C:\Users\ian\Downloads\88cff5b3a3.xlsx'
    exportdir = r"C:\Users\ian\Downloads\test.pdf"
    exceltopdf(planilhadir,exportdir)
    
def searchphoto(nome):
    git = os.getcwd()
    git_ = git.replace('\\','/')
    x = f'static/profilepic/{nome}.png'
    dirabsoluto = f'{git_}/{x}'
    print(dirabsoluto)
    if os.path.isfile(dirabsoluto):
        print('found')
        imageuserset = f'profilepic/{nome}.png' 
        return imageuserset
    else:
        print('not found')
        imageuserset = 'imgdoc/585e4bf3cb11b227491c339a.png'
        print(imageuserset)
        return 'imgdoc/585e4bf3cb11b227491c339a.png'
def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def gerar_intersecao_datas(data_inicial, data_final):
    # Converter as datas de string para objetos datetime
    inicio = datetime.strptime(data_inicial, "%m/%Y")
    fim = datetime.strptime(data_final, "%m/%Y")

    # Verificar se a data inicial é maior que a final
    if inicio > fim:
        raise ValueError("A data inicial deve ser anterior ou igual à data final.")

    # Lista para armazenar a interseção
    lista_datas = []

    # Iterar pelos meses entre a data inicial e a final
    while inicio <= fim:
        lista_datas.append(inicio.strftime("%m/%Y"))
        # Adicionar um mês à data atual
        inicio += timedelta(days=32)
        # Definir o dia para o primeiro dia do mês
        inicio = inicio.replace(day=1)

    return lista_datas
def usertestx():
    data_inicial = "02/2020"
    data_final = "02/2024"
    intersecao = gerar_intersecao_datas(data_inicial, data_final)
    print(intersecao)
#usertestx()

def versiculo():
# URL da página que você deseja acessar
    url = "https://www.bibliaon.com/versiculo_do_dia/"

    # Faz a requisição HTTP para obter o conteúdo da página
    response = requests.get(url)

    # Verifica se a requisição foi bem-sucedida
    if response.status_code == 200:
        # Analisa o conteúdo HTML da página
        try:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Encontra todos os <div> com a classe 'v_dia'
            divs_v_dia = soup.find_all('div', class_='v_dia')
            
            # Itera sobre as divs encontradas e busca o <p> com a classe 'destaque'
            for div in divs_v_dia:
                p_destaque = div.find('p', class_='destaque')
                
                # Verifica se o <p> foi encontrado e imprime o texto
                if p_destaque:
                    return p_destaque.text.strip()
        except:
            return 'erro de consulta'
    else:
        return '*erro de consulta*'

def last_atualizacao_indice():

    # Obtém o diretório atual
    diretorio_atual = os.getcwd()

    # Entra na pasta 'config' no diretório pai
    caminho_config = os.path.join(diretorio_atual, 'config')

    # Caminho completo para o arquivo 'infos.txt'
    caminho_infos = os.path.join(caminho_config, 'infos.txt')

    # Verifica se o arquivo existe antes de tentar lê-lo
    if os.path.exists(caminho_infos):
        # Lê o conteúdo do arquivo
        with open(caminho_infos, 'r') as arquivo:
            conteudo = arquivo.read()
    
        texto =  'O arquivo infos.txt não foi encontrado.'
        
        cont = 0
        for a in conteudo.split('\n'):

            if a == '<last_atualizacaoindice_update>':
                texto = conteudo.split('\n')[cont+1]
            cont = cont + 1 
            
    return texto

def atualizar_last_atualizacao_indice(day):

    novaslinhas = []
    # Obtém o diretório atual
    diretorio_atual = os.getcwd()

    # Entra na pasta 'config' no diretório pai
    caminho_config = os.path.join(diretorio_atual, 'config')

    # Caminho completo para o arquivo 'infos.txt'
    caminho_infos = os.path.join(caminho_config, 'infos.txt')

    # Verifica se o arquivo existe antes de tentar lê-lo
    if os.path.exists(caminho_infos):
        # Lê o conteúdo do arquivo
        with open(caminho_infos, 'r') as arquivo:
            conteudo = arquivo.read()

        cont = 0
        for a in conteudo.split('\n'):
            if cont == 1:
                novaslinhas.append(day)
                cont = 0
            elif a == '<last_atualizacaoindice_update>':
                cont = 1
                novaslinhas.append(a)
            elif cont == 0:
                novaslinhas.append(a)
            
    with open(caminho_infos, 'w') as arquivo:
        for c in novaslinhas:
            arquivo.writelines(f'{c}\n')
            
def tolkien(nome,cpf):
    
    nomep = nome.split(' ')
    
    if len(nomep) > 1:
        a = f'{nomep[0][0].upper()}{nomep[1][0].upper()}'
    else:
        a = f'{nome[0].upper()}{nome[1].upper()}'
        
    b = cpf[:3]
    
    num = '1-2-3-4-5-6-7-8-9'.split('-')

    
    c = ''
    for per in range(0,4):
        c = f'{c}{random.choice(num)}'
    
    dicionario = 'Q-W-E-R-T-Y-U-I-O-P-A-S-D-F-G-H-J-K-L-Z-X-C-V-B-N-M'.split('-')
    
    d = random.choice(dicionario)
    
    return f'{a}-{b}-{c}-{d}'

def procurarvalorcelula(caminho,lista, **kwargs):
    
    caminho_arquivo = caminho

    with xw.App(visible=False) as app:
        wb = app.books.open(caminho_arquivo)
        
        # Forçar o recálculo de todas as fórmulas
        wb.app.api.CalculateFull()
        
        # Salvar o arquivo
        wb.save()
        
        # Fechar o arquivo
        wb.close()
    
    dics = []
    # Carregar o arquivo Excel
    
    sheetf = kwargs.get('database', None) #SHEET MODIFICADA INTENCIONALMENTE
    
    planilha = load_workbook(caminho_arquivo, data_only=True)

    # Selecionar a planilha ativa (ou usar planilha específica)
    
    if sheetf != None:
        aba = planilha[sheetf]
    else:
        aba = planilha.active  # ou planilha['Nome_da_aba']

    # Ler o valor da célula P249
    for bc in lista:
        valor_celula = aba[bc].value
        dics.append({'celula':bc,'valor':valor_celula})
    
    return dics

def combinar_pdfs(diretorios, nome_saida, **kwargs):
    """
    Combina todos os PDFs encontrados nos diretórios fornecidos em um único arquivo,
    ordenados por data de modificação.

    Args:
        diretorios (list): Uma lista de strings representando os caminhos dos diretórios.
        nome_saida (str): O nome do arquivo de saída.
        kwargs:
            lasttofirst (bool): Se True, move o PDF mais recente para o início da lista.
    """
    # Cria um novo documento PDF
    pdf_saida = fitz.open()

    # Lista para armazenar os arquivos PDF com suas respectivas datas de modificação
    pdfs_com_datas = []

    # Busca todos os PDFs nos diretórios fornecidos
    for diretorio in diretorios:
        for root, dirs, files in os.walk(diretorio):
            for file in files:
                if file.endswith('.pdf'):
                    pdf_path = os.path.join(root, file)
                    # Obtém a data de modificação do arquivo
                    data_modificacao = datetime.fromtimestamp(os.path.getmtime(pdf_path))
                    pdfs_com_datas.append((pdf_path, data_modificacao))

    # Ordena a lista de PDFs pela data de modificação (do mais antigo para o mais recente)
    pdfs_com_datas.sort(key=lambda x: x[1])

    # Move o último PDF para o primeiro lugar, se especificado
    if kwargs.get('lasttofirst'):
        if pdfs_com_datas:  # Garante que a lista não está vazia
            ultimo_pdf = pdfs_com_datas.pop(-1)  # Remove o último PDF
            pdfs_com_datas.insert(0, ultimo_pdf)  # Insere no início da lista


    # Itera sobre os arquivos PDF e os adiciona ao PDF de saída
    for pdf_path, _ in pdfs_com_datas:
        try:
            with fitz.open(pdf_path) as pdf:
                pdf_saida.insert_pdf(pdf)
        except Exception as e:
            print(f"Erro ao adicionar {pdf_path}: {e}")

    # Salva o arquivo PDF final
    try:
        pdf_saida.save(nome_saida)
        pdf_saida.close()
        print(f"PDFs combinados com sucesso em ordem cronológica em {nome_saida}")
    except Exception as e:
        print(f"Erro ao salvar o arquivo de saída: {e}")
def compactar_arquivos(arquivos, nome_arquivo_zip, novos_nomes=None):
    # arquivos = ['caminho/do/arquivo1.txt', 'caminho/do/arquivo2.pdf']  # Lista de arquivos originais
    # novos_nomes = ['arquivo1_renomeado.txt', 'arquivo2_renomeado.pdf']  # Lista de novos nomes para os arquivos (opcional)
    # nome_arquivo_zip = 'arquivos_compactados.zip'  # Nome do arquivo ZIP a ser criado (opcional)
    
    # Cria o arquivo ZIP 
    with zipfile.ZipFile(nome_arquivo_zip, 'w') as arquivo_zip:
        for i, arquivo in enumerate(arquivos):
            # Se novos_nomes não foi fornecido, usa o nome original do arquivo
            if novos_nomes and i < len(novos_nomes):
                novo_nome = f'{novos_nomes[i]}.pdf'
            else:
                novo_nome = os.path.basename(arquivo)  # Usa o nome original do arquivo

            # Adiciona o arquivo ao ZIP com o novo nome
            arquivo_zip.write(arquivo, arcname=novo_nome)

def inserir_dados_em_planilha(dados,localparasalvar):
    # Cria uma nova planilha
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Dados Financeiros"
    
    # Insere o nome
    sheet.cell(row=1, column=1, value="Nome")
    sheet.cell(row=1, column=2, value=dados['nome'])
    
    # Remove o nome dos dados para inserir os anos e valores
    dados.pop('nome')
    
    # Inicializa as colunas
    sheet.cell(row=2, column=1, value="Ano")
    sheet.cell(row=2, column=2, value="Mês")
    sheet.cell(row=2, column=3, value="Valor")

    row = 3  # Começar na linha 3, pois a linha 1 e 2 são o cabeçalho

    # Insere os anos e valores mês a mês
    for ano, valores in dados.items():
        for mes, valor in enumerate(valores, start=1):
            sheet.cell(row=row, column=1, value=ano)  # Insere o ano
            sheet.cell(row=row, column=2, value=mes)  # Insere o mês (1 a 12 ou 13)
            sheet.cell(row=row, column=3, value=valor)  # Insere o valor correspondente
            row += 1

    # Salva a planilha
    workbook.save(localparasalvar)
    
def entremesessqlite(inicio,fim):
        b = inicio
        c = fim

        meses = 'JANEIRO FEVEREIRO MARÇO ABRIL MAIO JUNHO JULHO AGOSTO SETEMBRO OUTUBRO NOVEMBRO DEZEMBRO'.split(' ')
        anos = []
        ano1 = b.split('/')[1]
        ano2 = c.split('/')[1]

        mes1 = b.split('/')[0]
        mes2 = c.split('/')[0]

        print(mes1,mes2)

        for c in range(int(ano1),int(ano2)+1):
            anos.append(c)

        first = anos[0]
        last = anos[-1]
        resultado = []

        if b != c:
            #ano 1
            hetch = True #condição de quebra de ano
            
            for a in anos:
                
                if b == c: #verifica se o mes ano não é igual
                    resultado = [inicio]
                    break
                
                #condição de quebrar ano
                elif hetch == False:
                    break
                
                #ano inicial
                elif a == first:
                    ver = False
                    for aa in meses:
                        if aa == mes1:
                            ver = True
                            resultado.append(f'{aa}/{a}')
                        elif ver == True:
                            resultado.append(f'{aa}/{a}')
                            
                            if str(a) == str(ano2):
                                if aa == mes2:
                                    hetch = False
                                    print('quebra')
                                    break
                            
                #ano final
                elif a == last:
                    for aa in meses:
                        if aa == mes2:
                            resultado.append(f'{aa}/{a}')
                            break 
                        else:
                            resultado.append(f'{aa}/{a}')

                #ano intermediário
                else:
                    for aa in meses:
                        resultado.append(f'{aa}/{a}')
        
        return resultado