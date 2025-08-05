from openpyxl import load_workbook
import re
from datetime import datetime
import locale
from datetime import datetime
import xlwings as xw
locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')

class leitortabelaguia: #_________________COMPARATIVO ENTRE QUANTO O FUNCIONÁRIO RECEBE E O QUANTO ELE DEVERIA RECEBER _____________________________
    def __init__(self,caminho,lista,dataadm):
        self.caminho =  caminho
        self.workbook = load_workbook(filename=self.caminho,data_only=True)
        self.planilhas = self.workbook.sheetnames
        
        self.dataadmissao = dataadm
        gap = self.dataadmissao.split('/')
        anoadm = int(gap[-1])
        
        if anoadm < 2012:
            self.check = True
        else:
            self.check = False
        #checa se o servidor foi admitido antes de 2012
        
        self.resultado = [] # resultado

        self.viii = self.exclusion('VIII') 
        self.v = self.exclusion('V')
        
        #print(self.viii,self.v)
        
        self.lista = lista
        
        self.inicio()
        
    def exclusion(self,letradesej):
        suport = []
        for a in self.planilhas:
            txt = a.split(" ")
            if txt[1] == letradesej:
                suport.append(a)
        return suport    

    def inicio(self):
                
        for a in self.lista:
            #setando variáveis para leitura -> ano
            info1 = a['data']
            gap_time = info1.split('/')
            ano = gap_time[1]
            
            #setando variáveis para leitura -> referência
            info2 = a['referencia']
            gap_ref = info2.split('-')
            letra = gap_ref[2]
            num = gap_ref[1]
            
            #setando variáveis para leitura -> valor antigo
            valorlis = a['valor']

            #percorrer worsheets para averiguar a nossa.
             
            #actualworksheet = 'Tabela V 2019' # seta um valor default para não dar erro de encontro
                   
            if self.check == True:
                percorredor = self.viii
            else:
                percorredor = self.v 
                
            for b in percorredor:
                if ano in b:
                    actualworksheet = b # seta um valor encontrado na planilha

            
            # abrir worksheet
            worksheet = self.workbook[actualworksheet]

            #percorrerworksheet PARA BUSCAR COLUNA E LINHA QUE CORRESPONDEM NA LISTA    
            
            coluna_encontrada = None
            for cell in worksheet[1]:  # worksheet[1] acessa a primeira linha
                if cell.value == letra:
                    coluna_encontrada = cell.column_letter
                    break
            linha_encontrada = None
            for cell in worksheet['A']:  # worksheet['A'] acessa a primeira coluna
                if cell.value == num:
                    linha_encontrada = cell.row
                    break
            
            #____________SE DER ERRADO____________#
            if linha_encontrada == None or coluna_encontrada == None: #SE NÃO ENCONTRAR NADA TENTA EM OUTRA WORKSHEET ALTERNATIVA 
                #inverter a lógica do worksheet
                if self.check == True:
                    percorredor = self.v
                else:
                    percorredor = self.viii
                
                for b in percorredor:
                    if ano in b:
                        actualworksheet = b
                    
                # abrir worksheet
                worksheet = self.workbook[actualworksheet]

                #percorrerworksheet PARA BUSCAR COLUNA E LINHA QUE CORRESPONDEM NA LISTA    
                
                coluna_encontrada = None
                for cell in worksheet[1]:  # worksheet[1] acessa a primeira linha
                    if cell.value == letra:
                        coluna_encontrada = cell.column_letter
                        break
                    
                linha_encontrada = None
                for cell in worksheet['A']:  # worksheet['A'] acessa a primeira coluna
                    if cell.value == num:
                        linha_encontrada = cell.row
                        break
            
            #__________________________#
            valor_celula = worksheet[f'{coluna_encontrada}{linha_encontrada}'].value
            #print(coluna_encontrada,linha_encontrada,valor_celula,actualworksheet)
            
            dif = self.converter(valor_celula) - self.converter(valorlis)
            
            #tentativa de converter formato-
            try:
                valor_celulaf = self.float_to_currency(valor_celula)
            except:
                valor_celulaf = valor_celula
            
            try:
                valor_celulad = self.float_to_currency(self.converter(valorlis))
            except ValueError:
                valor_celulad = valorlis
            
            dic = {'data':info1,'referencia':info2,'valorantigo':valor_celulad,'valornovo':valor_celulaf,'diferenca':dif}
            self.resultado.append(dic)
            
    def converter(self,valor):
        try:
            valor_float = float(valor)
        except:
            # String no formato de moeda
            valor_str = valor
            # Remover o símbolo da moeda
            valor_str = re.sub(r'[^\d,]', '', valor_str)
            # Substituir a vírgula decimal por um ponto
            valor_str = float(valor_str.replace('.', '').replace(',', '.'))
            # Converter para float
            valor_float = float(valor_str)
               
        return valor_float
    
    def float_to_currency(self,value):
        return locale.currency(value, grouping=True)
    
    def returndic(self):
        return self.resultado
    
def user_test():
    caminho = 'C:/Users/ian/Downloads/TABELAS GUIA (2).xlsx'
    dataadm = '12/10/2020'
    dados = [
            {'referencia': '11-V-K', 'valor': '3.261,05', 'data': '01/2019'}, {'referencia': '6-IX-K', 'valor': '3.261,05', 'data': '02/2019'}, {'referencia': '6-IX-K', 'valor': '3.261,05', 'data': '02/2019'}, 
            {'referencia': '6-IX-K', 'valor': '3.261,05', 'data': '03/2019'}, {'referencia': '6-IX-K', 'valor': '3.261,05', 'data': '04/2019'}, {'referencia': '6-IX-K', 'valor': '3.261,05', 'data': '05/2019'}, 
            {'referencia': '6-IX-K', 'valor': '3.261,05', 'data': '06/2019'}, {'referencia': '6-IX-K', 'valor': '3.285,51', 'data': '07/2019'}, {'referencia': '6-IX-K', 'valor': '3.285,51', 'data': '08/2019'}, 
            {'referencia': '6-IX-K', 'valor': '3.285,51', 'data': '09/2019'}, {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '10/2019'}, {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '11/2019'}, 
            {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '12/2019'}, {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '01/2020'}, {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '02/2020'}, 
            {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '03/2020'}, {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '04/2020'}, {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '05/2020'}, 
            {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '06/2020'}, {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '07/2020'}, {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '08/2020'}, 
            {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '09/2020'}, {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '10/2020'}, {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '11/2020'}, 
            {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '12/2020'}, {'referencia': '6-IX-K', 'valor': '3.293,66', 'data': '01/2021'}, {'referencia': '6-IX-L', 'valor': '3.293,66', 'data': '02/2021'}, 
            {'referencia': '6-IX-L', 'valor': '3.293,66', 'data': '03/2021'}, {'referencia': '6-IX-L', 'valor': '3.293,66', 'data': '04/2021'}, {'referencia': '6-IX-L', 'valor': '3.293,66', 'data': '05/2021'}, 
            {'referencia': '6-IX-L', 'valor': '3.293,66', 'data': '06/2021'}, {'referencia': '6-IX-L', 'valor': '3.293,66', 'data': '07/2021'}, {'referencia': '6-IX-L', 'valor': '3.293,66', 'data': '08/2021'}, 
            {'referencia': '6-IX-L', 'valor': '3.293,66', 'data': '09/2021'}, {'referencia': '6-IX-L', 'valor': '3.293,66', 'data': '10/2021'}, {'referencia': '6-IX-L', 'valor': '3.293,66', 'data': '11/2021'}, 
            {'referencia': '6-IX-L', 'valor': '3.859,94', 'data': '12/2021'}, {'referencia': '6-IX-L', 'valor': '3.859,94', 'data': '01/2022'}, {'referencia': '6-IX-L', 'valor': '3.859,94', 'data': '02/2022'}, 
            {'referencia': '6-IX-L', 'valor': '3.859,94', 'data': '03/2022'}, {'referencia': '6-IX-L', 'valor': '4.052,94', 'data': '04/2022'}, {'referencia': '6-IX-L', 'valor': '4.296,12', 'data': '05/2022'}, 
            {'referencia': '6-IX-L', 'valor': '4.768,69', 'data': '06/2022'}, {'referencia': '6-IX-L', 'valor': '4.768,69', 'data': '07/2022'}, {'referencia': '6-IX-L', 'valor': '4.768,69', 'data': '08/2022'}, 
            {'referencia': '6-IX-L', 'valor': '4.768,69', 'data': '09/2022'}, {'referencia': '6-IX-L', 'valor': '4.768,69', 'data': '10/2022'}, {'referencia': '6-IX-L', 'valor': '4.768,69', 'data': '11/2022'}, 
            {'referencia': '6-IX-L', 'valor': '4.768,69', 'data': '12/2022'}, {'referencia': '6-IX-L', 'valor': '4.768,69', 'data': '01/2023'}, {'referencia': '6-IX-L', 'valor': '4.768,69', 'data': '02/2023'}, 
            {'referencia': '6-IX-L', 'valor': '4.768,69', 'data': '03/2023'}, {'referencia': '6-IX-L', 'valor': '4.768,69', 'data': '04/2023'}, {'referencia': '6-IX-L', 'valor': '5.051,47', 'data': '05/2023'}, 
            {'referencia': '6-IX-L', 'valor': '5.051,47', 'data': '06/2023'}, {'referencia': '6-IX-L', 'valor': '5.051,47', 'data': '07/2023'}, {'referencia': '6-IX-L', 'valor': '5.051,47', 'data': '08/2023'}, 
            {'referencia': '6-IX-L', 'valor': '5.051,47', 'data': '09/2023'}, {'referencia': '6-IX-L', 'valor': '5.051,47', 'data': '10/2023'}, {'referencia': '6-IX-L', 'valor': '5.051,47', 'data': '11/2023'}, 
            {'referencia': '6-IX-L', 'valor': '5.051,47', 'data': '12/2023'}
            ]
    
    b = leitortabelaguia(caminho,dados,dataadm)
    print(b.returndic())
#user_test()

class leitordiferencavencimentos:
    def __init__(self,list,dire,direfim,nome,adicionais,**kwargs):
        self.kwargs = kwargs
        self.dic = list 
        self.exceldir = dire
        self.excelsave = direfim
        self.nome = nome
        self.workbook = load_workbook(filename=self.exceldir)
        self.listaadicionais = adicionais
        # Selecionar a aba ativa ou uma específica
        self.sheet = self.workbook.active  # ou workbook['Nome_da_aba']
        
    def data_atual_formatada(self,num):
        
        database = self.kwargs.get('database', None) #DATA MODIFICADA INTENCIONALMENTE
        print(f'database é {database}')
        if database!= None: #SE HOUVER UMA DATA INTENCIONAMENTE MODIFICADA:
            
            data = datetime.strptime(database, "%m/%Y")
            if num == 1: #retorna no formato
                data_formatada = data.strftime("%d de %B de %Y") # Formata a data no formato "02 de janeiro de 2024"
            elif num == 2:
                data_formatada = data.strftime("Atualizado em R$ até: %B de %Y")
        else:
            
            data_hoje = datetime.now()# Obtém a data atual
            if num == 1: #retorna no formato
                data_formatada = data_hoje.strftime("%d de %B de %Y") # Formata a data no formato "02 de janeiro de 2024"
            elif num == 2:
                data_formatada = data_hoje.strftime("Atualizado em R$ até: %B de %Y")
        
        return data_formatada
    
    def inserirdata(self,sheet):
        #INSERIR DATA ATUAL    
        for cell in sheet['K']:
            # Se o valor da célula for igual ao valor a ser substituído
            if cell.value == "datakgy":
                cell.value = f'PALMAS/TO, {self.data_atual_formatada(1)}'
                
            if cell.value == 'datakgx':
                cell.value = f'PALMAS/TO, {self.data_atual_formatada(2)}'
    def inicio(self):                 

        for dic in self.dic:
            
            data = dic['data']
            valorantigo = dic['valorantigo']
            valornovo = dic['valornovo']
            ref = dic['referencia']
            #percorrer planilha
            for per in self.sheet['B']:
                if per.value != None:
                    if isinstance(per.value, datetime):
                        if self.returnformat(per.value) == data:
                            row = per.row
                            self.sheet.cell(row=row, column=4).value = ref
                            self.sheet.cell(row=row, column=5).value = valorantigo
                            self.sheet.cell(row=row, column=6).value = valornovo
             
        #ocultar campos vazios!     
        linhas_para_excluir = []

        for per in self.sheet['C']:  # Itera sobre a coluna C
            if per.value == 'Diferença de Vencimentos':
                celula_e = self.sheet[f'E{per.row}']  # Acessa a célula na coluna E na mesma linha
                if celula_e.value is None or celula_e.value == '':
                    linhas_para_excluir.append(per.row)  # Adiciona a linha à lista de exclusão

        # Exclui as linhas após o loop
        for linha in sorted(linhas_para_excluir, reverse=True):
            self.sheet.row_dimensions[linha].hidden = True
            #self.sheet.delete_rows(linha)
                      
        self.inserirdata(self.sheet)
        self.sheet['C13'] = self.nome #alterar nome!  
        self.workbook.save(self.excelsave)
        
        #adicionar vincendas e adicionais
        self.vincendas()
        self.adicionais()
        
    def vincendas(self):
        
        self.workbook = load_workbook(filename=self.excelsave)
        # Selecionar a aba ativa ou uma específica
        self.sheet = self.workbook.active  # ou workbook['Nome_da_aba']
        
        # Verificar se o valor é 'Vincendas'
        valor_celula = self.sheet['C84'].value
        # Verificar se o valor é 'Vincendas'
        if valor_celula == 'Vincendas':
            #procurar VINCENDAS EM INICIAL
            coluna = 'E'
            inicio = 83
            fim = 16
            #print('Vincendas!')
            # Encontrar o primeiro valor não vazio de baixo para cima
            for row in range(inicio, fim - 1, -1):
                cell = self.sheet[f'{coluna}{row}']
                #print(cell.value,row)
                if cell.value is not None and cell.value != 'R$0,00':
                    
                    self.sheet['J84'] = f'=J{row}'
                    self.sheet['L84'] = f'=L{row}'
                    self.sheet['N84'] = f'=N{row}'
                    
                    self.sheet['I84'] = f'=I{row}*12'
                    self.workbook.save(self.excelsave)
                    break          
        self.workbook.save(self.excelsave)  
        
    def returnformat(self, data):
        try:
            #formato mes/ano
            formato_desejado = data.strftime("%m/%Y")
            return formato_desejado
        
        except ValueError:
            print(f"Data inválida: {data}")      
            return False
    
    def adicionais(self):   
        
        def procurarvalorcelula(caminho,lista, **kwargs):
            
            caminho_arquivo = caminho

            '''
            with xw.App(visible=False) as app:
                wb = app.books.open(caminho_arquivo)
                
                # Forçar o recálculo de todas as fórmulas
                wb.app.api.CalculateFull()
                
                # Salvar o arquivo
                wb.save()
                
                # Fechar o arquivo
                wb.close()
            '''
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

        def porcentageminsalubridade(valor,data):
            planilha = self.kwargs.get('insalubridadeguia', None)
            wb = load_workbook(planilha)
            sheet = wb.active  # Considera a primeira aba como ativa
            # Percorre as células da primeira linha
            for col in range(1, sheet.max_column + 1):
                celula = sheet.cell(row=1, column=col)  # Pega a célula da linha 1
                if str(celula.value) == data:  # Verifica se o valor da célula corresponde ao ano
                    valor_abaixo = sheet.cell(row=2, column=col).value  # Pega o valor na linha 2, mesma coluna
                    #print(f'O valor correspondente ao ano {data} é {valor_abaixo}')
                    break
            valor = valor.replace('.','')
            valor = valor.replace(',','.')
            porcentagem = float(valor)/float(valor_abaixo) 
            if porcentagem < 0.15:
                return 10
            elif porcentagem > 0.151 and porcentagem < 0.30:
                return 20
            elif porcentagem > 0.301:
                return 40
        
        def pegarvalorinsalubridade(data,porcentagem):
            planilha = self.kwargs.get('tabelaguia', None)
            dat = self.kwargs.get('dataadmissao', None)
            ano = dat.split('/')[-1]
            if int(ano) < 2012:
                letra = 'VIII'
            else:
                letra = 'V'
            
            ano = data.split('/')[-1]
            mes = data.split('/')[0]

            if int(mes) < 4:
                ano = int(ano) -1
                if ano < 2019:
                    ano = 2019

            sheet = f'Tabela {letra} {ano}'
            ba = procurarvalorcelula(planilha,['B2'],sheetf = sheet)
            valor = ba[0]
            print(f'ESSE É O VALOR {valor}')
            try:
                valor = float(valor['valor'])/100*int(porcentagem)
                return valor
            except:
                return None
            
        self.decimos = [] #guarda os adicionais de decimos terceiros
        self.ferias = [] #guarda os adicionais de férias
        self.insalubridade = []
        self.noturno = []
        
        lista_filtrada = [d for d in self.listaadicionais if d['valor'] != '0,00']
        
        for a in lista_filtrada:
            
            if a['tipo'] == '13o Salário': #filtrar os décimos terceiros
                data = a['data']
                ano = data.split('/')
                ano = ano[1]
                valor = a['valor']
                valornovo = None 
                tipo = a['tipo']
                for n in self.dic:
                    if n['data'] == f'12/{ano}':
                        valornovo = n['valornovo']
                        break
                if valornovo != None: #tratar exceção de não encontrar
                    dicto = {'data':data,'valorantigo':valor,'valornovo':valornovo,'tipo':tipo} 
                    #print(dicto)
                    self.decimos.append(dicto)
                else:
                    #print(f'except case{data,valor}')
                    pass
            elif 'Adiantamento de 13oSalário' in a['tipo']: #décimo também! porém adiantamento
                data = a['data']
                ano = data.split('/')
                ano = ano[1]
                valor = a['valor']
                valornovo = None 
                
                #tipagem do adiantamento da data
                tipo = a['tipo']
                anoa = tipo.split('(')
                anoa = anoa[1]
                
                for n in self.dic:
                    if n['data'] == f'12/{anoa}':
                        valornovo = n['valornovo']
                        break
                if valornovo != None: #tratar exceção de não encontrar
                    dicto = {'data':data,'valorantigo':valor,'valornovo':valornovo,'tipo':tipo} 
                    #print(dicto)
                    self.decimos.append(dicto)
                else:
                    #print(f'except case{data,valor}')
                    pass
            elif 'Adicional de Férias Retroativo' in a['tipo']:
                pass    
            elif 'Adicional de Férias' in a['tipo']:
                media = [] #vamos pegar todos os valores do ano para fazer a média do quanto deveria receber
                tipo = a['tipo']
                data = a['data']
                ano = data.split('/')
                ano = ano[1]
                valor = a['valor']
                              
                for n in self.dic:
                    if f'/{ano}' in n['data']: # se houver a data do >>ano do adicional de férias<<
                        media.append(n['valorantigo'])
                        
                sum = 0
                for n in media:
                    numb = n.replace('.','')
                    numb = numb.replace(',','.')
                    numb = numb.replace('R$','')
                    sum += float(numb)
                
                if sum != 0:
                    sum = sum/len(media)
                    dicto = {'data':data,'valorantigo':valor,'valornovo':sum,'tipo':tipo}             
                    self.ferias.append(dicto)
                    print(dicto)
            
            elif 'Indenização Insalubridade - SESAU - Retroativo'in a['tipo']:
                data = a['data']
                ano = data.split('/')[1]
                porcentagem = porcentageminsalubridade(a['valor'],ano)
                valor = pegarvalorinsalubridade(data,porcentagem)
                if valor != None:
                    dicto = {'data':data,'valorantigo':a['valor'],'valornovo':valor,'tipo':a['tipo']}        
                    self.insalubridade.append(dicto)
                    print(porcentagem,valor)
                
            elif 'Indenização Insalubridade - SESAU' in a['tipo']:
                data = a['data']
                ano = data.split('/')[1]
                porcentagem = porcentageminsalubridade(a['valor'],ano)
                valor = pegarvalorinsalubridade(data,porcentagem)
                if valor != None:
                    dicto = {'data':data,'valorantigo':a['valor'],'valornovo':valor,'tipo':a['tipo']}  
                    self.insalubridade.append(dicto)
                    #print(porcentagem,valor)
            
            elif 'Diferença de Indenização Trabalho Noturno' in a['tipo']:
                data = a['data']
                cargahoraria = self.kwargs.get('cargahoraria', '180')
                tipo = a['tipo']
                horas = a['tipo'].split('$')[-1]
                
                for n in self.dic:
                    if data in n['data']: # se houver a data do >>ano do adicional de férias<<
                        novovalor = n['valornovo']
                        break
                
                novovalor = str(novovalor)
                     
                novovalor = novovalor.replace('R$','')
                novovalor = novovalor.replace('.','')
                novovalor = novovalor.replace(',','.')
                
                novovalor = float(novovalor)
                    
                print(novovalor)
                
                novovalor = novovalor/float(cargahoraria) # exemplo dividido por 180 que é a carga horária
                novovalor = novovalor/4
                novovalor = novovalor*float(horas)
                
                dicto = {'data':data,'valorantigo':a['valor'],'valornovo':novovalor,'tipo':a['tipo']}  
                self.noturno.append(dicto)
                
                
        self.inseriradicionais()
        
    def inseriradicionais(self):
        
        def inserirdireto(lista,dirplanilha,name):
            print(lista)
            if lista != []: #criar tabela decimo
                workbookcc = load_workbook(dirplanilha)
                sheet = workbookcc.active
                
                for bcoc in lista: #percorrer os adicionais+------------------
                    date = bcoc['data'] 
                    date = date.replace('13/','12/')
                    valorantigo = bcoc['valorantigo']
                    valornovo = bcoc['valornovo']
                    tipo = bcoc['tipo']
                    data_datetime = datetime.strptime(date, '%m/%Y')
                    
                    for row in sheet.iter_rows(min_col=3, max_col=3):
                        
                        cell = row[0]  # A célula na coluna C
                        linha = cell.row
                        
                        if cell.value == 'Diferença de Vencimentos':
                            if data_datetime == sheet[f'B{linha}'].value:
                                
                                sheet[f'E{linha}'].value = valorantigo
                                sheet[f'F{linha}'].value = valornovo
                                sheet[f'C{linha}'].value = tipo
                                break
                            
                for row_num in range(1, 700 + 1):  # +1 porque range() é exclusivo no final//retirar espaços vazios
                    if sheet[f'C{row_num}'].value == 'Diferença de Vencimentos':
                        sheet.row_dimensions[row_num].hidden = True
                        
                self.inserirdata(sheet)
                sheet['C13'] = self.nome #alterar nome!         
                workbookcc.save(self.excelsave.replace('.xlsx',f'{name}.xlsx'))#salvar o local dos adicionais de decimos
                
        dirplanilha = self.kwargs.get('planilhadecorrecao', None) #planilha de correção
        
        inserirdireto(self.ferias,dirplanilha,'adicionalferias')
        inserirdireto(self.decimos,dirplanilha,'decimos')
        inserirdireto(self.insalubridade,dirplanilha,'insalubridade')
        inserirdireto(self.noturno,dirplanilha,'noturno')
        
def user_test2():
    caminho = 'C:/Users/ian/Downloads/local/diferencavencimentospdf.xlsx'
    caminhofim = 'C:/Users/ian/Downloads/local/plan2.xlsx'
    correcao = 'C:/Users/ian/Downloads/local/correcaopdf.xlsx'
    
    tabelaguia = 'C:/Users/ian/Documents/DiasLIMA/servidordiaslima/staticdocs/peticaodesvio/tecenfermagem.xlsx'
    insalubridadeguia = 'C:/Users/ian/Documents/DiasLIMA/servidordiaslima/staticdocs/peticaodesvio/insalubridade.xlsx'
    
    dataadmissao = '20/12/2012'
    
    cargahoraria = '180'
    
    list = [
        {'data': '09/2019', 'referencia': '11-V-K', 'valorantigo': 'R$3.261,05', 'valornovo': 'R$3.405,01', 'diferenca': 143.96000000000004}, 
        {'data': '10/2019', 'referencia': '6-IX-K', 'valorantigo': 'R$3.261,05', 'valornovo': 'R$5.169,06', 'diferenca': 1908.0100000000002}, 
        {'data': '11/2019', 'referencia': '6-IX-K', 'valorantigo': 'R$3.261,05', 'valornovo': 'R$5.169,06', 'diferenca': 1908.0100000000002}, 
        {'data': '12/2019', 'referencia': '6-IX-K', 'valorantigo': 'R$3.261,05', 'valornovo': 'R$5.169,06', 'diferenca': 1908.0100000000002},
        {'data': '01/2020', 'referencia': '6-IX-K', 'valorantigo': 'R$3.261,05', 'valornovo': 'R$5.169,06', 'diferenca': 1908.0100000000002}, 
        {'data': '02/2020', 'referencia': '6-IX-K', 'valorantigo': 'R$3.261,05', 'valornovo': 'R$5.169,06', 'diferenca': 1908.0100000000002}, 
        {'data': '03/2020', 'referencia': '6-IX-K', 'valorantigo': 'R$3.261,05', 'valornovo': 'R$5.169,06', 'diferenca': 1908.0100000000002}, 
    ]
    adicionais = [
                  #{'tipo': 'Adicional de Férias', 'data': '06/2019', 'valor': '1.087,02'}, {'tipo': 'Adicional de Férias', 'data': '07/2019', 'valor': '8,15'}, {'tipo': 'Adicional de Férias Retroativo', 'data': '10/2019', 'valor': '2,72'}, 
                  #{'tipo': '13o Salário', 'data': '13/2019', 'valor': '3.688,24'}, {'tipo': '1028Adiantamento de 13oSalário (2019', 'data': '10/2019', 'valor': '2.846,46'}, {'tipo': 'Adicional de Férias', 'data': '06/2020', 'valor': '1.229,41'},
                  #{'tipo': '13o Salário', 'data': '13/2020', 'valor': '3.688,24'}, {'tipo': '1028Adiantamento de 13oSalário (2020', 'data': '10/2020', 'valor': '3.097,86'}, {'tipo': 'Adicional de Férias', 'data': '08/2021', 'valor': '1.229,41'},
                  #{'tipo': 'Adicional de Férias Retroativo', 'data': '12/2021', 'valor': '36,03'}, {'tipo': '13o Salário', 'data': '13/2021', 'valor': '3.688,24'}, {'tipo': '1028Adiantamento de 13oSalário (2021', 'data': '10/2021', 'valor': '3.097,86'}, 
                  #{'tipo': 'Adicional de Férias', 'data': '06/2022', 'valor': '1.779,99'}, {'tipo': '13o Salário', 'data': '13/2022', 'valor': '5.339,98'}, {'tipo': '13o Salário', 'data': '01/2022', 'valor': '634,12'}, 
                  #{'tipo': '1028Adiantamento de 13oSalário (2022', 'data': '10/2022', 'valor': '4.256,82'}, {'tipo': 'Adicional de Férias', 'data': '05/2023', 'valor': '1.885,55'}, {'tipo': 'Adicional de Férias Retroativo', 'data': '01/2023', 'valor': '16,35'}, 
                  #{'tipo': 'Adicional de Férias Retroativo', 'data': '02/2023', 'valor': '16,32'}, {'tipo': 'Adicional de Férias Retroativo', 'data': '03/2023', 'valor': '16,37'}
                  #{'tipo': 'Indenização Insalubridade - SESAU', 'data': '01/2019', 'valor': '448,98'}, {'tipo': 'Indenização Insalubridade - SESAU', 'data': '03/2019', 'valor': '448,98'}, 
                  #{'tipo': 'Indenização Insalubridade - SESAU', 'data': '05/2019', 'valor': '448,98'}, {'tipo': 'Indenização Insalubridade - SESAU', 'data': '07/2019', 'valor': '448,98'}, 
                  #{'tipo': 'Indenização Insalubridade - SESAU', 'data': '09/2019', 'valor': '448,98'}, {'tipo': 'Indenização Insalubridade - SESAU', 'data': '11/2019', 'valor': '448,98'}, 
                  #{'tipo': 'Indenização Insalubridade - SESAU', 'data': '13/2019', 'valor': '452,34'}, {'tipo': 'Indenização Insalubridade - SESAU - Retroativo', 'data': '11/2019', 'valor': '5,60'},
                  {'tipo': 'Diferença de Indenização Trabalho Noturno $80.0', 'data': '09/2019', 'valor': '557,48'}, {'tipo': 'Diferença de Indenização Trabalho Noturno $88.0', 'data': '10/2019', 'valor': '613,23'}, 
                  {'tipo': 'Diferença de Indenização Trabalho Noturno $88.0', 'data': '11/2019', 'valor': '613,23'}, {'tipo': 'Diferença de Indenização Trabalho Noturno $88.0', 'data': '12/2019', 'valor': '817,64'}, 
                  {'tipo': 'Diferença de Indenização Trabalho Noturno $80.0', 'data': '01/2020', 'valor': '743,31'}, {'tipo': 'Diferença de Indenização Trabalho Noturno $88.0', 'data': '02/2020', 'valor': '847,97'}
                  ] 
    a = leitordiferencavencimentos(list,caminho,caminhofim,'José Boniface',adicionais,planilhadecorrecao=correcao, tabelaguia = tabelaguia, insalubridadeguia = insalubridadeguia,dataadmissao = dataadmissao, cargahoraria = cargahoraria)
    a.inicio()
#user_test2()

class criadorplanilhaprojef:
    def __init__(self,dirplanilha,dirfinal,dic):
        self.dirplanilha = dirplanilha
        self.dirfinal = dirfinal
        self.dic = dic
        self.inicio()
        
    def inicio(self):
        wb = load_workbook(self.dirplanilha)
        ws = wb.active  # Seleciona a planilha ativa
        
        for cell in ws['C']:
            if cell.value == 'Diferença de Vencimentos':
                
                if len(self.dic) != 0:
                    valordic = self.dic.pop(0)
                    
                    linha = cell.row #qual linha está
                    
                    data = datetime.strptime(valordic['data'], "%m/%Y")
                    
                    cellb = ws.cell(row=linha, column=2) #coluna B -> DATA
                    cellb.value = data
                    
                    cellb = ws.cell(row=linha, column=9)
                    cellb.value = valordic['corr']
                    
                    cellb = ws.cell(row=linha, column=11)
                    cellb.value = valordic['juros']
                    

                    cellb = ws.cell(row=linha, column=13)
                    cellb.value = valordic['selic']
                
                else:
                   linha = cell.row 
                   ws.row_dimensions[linha].hidden = True
                   #ws.delete_rows(linha)
                   
        wb.save(self.dirfinal)
def user_test3():
    dic = [
        {'data': '01/2019', 'corr': '1,686939', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '02/2019', 'corr': '1,672224', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '03/2019', 'corr': '1,660929', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '04/2019', 'corr': '1,652831', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '05/2019', 'corr': '1,644444', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '06/2019', 'corr': '1,636914', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '07/2019', 'corr': '1,630717', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '08/2019', 'corr': '1,629577', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '09/2019', 'corr': '1,626973', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '10/2019', 'corr': '1,622592', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '11/2019', 'corr': '1,614841', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '12/2019', 'corr': '1,605689', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '01/2020', 'corr': '1,605689', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '02/2020', 'corr': '1,593736', 'juros': '47,5000%', 'selic': '30,8300%'}, 
        {'data': '03/2020', 'corr': '1,583129', 'juros': '47,0000%', 'selic': '30,8300%'}, 
        {'data': '04/2020', 'corr': '1,572124', 'juros': '46,5000%', 'selic': '30,8300%'}, 
        {'data': '05/2020', 'corr': '1,560731', 'juros': '46,0000%', 'selic': '30,8300%'}, 
        {'data': '06/2020', 'corr': '1,548651', 'juros': '45,5000%', 'selic': '30,8300%'}, 
        {'data': '07/2020', 'corr': '1,539721', 'juros': '45,0000%', 'selic': '30,8300%'}, 
        {'data': '08/2020', 'corr': '1,532518', 'juros': '44,5000%', 'selic': '30,8300%'}, 
        {'data': '09/2020', 'corr': '1,529917', 'juros': '44,0000%', 'selic': '30,8300%'}, 
        {'data': '10/2020', 'corr': '1,527778', 'juros': '43,5000%', 'selic': '30,8300%'}, 
        {'data': '11/2020', 'corr': '1,521843', 'juros': '43,0000%', 'selic': '30,8300%'}, 
        {'data': '12/2020', 'corr': '1,514573', 'juros': '42,5000%', 'selic': '30,8300%'}, 
        {'data': '01/2021', 'corr': '1,508839', 'juros': '42,0000%', 'selic': '30,8300%'}, 
        {'data': '02/2021', 'corr': '1,508839', 'juros': '42,0000%', 'selic': '30,8300%'}, 
        {'data': '03/2021', 'corr': '1,497013', 'juros': '41,5000%', 'selic': '30,8300%'}, 
        {'data': '04/2021', 'corr': '1,497013', 'juros': '41,5000%', 'selic': '30,8300%'}, 
        {'data': '05/2021', 'corr': '1,497013', 'juros': '41,5000%', 'selic': '30,8300%'}
    ]
    dirplanilha = 'C:/Users/ian/Downloads/tabelaficha/vaziapdf.xlsx'
    dirfinal = 'C:/Users/ian/Downloads/tabelaficha/newtable.xlsx'
    criadorplanilhaprojef(dirplanilha,dirfinal,dic)
#user_test3()
    
    