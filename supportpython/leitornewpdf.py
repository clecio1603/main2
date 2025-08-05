import pdfplumber
# Função para extrair o texto e as tabelas de um intervalo de páginas de um PDF
from datetime import datetime
from dateutil.relativedelta import relativedelta  # para lidar com a adição de meses
import os
import re
import fitz  # PyMuPDF
import time
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import StaleElementReferenceException, NoSuchElementException, ElementNotInteractableException,TimeoutException,ElementClickInterceptedException
import pyautogui


def verificar_data_maior(a, b):
    """
    Verifica se a data 'b' é maior que a data 'a'.

    Args:
        a (str): Data no formato 'mm/aaaa'.
        b (str): Data no formato 'mm/aaaa'.

    Returns:
        bool: True se 'b' for maior que 'a', caso contrário, False.
    """
    formato = '%m/%Y'  # Define o formato mês/ano
    data_a = datetime.strptime(a, formato)
    data_b = datetime.strptime(b, formato)

    return data_b > data_a

        

def adicionar_mes(data_str):
    # Converte a string para um objeto datetime
    data = datetime.strptime(data_str, '%m/%Y')
    # Adiciona um mês
    nova_data = data + relativedelta(months=1)
    # Retorna a data no formato 'mm/yyyy'
    return nova_data.strftime('%m/%Y')

class leitorcalculodemais:
    def __init__(self,diretorio,paginai,paginaf,datausuario,quitadoemfolha):
        self.diretoriopdf = diretorio
        self.paginai = paginai
        self.paginaf = paginaf
        self.datausuario = datausuario
        
        if quitadoemfolha == True:
            self.quitadoemfolha = True
        else:
            self.quitadoemfolha = False
            
        self.conteudo = []
        self.linhas = []
        
        self.descricao = ''
        self.dicionario = []
        self.final = {}
        
        self.checado = False
        self.implemento = ''
    def eh_fracao(self,texto):
        padrao = r"^\d+/\d+$"
        return bool(re.match(padrao, texto))
    
    def juntar_lista(self, lista):
        partes = []
        temp = []

        for i, item in enumerate(lista):
            if re.search(r'\d', item):  # Verifica se o item contém números
                if temp:
                    # Verifica se há um caso específico como "13 Sal." ou "13o"
                    if (i + 1 < len(lista) and re.match(r'[A-Za-z]+', lista[i + 1])) or re.match(r'\d+[oO]$', item):
                        temp.append(item)  # Mantém o número na mesma string
                    else:
                        partes.append(" ".join(temp))
                        temp = [item]
                else:
                    temp.append(item)
            else:
                temp.append(item)

        if temp:
            partes.append(" ".join(temp))  # Adiciona o último agrupamento

        return partes
    def pode_ser_int(self,valor: str) -> bool:
        try:
            int(valor)
            return True
        except ValueError:
            return False
        
    def atualizar_lista(self,valor_padrao):
        for d in self.dicionario[:]:  # faz uma cópia da lista original
            if 'datapagamento' not in d:
                d['datapagamento'] = valor_padrao
            try:
                d['datacorrecao'] = adicionar_mes(d['datapagamento'])
            except ValueError:
                pass
                #self.dicionario.remove(d)  # remove o dicionário com erro
                
    def comecar(self):
        self.extrair_texto_pdf() #extrai o conteúdo do pdf e guarda em self.conteudo
        self.extrairlinhas()
        self.filtrardicionario()
        
        print(self.final)
        
    def extrairlinhas(self):
        for a in self.conteudo:
            
            #pegar cálculo
            for linha in a.split('\n'):
                #print(linha)
                #verificar se tem descricao
                if 'Descrição.:' in linha:
                    self.descricao = linha.split('Vantagens')[0]
                    self.descricao = self.descricao.replace('Descrição.:','').lstrip()
                    self.checado = False #verifica se está suspenso o pagamento, para então adotar outro meio
                if "Suspenso" in a:
                    
                    self.checado = True #verifica se está suspenso o pagamento, para então adotar outro meio// está suspenso
                    pass
                    
                if 'Implemento em Folha:' in a:
                    bc = a.split('Implemento em Folha:')[-1]
                    self.implemento = bc.lstrip()
                    #print('implemento:',self.implemento)
                if 'Sub Judice' in a:
                    self.checado = True
                 
                       
                #pegar cálculo
                if self.pode_ser_int(linha.split(' ')[0]) == True and '/' not in linha.split(' ')[-1]:
                    
                    linhasplit = linha.split(' ')
                    linhasplit = linhasplit[1:]
                    linhasplit = self.juntar_lista(linhasplit)
                    
                    print(linhasplit)
                    
                    parcela = '1/1'
                    
                    if linhasplit == []:
                        print('Linha vazia')
                        continue
                    
                    #datapagamento = linhasplit[-7]
                    #datacorrecao = linhasplit[-7]

                    if len(linhasplit) < 6:
                        print('erro')
                        continue
                    
                    if '-' in linhasplit[2]:
                        continue
                    
                    datadedireito = linhasplit[1]    
                    if self.quitadoemfolha == True:
                        valorparcela = linhasplit[5].replace('.','').replace(',','.')
                        valortotal = linhasplit[5].replace('.','').replace(',','.')
                    else:
                        valorparcela = linhasplit[2].replace('.','').replace(',','.')
                        valortotal = linhasplit[2].replace('.','').replace(',','.')
                    tipo = linhasplit[0]
                    
                    #print(parcela,datadedireito,datapagamento,datacorrecao,valorparcela,valortotal,self.descricao,self.datausuario)
                    #print(self.descricao)

                    self.dicionario.append({'tipo':tipo,'valorparcela':valorparcela,'parcela':parcela,'datadedireito':datadedireito,'valortotal':valortotal,'datausuario':self.datausuario,'descricao':self.descricao})
                    #'datapagamento':datapagamento,'datacorrecao':datacorrecao,
                    #valorparcela / parcela / datadedireito / valortotal / datapagamento / datacorrecao / datausuario / descricao
                                            
                    if self.checado == True:   
                        datapagamento = self.implemento
                        self.atualizar_lista(datapagamento)
                    
                
                elif self.eh_fracao(linha.split(' ')[-1]) == True:
                    if 'Implemento em Folha' in linha:
                        pass
                    #aqui vemos as datas de direito
                    
                    else:
                        
                        linhasplit = linha.split(' ')
                        print('linha',linhasplit)
                        try:
                            datapagamento = linhasplit[-7]
                        except:
                            continue
                        if 'GERAL' in datapagamento: #está ocasionando da data de pagamento ser a string "GERAL", então vamos criar uma condição excludente
                            continue
                        self.atualizar_lista(datapagamento)
                        
    def filtrardicionario(self):

        # Iterando pela lista
        for item in self.dicionario:
            descricao = item["descricao"]
            
            # Se a descrição já estiver no dicionário, adiciona o item à lista
            if descricao in self.final:
                self.final[descricao].append(item)
            else:
                # Caso contrário, cria uma nova lista para essa descrição
                self.final[descricao] = [item]        
                
    def extrair_texto_pdf(self):
        self.conteudo = []  # Garante que a lista esteja limpa antes de adicionar conteúdo

        with pdfplumber.open(self.diretoriopdf) as pdf:
            for i in range(self.paginai - 1, self.paginaf):  # As páginas começam em 0
                
                texto_pagina = pdf.pages[i].extract_text(x_tolerance=2, y_tolerance=2)
                #print(f'PÁGINA {i} \n\n\n')
                #print(f'Texto na página:',texto_pagina)
                if texto_pagina:  # Evita adicionar páginas vazias
                    linhas = texto_pagina.split("\n")  # Garante que as linhas sejam preservadas
                    self.conteudo.extend(linhas)  # Adiciona cada linha individualmente

#_____________________________________LEITOR DE CONTRA-CHEQUE___________________________________________
class leitorcontracheque:
    def __init__(self,caminho,paginai,paginaf,datausuario):
        self.final = {}
        self.datausuario = datausuario
        self.caminho = caminho
        self.conteudo = []
        self.pagina = None
        self.paginai = int(paginai)
        self.paginaf = int(paginaf)
        
        #informações
        self.competencia = None
        self.tabelas = []
    def começar(self):
        for paginaatual in range(self.paginai-1,self.paginaf):
            self.pagina = paginaatual
            self.extrair_texto_pdf() #self.texto
            self.extrair_tabelas_pdf() #self.tabelas
            self.extrairinfostexto() # self.competencia, self.nome
            
            self.percorrertabela()
            
        print(self.final)
            
    def percorrertabela(self):
        for a in self.tabelas:
            if a[2] == self.competencia: # se o mês de direito for o mês de pagamento, ignore.
                continue
            
            if a[0] == 'Vencimento' or a[0] == '13o Salário' or a[0] == 'Adicional de Férias Coletivas' or a[0] == 'Adicional de Férias':
                print(self.competencia,a)
                try: #aqui é para verificar linhas, inclusive se houver algum bug, esse bug é passado, pois buga que não é data
                    if verificar_data_maior(self.competencia,a[2]) == True:
                        continue
                except:
                    print('erro nessa linha:',a)
                    continue
                #print(a)
                line = {'tipo':a[0],'valorparcela':str(a[-1]).replace('.','').replace(',','.'),'datadedireito':a[2],'valortotal':str(a[-1]).replace('.','').replace(',','.'),'parcela': '1/1','datapagamento':self.competencia,'datacorrecao':adicionar_mes(self.competencia),'datausuario': self.datausuario,'descricao':self.nome}
                if self.nome in self.final:
                    self.final[self.nome].append(line)
                else:
                    self.final[self.nome] = [line]
        print(self.final)
            
    def extrair_tabelas_pdf(self):
        self.tabelas = []
        try:
            # Abre o arquivo PDF
            with pdfplumber.open(self.caminho) as pdf:
                tabelas_encontradas = False

            # Processa cada página informada
                print(f"\n--- Extraindo tabelas da página {self.pagina} ---")
                page = pdf.pages[self.pagina]  # Índice da página começa em 0
                
                # Extrai tabelas da página
                tabelas = page.extract_tables()
                
                # Verifica se há tabelas na página
                if not tabelas:
                    print(f"Nenhuma tabela encontrada na página {self.pagina}.")

                tabelas_encontradas = True
                for i, tabela in enumerate(tabelas):
                    #print(f"\nTabela {i + 1} da página {self.pagina}:\n")
                    
                    # Exibe a tabela no console
                    for linha in tabela:
                        self.tabelas.append(linha)
            
            if not tabelas_encontradas:
                print("Nenhuma tabela encontrada no PDF nas páginas especificadas.")
        except Exception as e:
            print(f"Erro ao processar o PDF: {e}")
    
    def extrairinfostexto(self):
        # Define o padrão para "Competência Mês/Ano"
        padrao = r"Competência\s+(\w+/\d{4})"
        
        # Busca o padrão no texto
        correspondencia = re.search(padrao, self.texto)
        
        if correspondencia:
            # Extrai a parte "Mês/Ano"
            mes_ano = correspondencia.group(1)
            
            # Converte o mês em número
            meses = {
                "Janeiro": "01", "Fevereiro": "02", "Março": "03", "Abril": "04",
                "Maio": "05", "Junho": "06", "Julho": "07", "Agosto": "08",
                "Setembro": "09", "Outubro": "10", "Novembro": "11", "Dezembro": "12"
            }
            mes, ano = mes_ano.split("/")
            mes_numerico = meses.get(mes, None)
            
            if mes_numerico:
                # Retorna o formato MM/AAAA
                self.competencia = f"{mes_numerico}/{ano}"
                
                self.nome = f'PAGAMENTO {self.competencia}'
                print(self.nome)
            else:
                return "Mês inválido encontrado."
        else:
            return "Nenhuma data no formato 'Competência Mês/Ano' foi encontrada."
    
    def extrair_texto_pdf(self):
        try:
            # Abre o arquivo PDF
            with pdfplumber.open(self.caminho) as pdf:
            # Verifica se o intervalo de páginas é válido
                print(f"\n--- Extraindo texto da página {self.pagina} ---")
                page = pdf.pages[self.pagina]  # Índice da página começa em 0
                
                # Extrai o texto da página
                texto = page.extract_text()
                
                # Verifica se há texto na página
                if not texto:
                    print(f"Nenhum texto encontrado na página {self.pagina}.")

                # Exibe o texto no console
                
                self.texto = texto
                #print('aqui zzz->',texto)

        except Exception as e:
            print(f"Erro ao processar o PDF: {e}")
            
class pdfanalise:
    def __init__(self,caminho_pdf,pagina_inicial, pagina_final,datausuario):
        
        self.datausuario = datausuario
        self.pagina_i = pagina_inicial
        self.pagina_f = pagina_final
        self.caminho_pdf = caminho_pdf
        
        self.caminhodir =  "\\".join(self.caminho_pdf.split("\\")[:-1])
        print(self.caminhodir)
        
        self.extrair_texto()
        
        self.resumofolha = []
        self.resumofolhahelp = {}
        self.resumofolhahelp2 = {}
        self.dicionario = [] #resultado final
        
        for num in range(int(self.pagina_i),int(self.pagina_f+1)):
            
            self.actualpage = num
            print(self.actualpage)
            self.localizarimplemento() #procura o implemento em folhas -> self.implemento
            self.localizarparcelas() #procura parcelas -> self.parcelas
            self.intermeses() #calcula as datas das parcelas -> self.parcelasdatas e as datas das correções que são do mes seguinte -> self.correcaodatas
            self.localizardescricao() #self.descricao
            self.navegarvalores() #self.dicionario
            self.pegarresumofolha() #self.resumofolha
            '''
            print(f'Descrição: {self.descricao}')
            print(f'data do implemento: {self.implemento}')
            print(f'parcelas: {self.parcelas}')
            print(f'inter meses: {self.parcelasdatas}')
            print(f'correção datas: {self.correcaodatas}')
            '''
        print(self.resumofolhahelp,self.resumofolhahelp2)
        self.filtrardicionario()
        self.inseriresumofolha()
    
        
        r'''
        projefnewpdf(r'C:\Users\ian\Downloads\newwave\\',self.dicionario)
        refer = self.dicionario[0]
        
        c = str(extract_totals(r'C:\Users\ian\Downloads\newwave\\')).replace(',','.')
        newlist = [{'valorparcela':c,'parcela':'1/1','descricao':refer['descricao'],'datadedireito':refer['datacorrecao'],'datapagamento':refer['datausuario']}]
        projefnewpdf(r'C:\Users\ian\Downloads\newwave\\',newlist)
        '''
    def inseriresumofolha(self):
        #self.resumofolha
        for descricao, lista_de_itens in self.final.items():
            numc = lista_de_itens[0]['parcela'][-1] #número de parcelas
            
            if numc == '1': #se for uma parcela
                for a in lista_de_itens:
                    if a['descricao'] in self.resumofolhahelp:
                        data = self.resumofolhahelp[f'{a["descricao"]}']
                        data2 = self.resumofolhahelp2[f'{a["descricao"]}']
                        try:
                            a.update({'datapagamento':data[0]})
                            a.update({'datacorrecao':data2[0]})
                        except:
                            pass
            
            else:
                for a in lista_de_itens:
                    if a['descricao'] in self.resumofolhahelp:
                        data = self.resumofolhahelp[f'{a["descricao"]}']
                        data2 = self.resumofolhahelp2[f'{a["descricao"]}']
                        zbz = int(a['parcela'][0])-1
                        print(zbz)
                        try:
                            a.update({'datapagamento':data[zbz]})
                            a.update({'datacorrecao':data2[zbz]})
                        except:
                            pass
                
    def pegarresumofolha(self): 
        
        conteudo_encontrado = [d['conteudo'] for d in self.linhas_paginas if d['pagina'] == self.actualpage]
        for conteudo in conteudo_encontrado:
            if 'Resumo Folha de Pagamento' in conteudo:
                partes = conteudo.split('Resumo Folha de Pagamento consolidada em')
                for parte in partes[1:]:  # Ignora a primeira parte, pois é antes da primeira ocorrência
                    data = parte.split('\n')[0]
                    data = data.split(':')[0]
                    data = data.lstrip()[3:]  # Remove espaços à esquerda
                    # Converte a string para um objeto datetime
                    date_obj = datetime.strptime(data, "%m/%Y")
                    # Soma um mês usando relativedelta
                    new_date = date_obj + relativedelta(months=1)
                    # Retorna a nova data no formato "MM/YYYY"
                    x = new_date.strftime("%m/%Y")
                    self.resumofolha.append(data)
                    self.resumofolha.append(x)
                    
                    if self.descricao in self.resumofolhahelp:
                        self.resumofolhahelp[f'{self.descricao}'].append(data)
                        self.resumofolhahelp2[f'{self.descricao}'].append(x)
                    else:
                        self.resumofolhahelp.update({self.descricao:[data]})
                        self.resumofolhahelp2.update({self.descricao:[x]})
                
                
    def filtrardicionario(self):
        self.final = {}

        # Iterando pela lista
        for item in self.dicionario:
            descricao = item["descricao"]
            
            # Se a descrição já estiver no dicionário, adiciona o item à lista
            if descricao in self.final:
                self.final[descricao].append(item)
            else:
                # Caso contrário, cria uma nova lista para essa descrição
                self.final[descricao] = [item]
                
    def limpar_texto(self, texto):
        # Remove quebras de linha e espaços extras
        texto_limpo = " ".join(texto.split())  # Divide o texto em palavras e depois junta em uma única linha
        return texto_limpo
    
    def filtrar_informacoes(self,texto): #procura a descrição no texto já filtrado
        # Define os marcadores de início e fim
        inicio = "DEMONSTRATIVO FINANCEIRO"
        fim = "Informações Parcelamento"
        
        # Localiza todas as ocorrências do início e do fim
        resultados = []
        posicao_atual = 0

        while True:
            # Encontra o início
            posicao_inicio = texto.find(inicio, posicao_atual)
            if posicao_inicio == -1:
                break  # Nenhum marcador de início encontrado

            # Encontra o fim
            posicao_fim = texto.find(fim, posicao_inicio)
            if posicao_fim == -1:
                break  # Nenhum marcador de fim encontrado

            # Captura o conteúdo entre os marcadores
            conteudo = texto[posicao_inicio:posicao_fim].strip()

            # Remove "DEMONSTRATIVO FINANCEIRO -" do conteúdo capturado
            conteudo = conteudo.replace(inicio + " -", "").strip()

            # Verifica se há conteúdo relevante após a remoção
            if conteudo:
                resultados.append(conteudo)

            # Atualiza a posição atual para continuar a busca
            posicao_atual = posicao_fim + len(fim)

        return resultados

    def localizardescricao(self):
        # Abre o PDF
        doc = fitz.open(self.caminho_pdf)
        
        # Verifica se a página existe
        if 0 <= self.actualpage-1 < doc.page_count:
            # Carrega a página especificada
            pagina_pdf = doc.load_page(self.actualpage-1)
            
            # Extrai o texto da página
            texto_extraido = pagina_pdf.get_text("text")
            
            # Limpa o texto extraído para remover quebras de linha desnecessárias
            texto = self.limpar_texto(texto_extraido)
            texto = self.filtrar_informacoes(texto)
            if texto != []:
                self.descricao = texto[0]
        else:
            return f"Página {self.actualpage} não existe no PDF."
    
    
    def intermeses(self):
        # Converter a string "mes/ano" para um objeto datetime
        data_inicial = datetime.strptime(self.implemento, "%m/%Y")

        # Lista para armazenar as datas das parcelas
        datas_parcelas = []

        # Gerar as datas de vencimento das parcelas
        for i in range(int(self.parcelas)):
            data_parcela = data_inicial + relativedelta(months=i)
            datas_parcelas.append(data_parcela.strftime("%m/%Y"))

        self.parcelasdatas = datas_parcelas
        
        # Criar uma nova lista com um mês a mais no início (segunda lista)
        data_inicial_segunda = data_inicial + relativedelta(months=1)
        datas_parcelas_segunda = []

        for i in range(int(self.parcelas)):
            data_parcela = data_inicial_segunda + relativedelta(months=i)
            datas_parcelas_segunda.append(data_parcela.strftime("%m/%Y"))
        
        self.correcaodatas = datas_parcelas_segunda
            
    def navegarvalores(self):
        
        conteudo_encontrado = [d['conteudo'] for d in self.linhas_tabela if d['pagina'] == self.actualpage]
        #print('conteudo',conteudo_encontrado)
        for cc in conteudo_encontrado[0]:
            try:
                if '/' in cc[-1]:
                    continue
                int(cc[0])
                #print(cc)
                valor = cc[6]
                datadedireito = cc[2]
                valorfloat = valor.replace('.','')
                valorfloat = valorfloat.replace(',','.')
                valorfloat = float(valorfloat)/int(self.parcelas)
                valorfloat = round(valorfloat,2)
                #arredondar a terceira casa!
                              
                
                if valorfloat > 0:
                    tipo = cc[1]
                    for a in range(0,len(self.parcelasdatas)):
                        self.dicionario.append({'tipo':tipo,'valorparcela':valorfloat,'parcela':f'{int(a)+1}/{self.parcelas}','datadedireito':datadedireito,'valortotal':valor,'datapagamento':self.parcelasdatas[a],'datacorrecao':self.correcaodatas[a],'datausuario':self.datausuario,'descricao':self.descricao})
            except:
                pass
    def localizarparcelas(self):
        tp = True
        
        conteudo_encontrado = [d['conteudo'] for d in self.linhas_paginas if d['pagina'] == self.actualpage]
        
        for cc in conteudo_encontrado:
            if tp == False:
                break
            for a in cc.split('\n'):
                if 'Parcelas.....' in a:
                    partes = a.split('Pagas')[0]
                    self.parcelas = partes.split(':')[1].strip()
                    tp = False
                    break    
    def localizarimplemento(self):
        tp = True
        
        conteudo_encontrado = [d['conteudo'] for d in self.linhas_paginas if d['pagina'] == self.actualpage]

        for cc in conteudo_encontrado:
            if tp == False:
                break
            for a in cc.split('\n'):
                if 'Implemento em Folha:' in a:
                    self.implemento = a.split('Implemento em Folha:')[-1].lstrip()
                    tp = False
                    break 
            
    def extrair_texto(self):
        self.linhas_paginas = []  # Lista para armazenar as linhas de texto extraídas
        self.linhas_tabela = []   # Lista para armazenar as linhas de tabelas extraídas

        try:
            # Abrindo o arquivo PDF com pdfplumber
            with pdfplumber.open(self.caminho_pdf) as pdf:
                # Iterando sobre o intervalo de páginas especificadas
                for numero_pagina in range(self.pagina_i,self.pagina_f + 1):
                    # Verificando se a página existe no documento
                    if numero_pagina <= len(pdf.pages):
                        #print(f"\n--- Página {numero_pagina} ---\n")
                        
                        # Obtendo a página desejada
                        self.pagina = pdf.pages[numero_pagina - 1]  # índice da página começa em 0
                        
                        # --- Extraindo o texto da página ---
                        texto = self.pagina.extract_text()
                        if texto:
                            #print(f"Texto da página {numero_pagina}:\n")
                            #print(texto)
                            self.linhas_paginas.append({'conteudo':texto,'pagina':numero_pagina})  # Armazenando o texto na lista
                        else:
                            print(f"Texto da página {numero_pagina}: Nenhum texto encontrado.")
                        
                        # --- Extraindo as tabelas da página ---
                        #print(f"\nTabelas da página {numero_pagina}:\n")
                        alltables = []
                        tabelas = self.pagina.extract_table()
                        if tabelas:
                            for linha in tabelas:
                                # Filtrando para ignorar valores vazios ('') ou None
                                linha_filtrada = [valor for valor in linha if valor not in [None, '']]
                                if linha_filtrada:
                                    #print(linha_filtrada)
                                    alltables.append(linha_filtrada)  # Armazenando a tabela filtrada na lista
                            self.linhas_tabela.append({'conteudo':alltables,'pagina':numero_pagina})
                        else:
                            print("Nenhuma tabela encontrada nesta página.")
                    else:
                        print(f"A página {numero_pagina} não existe no documento.")
        except Exception as e:
            print(f"Erro ao processar o PDF: {e}")

def projefaparte(finalx,caminhodir,**kwargs):
        final = []
        for descricao, lista_de_itens in finalx.items():
            print(f"Descrição: {descricao}")
            
            numc = lista_de_itens[0]['parcela'][-1] #número de parcelas
            
            #SE FOR APENAS UMA PARCELA
            if numc == '1':
                
                while True:
                    refer = lista_de_itens[0]
                    projefnewpdf(f'{caminhodir}\\',lista_de_itens,descontodata = refer['datapagamento'])
                    
                    ca = str(extract_totals(f'{caminhodir}\\')).replace(',','.')
                    if ca == 'error' or ca == 'None':
                        pass
                    else:
                        break
                
                while True:    
                    if 'metodo' in kwargs: #aqui é o metódo da carol, que é justamente pegar os valores e corrigir tudo de uma vez ao fim.
                        newlist = {'valorparcela':ca,'parcela':'','descricao':refer['descricao'],'datadedireito':refer['datacorrecao'],'datapagamento':refer['datausuario']}
                        final.append(newlist)
                        break
                    
                    newlist = [{'valorparcela':ca,'parcela':'','descricao':refer['descricao'],'datadedireito':refer['datacorrecao'],'datapagamento':refer['datausuario']}]
                    projefnewpdf(f'{caminhodir}\\',newlist, desc = False)
                    
                    cb = str(extract_totals(f'{caminhodir}\\',type = False)).replace(',','.')
                    if cb == 'error' or cb == 'None':
                        pass
                    else:
                        final.append({'valorparcela':cb,'parcela':'','descricao':refer['descricao'],'datadedireito':refer['datausuario'],'datapagamento':refer['datausuario']})
                        break
                
                
            #SE FOR MAIS DE UMA PARCELA
            else:
                descontodata = None
                numeros = []
                for nam in range(1,int(numc)+1):
                        
                        atratar = []
                        for item in lista_de_itens:
                            
                            parcela = item['parcela']
                            numerador, denominador = map(int, parcela.split('/'))
                            
                            # Verificando se o numerador é igual ao loop atual
                            if numerador == nam:
                                atratar.append(item)
                        
                        for a in atratar:
                            if a['parcela'][0] == str(nam):
                                descontodata =  a['datapagamento'] 
                        
                        if atratar == []:
                            continue
                        refer=atratar[0]
                        
                        while True:
                            
                            projefnewpdf(f'{caminhodir}\\',atratar,descontodata=descontodata)
                            
                            cd = str(extract_totals(f'{caminhodir}\\')).replace(',','.')
                            if cd == 'error' or cd == 'None':
                                pass
                            else:
                                numeros.append({'valorparcela':cd,'datadedireito':atratar[0]['datacorrecao'],'descricao':refer['descricao'],'parcela':'','datapagamento':refer['datausuario']})
                                #[{'valorparcela':c,'parcela':'1/1','descricao':refer['descricao'],'datadedireito':refer['datacorrecao'],'datapagamento':refer['datausuario']}]
                                break
                
                while True: #checa se emitiu correto no projef
                    projefnewpdf(f'{caminhodir}\\',numeros)
                    
                    cc = str(extract_totals(f'{caminhodir}\\',type = False)).replace(',','.')
                    if cc == 'error' or cc == 'None':
                        pass
                    else:
                        final.append({'valorparcela':cc,'datadedireito':refer['datausuario'],'descricao':refer['descricao'],'parcela':'','datapagamento':refer['datausuario']})
                        break
                
        projefnewpdf(f'{caminhodir}\\',final,desc = False, final = True) #somadetudo

class projefnewpdf:
    def __init__(self,tempfiles, lista, **kwargs):
        self.tempfiles = tempfiles
        
        self.finalist = kwargs.get('final', False)
        self.desc = kwargs.get('desc', True)
        self.descontodata = kwargs.get('descontodata', '')
        self.lista = lista

        options = webdriver.ChromeOptions()
        #options.add_argument("--headless")  # Executa o navegador sem abrir a janela
        options.add_argument("--disable-gpu")  # Desativa a GPU para melhorar a velocidade no modo headless
        options.add_argument("--start-minimized")  # Inicia o navegador minimizado
        options.add_experimental_option('prefs', {
            "download.default_directory": f'{tempfiles}',
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": True #It will not show PDF directly in chrome
        })
        self.driver = webdriver.Chrome(options=options)
        self.driver.set_window_position(2560, 0)
        self.driver.maximize_window()
        self.continueper()
    def passpage(self):
        return WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Próximo')]"))).click() #BOTÃO DA CORREÇAÕ MONETÁRIA
    def continueper(self):
        # Abrir a página da web
        self.driver.get('https://www.jfrs.jus.br/projefweb/')
        print("Título da página:", self.driver.title)

        #1 PARTE -> DADOS DO PROCESSO
        input_box = WebDriverWait(self.driver, 40).until(EC.presence_of_element_located((By.NAME, 'numero_processo')))
        input_box.send_keys('1001277-12.2024.3.00.8513') #NÚMERO DO PROCESSO

        input_box = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'autor_processo')))
        input_box.send_keys('Autor do processo')#AUTOR DO PROCESSO

        input_box = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'reu_processo')))
        input_box.send_keys('Réu do processo')#RÉU DO PROCESSO
        
        checkbox = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'eproc')))
        if checkbox.is_selected():
            checkbox.click()  # Desmarcar o checkbox
            
        print('Parte 1:. Sucesso')

        #2 PARTE CORREÇÃO MONETÁRIA
        time.sleep(0.5)
        self.passpage() #próxima página
        input_box = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'correcao_monetaria'))) #SELECIONAR CRITÉRIO E SUA COMBOBOX
        input_box.send_keys('IPCA-E (2) => ORTN - OTN - BTN - INPC (03/91) - IPCA-E (07/2009 em diante)') #ENVIAR VALORES
        actions = ActionChains(self.driver) 
        actions.send_keys_to_element(input_box, Keys.ENTER).perform()
        time.sleep(0.5)
        #pyautogui.press('enter')
        input_boxer = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.ID, 'data-atualizacao')))
        input_boxer.clear()
        input_boxer.send_keys(self.lista[0]['datapagamento'])
        element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, "selic_ec113"))).click() #SELIC A PARTIR DE 2021
        
        
        print('Parte 2:. Sucesso')

        #3 PARTE - PARTES E PARCELAS
        self.passpage() #próxima página
        self.passpage() #próxima página
        
        if self.finalist == True: #SE FOR AQUELA SOMA FINAL!
            for bcb in self.lista:
                time.sleep(1.5)
                element = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Inserir')]"))).click() #ABRIR INSERIR
                label_element1 = WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located((By.NAME, 'nome'))).send_keys(f"{bcb['descricao']} {bcb['parcela']}") #inserir nome do autor
                colardeplanilha = self.driver.find_element(By.XPATH, "//span[text()='Colar de Planilha']").click() #Clica em lote, a procura se deu por texto 
                textarea = WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located((By.XPATH, '/html/body/div[7]/div[2]/div[1]/div/div/div/div/div/div[1]/div[2]/div[2]/div/div/div/div/table/tbody/tr/td[1]/div/div/div/div/div/div/table/tbody/tr[1]/td/div/div/div/div/div[2]/div/div[3]/div/div[1]/textarea')))
                textarea.clear()
                linha = f'{bcb["datadedireito"]} {str(bcb["valorparcela"]).replace('.',',')} \n'
                textarea.send_keys(linha)
                button = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Criar Parcela(s)')]"))).click()
                button = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[text()='Gravar e Voltar']"))).click()

        else:   
            element = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Inserir')]"))).click() #ABRIR INSERIR

            
            label_element1 = WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located((By.NAME, 'nome'))).send_keys(f"{self.lista[0]['descricao']} {self.lista[0]['parcela']}") #inserir nome do autor

            #procurando o input
            colardeplanilha = self.driver.find_element(By.XPATH, "//span[text()='Colar de Planilha']").click() #Clica em lote, a procura se deu por texto 
            textarea = WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located((By.XPATH, '/html/body/div[7]/div[2]/div[1]/div/div/div/div/div/div[1]/div[2]/div[2]/div/div/div/div/table/tbody/tr/td[1]/div/div/div/div/div/div/table/tbody/tr[1]/td/div/div/div/div/div[2]/div/div[3]/div/div[1]/textarea')))
            textarea.clear()
            linha = ''
            count = 0
            for cx in self.lista:
                if cx['valorparcela'] != None:
                    try:
                        count = count + float(cx['valorparcela'])
                    except:
                        pass
                linha = f'{linha} {cx["datadedireito"]} {str(cx["valorparcela"]).replace('.',',')} \n'
            textarea.send_keys(linha)

            button = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Criar Parcela(s)')]"))).click()
            # AQUI IREMOS INSERIR O DESCONTO!
            
            if self.desc == True:
                
                textarea = WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located((By.XPATH, "//span[text()='Descontos']"))).click()
                
                time.sleep(0.5)
                colardeplanilha_elements = self.driver.find_elements(By.XPATH, "//span[text()='Colar de Planilha']")

                # Verificar quantos elementos foram encontrados
                if len(colardeplanilha_elements) > 1:
                    print(f"Existem {len(colardeplanilha_elements)} elementos com o texto 'Colar de Planilha'")
                else:
                    print("Somente um elemento foi encontrado")
                
                if colardeplanilha_elements:
                    colardeplanilha_elements[1].click()  # Clica no primeiro elemento

                    
                textarea_elements = WebDriverWait(self.driver, 10).until(EC.presence_of_all_elements_located((By.TAG_NAME, "textarea")))
                textarea_elements[-1].clear()
                textarea_elements[-1].send_keys(f'{self.descontodata}  {str(round(count,2)).replace('.',',')}')
                
                textarea_elements = WebDriverWait(self.driver, 10).until(EC.presence_of_all_elements_located((By.XPATH, "//button[contains(text(), 'Criar Parcela(s)')]")))
                textarea_elements[-1].click()
            button = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[text()='Gravar e Voltar']"))).click()
        print('Parte 4:. Sucesso')
        #5 PARTE
        self.passpage() #próxima página
        #6 PARTE
        self.passpage() #próxima página
        #7 PARTE -> EMITIR RELATÓRIO
        self.passpage() #próxima página
        print('Parte 7:. Sucesso')
        element = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Calcular')]"))).click() #GERAR RELATÓRIO
        time.sleep(4)
        self.driver.close()
        
def get_latest_pdf(directory):
    # Listar todos os arquivos PDF no diretório
    pdf_files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    
    # Verificar se há PDFs no diretório
    if not pdf_files:
        raise FileNotFoundError("Nenhum arquivo PDF encontrado no diretório.")
    
    # Obter o caminho completo do arquivo mais recente
    latest_pdf = max([os.path.join(directory, f) for f in pdf_files], key=os.path.getmtime)
    
    return latest_pdf

def extract_totals(directory,attempts=3,**kwargs):
    # Buscar o PDF mais recente
    file_path = get_latest_pdf(directory)
    x = kwargs.get('type', True)
    print(f"Processando o arquivo: {file_path}")
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                # Procurar a linha que contém "Totais"
                for line in text.split('\n'):
                    if 'Totais' in line:
                        # Separar a linha em partes usando split
                        parts = line.split()
                        try:
                            # Pegar o primeiro e o último número da linha e converter para float
                            first_value = float(parts[1].replace('.','').replace(',','.'))
                            last_value = float(parts[-1].replace('.','').replace(',','.'))
                            
                            # Retornar a diferença entre o último e o primeiro valor
                            if x == True:   
                                print(f'enviando -> {last_value - first_value}')
                                return last_value - first_value
                            else:
                                print(f'enviando ->{last_value}')
                                return last_value
                        except IndexError:
                            print("Erro ao processar a linha:", line)
                            return 0.99
    except:
        os.remove(file_path)
        print("EOF ERROR.")
        print('error')
        return 'error'
    #se der errado analise denovo
    if attempts > 1:
        time.sleep(1.5)
        print('Analisando novamente...')
        extract_totals(directory, attempts=attempts - 1, type=x)
    else:
        os.remove(file_path)
        print("Número máximo de tentativas alcançado.")
        print('error')
        return 'error'

def usertest1():
    # Caminho do arquivo PDF
    caminho_do_pdf = r"C:\Users\ian\Downloads\newwave\POLLYANA DE GODOY BORGES.pdf"
    datausuario = '07/2024'
    a = pdfanalise(caminho_do_pdf,1,3,datausuario)
#usertest1()

#extract_totals(f'C:\\Users\\ian\\Downloads\\newwave\\')

#____________________________________LEITOR LEGADO DESATUALIZADO_______________________________________________#
class pdfanalise2:
    def __init__(self,caminho_pdf,pagina_inicial, pagina_final,datausuario):
        
        self.datausuario = datausuario
        self.pagina_i = pagina_inicial
        self.pagina_f = pagina_final
        self.caminho_pdf = caminho_pdf
        
        self.caminhodir =  "\\".join(self.caminho_pdf.split("\\")[:-1])
        print(self.caminhodir)
        
        self.extrair_texto()
        self.dicionario = [] #resultado final
        
        for num in range(int(self.pagina_i),int(self.pagina_f+1)):
            
            self.actualpage = num
            #self.localizarparcelas() #procura parcelas -> self.parcelas
            self.localizardescricao() #self.descricao e self.desconto
            self.navegarvalores() #self.dicionario
            
        self.filtrardicionario()
        print(self.final)
        '''
        final = []
        for descricao, lista_de_itens in self.final.items():
            print(f"Descrição: {descricao}")
            
            numc = lista_de_itens[0]['parcela'][-1] #número de parcelas
            
            #SE FOR APENAS UMA PARCELA
            if numc == '1':
                
                while True:
                    refer = lista_de_itens[0]
                    projefnewpdf(f'{self.caminhodir}\\',lista_de_itens,descontodata = datausuario, desconto = self.desconto)
                    
                    ca = str(extract_totals(f'{self.caminhodir}\\')).replace(',','.')
                    if ca == 'error' or ca == 'None':
                        pass
                    else:
                        final.append({'valorparcela':ca,'parcela':'','descricao':refer['descricao'],'datadedireito':self.datausuario,'datapagamento':self.datausuario})
                        break
                      
        projefnewpdf(f'{self.caminhodir}\\',final,desc = False, final = True) #somadetudo
        '''        
    def filtrardicionario(self):
        self.final = {}

        # Iterando pela lista
        for item in self.dicionario:
            descricao = item["descricao"]
            
            # Se a descrição já estiver no dicionário, adiciona o item à lista
            if descricao in self.final:
                self.final[descricao].append(item)
            else:
                # Caso contrário, cria uma nova lista para essa descrição
                self.final[descricao] = [item]
                
    def limpar_texto(self, texto):
        # Remove quebras de linha e espaços extras
        texto_limpo = " ".join(texto.split())  # Divide o texto em palavras e depois junta em uma única linha
        return texto_limpo
    
    def filtrar_informacoes(self,texto): #procura a descrição no texto já filtrado
        # Define os marcadores de início e fim
        inicio = "DEMONSTRATIVO FINANCEIRO"
        fim = "Informações Parcelamento"
        
        # Localiza todas as ocorrências do início e do fim
        resultados = []
        posicao_atual = 0

        while True:
            # Encontra o início
            posicao_inicio = texto.find(inicio, posicao_atual)
            if posicao_inicio == -1:
                break  # Nenhum marcador de início encontrado

            # Encontra o fim
            posicao_fim = texto.find(fim, posicao_inicio)
            if posicao_fim == -1:
                break  # Nenhum marcador de fim encontrado

            # Captura o conteúdo entre os marcadores
            conteudo = texto[posicao_inicio:posicao_fim].strip()

            # Remove "DEMONSTRATIVO FINANCEIRO -" do conteúdo capturado
            conteudo = conteudo.replace(inicio + " -", "").strip()

            # Verifica se há conteúdo relevante após a remoção
            if conteudo:
                resultados.append(conteudo)

            # Atualiza a posição atual para continuar a busca
            posicao_atual = posicao_fim + len(fim)

        return resultados

    def localizardescricao(self):
        # Abre o PDF
        doc = fitz.open(self.caminho_pdf)
        
        # Verifica se a página existe
        if 0 <= self.actualpage-1 < doc.page_count:
            # Carrega a página especificada
            pagina_pdf = doc.load_page(self.actualpage-1)
            
            # Extrai o texto da página
            texto_extraido = pagina_pdf.get_text("text")
            # Limpa o texto extraído para remover quebras de linha desnecessárias
            
            texto = self.limpar_texto(texto_extraido)
            
            padrao = r'(?:Autorizado|Suspenso|Sub Judice)\s+(\S+)'
            substrings = re.findall(padrao, texto)
            
            if substrings:
                self.desconto = substrings[0]
            
            texto = self.filtrar_informacoes(texto)
            if texto != []:
                self.descricao = texto[0]
        else:
            return f"Página {self.actualpage} não existe no PDF."

    def navegarvalores(self):
        
        conteudo_encontrado = [d['conteudo'] for d in self.linhas_tabela if d['pagina'] == self.actualpage]
        if conteudo_encontrado == []:
            pass
        
        else:
            #print('conteudo',conteudo_encontrado)
            for cc in conteudo_encontrado[0]:
                try:
                    if '/' in cc[-1]:
                        continue
                    int(cc[0])
                    valor = cc[3]
                    datadedireito = cc[2]
                    valorfloat = valor.replace('.','')
                    valorfloat = float(valorfloat.replace(',','.'))
                
                    #arredondar a terceira casa!
                    if valorfloat > 0:
                        tipo = cc[1]
                        self.dicionario.append({'tipo':tipo,'valorparcela':valorfloat,'parcela':'1/1','datadedireito':datadedireito,'valortotal':valor,'datapagamento':self.datausuario,'descricao':self.descricao,'desconto':self.desconto})
                except Exception as e:
                    pass
    def extrair_texto(self):
        self.linhas_paginas = []  # Lista para armazenar as linhas de texto extraídas
        self.linhas_tabela = []   # Lista para armazenar as linhas de tabelas extraídas

        try:
            # Abrindo o arquivo PDF com pdfplumber
            with pdfplumber.open(self.caminho_pdf) as pdf:
                # Iterando sobre o intervalo de páginas especificadas
                for numero_pagina in range(self.pagina_i,self.pagina_f + 1):
                    # Verificando se a página existe no documento
                    if numero_pagina <= len(pdf.pages):
                        #print(f"\n--- Página {numero_pagina} ---\n")
                        
                        # Obtendo a página desejada
                        self.pagina = pdf.pages[numero_pagina - 1]  # índice da página começa em 0
                        
                        # --- Extraindo o texto da página ---
                        texto = self.pagina.extract_text()
                        if texto:
                            #print(f"Texto da página {numero_pagina}:\n")
                            #print(texto)
                            self.linhas_paginas.append({'conteudo':texto,'pagina':numero_pagina})  # Armazenando o texto na lista
                        else:
                            print(f"Texto da página {numero_pagina}: Nenhum texto encontrado.")
                        
                        # --- Extraindo as tabelas da página ---
                        #print(f"\nTabelas da página {numero_pagina}:\n")
                        alltables = []
                        tabelas = self.pagina.extract_table()
                        if tabelas:
                            for linha in tabelas:
                                # Filtrando para ignorar valores vazios ('') ou None
                                linha_filtrada = [valor for valor in linha if valor not in [None, '']]
                                if linha_filtrada:
                                    #print(linha_filtrada)
                                    alltables.append(linha_filtrada)  # Armazenando a tabela filtrada na lista
                            self.linhas_tabela.append({'conteudo':alltables,'pagina':numero_pagina})
                        else:
                            print("Nenhuma tabela encontrada nesta página.")
                    else:
                        print(f"A página {numero_pagina} não existe no documento.")
        except Exception as e:
            print(f"Erro ao processar o PDF: {e}")

def usertest2():
    # Caminho do arquivo PDF
    caminho_do_pdf = r"C:\Users\ian\Downloads\newwave\honestamente.pdf"
    datausuario = '10/2024'
    a = pdfanalise2(caminho_do_pdf,9,10,datausuario)
#usertest2()

def projefaparte2(lista,caminhodir): #para emissão do tipo geral no projef
        lista = lista
        final = []
        for descricao, lista_de_itens in lista.items():
            while True:
                refer = lista_de_itens[0]
                projefnewpdf(f'{caminhodir}\\',lista_de_itens,descontodata = refer['datapagamento'], desconto = refer['desconto'])
                
                ca = str(extract_totals(f'{caminhodir}\\')).replace(',','.')
                if ca == 'error' or ca == 'None':
                    pass
                else:
                    final.append({'valorparcela':ca,'parcela':'','descricao':refer['descricao'],'datadedireito':refer['datapagamento'],'datapagamento':refer['datapagamento']})
                    break
                    
        projefnewpdf(f'{caminhodir}\\',final,desc = False, final = True) #somadetudo

#x = {'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425': [{'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '05/2019', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '06/2019', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '07/2019', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '08/2019', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '09/2019', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '10/2019', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '11/2019', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '12/2019', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '01/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '02/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '03/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '04/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '05/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '06/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '07/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '08/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '09/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '10/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '11/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '12/2020', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '01/2021', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '02/2021', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '03/2021', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '04/2021', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '05/2021', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '06/2021', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}, {'tipo': 'Subsídio', 'valorparcela': 699.12, 'parcela': '1/1', 'datadedireito': '07/2021', 'valortotal': '699,12', 'datapagamento': '10/2024', 'descricao': 'PARCELAMENTOS 2019-PROG/HORIZ-QD AUDITOR -PORT. Nº 1.420, DOE 6.398-MANTIS 26425', 'desconto': '39.837,08'}]}
#projefaparte(x,r'C:\Users\ian\Downloads\newwave')
