from PyPDF2 import PdfReader # type: ignore
import re
from datetime import datetime,timedelta
class pdf:
    def __init__(self,caminho,keywords,bc):
        self.palavras = keywords
        self.caminho = caminho
        self.livro = []
        self.anoprocura = re.compile(r'\b(\d{4})\b')
        self.dicionario = {}
        self.pages = bc
        self.datadmissaovar = False
        
        self.cargahoraria = '@180@'
        self.meses = {'Janeiro': '01', 'Fevereiro': '02', 'Março': '03', 'Abril': '04', 'Maio': '05', 'Junho': '06', 'Julho': '07', 'Agosto': '08', 'Setembro': '09', 'Outubro': '10', 'Novembro': '11', 'Dezembro': '12'}
        
        self.adicionais = [] # ADICIONAIS DE 13° SALÁRIO E FÉRIAS
        self.lerpdf()
    
    def procurarcargahoraria(self):
        texto = self.text.split('\n')
        for a in range(0,len(texto)):
            if 'Dt. Base Férias.....:' in texto[a]:
                self.cargahoraria = texto[a].split(':')[-1]
                break
        
    def checkfloat(self,num):
        try:
            float(num)
            return num
        except:
            return None
        
    def procuraradicionais2(self): #procurar adicionais em contracheque
        texto = self.text.split('\n')
        indexx = len(texto)
        data = texto[8].split(' ')
        data = data[-1]
    
        # Separando o mês e o ano
        try:
            self.messd, self.anosd = data.split('/')
        except:
            pass
        # Convertendo o mês para o formato numérico
        mes_numero = self.meses.get(self.messd)
        
        data = f'{mes_numero}/{self.anosd}'
        for a in range(0,indexx):
            #print(f'linha {a} - {texto[a]}')
            
            if 'Diferença de Adicional de Férias' in texto[a]:
                line = texto[a].split(' ')
                valor = line[-1]
                if valor != '180':
                    dic = {'data':data,'tipo':'Diferença de Adicional de Férias','valor':valor}
                    self.adicionais.append(dic)
                
            if 'Diferença de 13o Salário ' in texto[a]:
                line = texto[a].split(' ')
                valor = line[-1]
                if valor != '180':
                    dic = {'data':data,'tipo':'Diferença de 13o Salário ','valor':valor}
                    self.adicionais.append(dic)

            if 'Indenização Trabalho Noturno - SESAU' in texto[a]:
                print(texto[a])
                line = texto[a].split(' ')
                if 'Hora(s)' in line:
                    indice = line.index('Hora(s)')
                    horas = line[indice-1]
                    valor = line[-1]
                    if valor != '180':
                        dic = {'data':data,'tipo':f'Diferença de Indenização Trabalho Noturno ${horas}','valor':valor}
                        self.adicionais.append(dic)
                else:
                    print('Elemento "horas" não encontrado.')
                    
    def procuraradicionais1(self,datac): #procuraradicionais em ficha financeira
        texto = self.text.split('\n')
        indexx = len(texto)
        
        for a in range(0,indexx):
            #print(f'linha {a} - {texto[a]}')
            
            #adicional de férias
            if 'Adicional de Férias' in texto[a]:
                
                line = texto[a].split(' ')
                
                #print(line)

                # aqui vamos tratar o adicional de férias retroativo e o comum, o retroativo tem essa quebra de linha
                
                if len(line) < 6:
                    #adicional ferias retroativo
                    newline = f'{texto[a]} {texto[a+1]}'
                    newline = newline.split('Retroativo')
                    newline = newline[1]
                    newline = newline.split(' ')
                    count = 1
                    #print(newline)
                    for cx in newline:
                        if cx != '180':
                            if count <10:
                                data = f'0{count}'
                            else:
                                data = count
                            dic = {'tipo':'Adicional de Férias Retroativo','data':f'{data}/{datac}','valor':cx}
                            #print(dic)
                            count += 1
                            self.adicionais.append(dic)             
                            
                #adicional ferias comum
                else:
                    line = line[4:]
                    #print(line)
                    count = 1
                    for nm in line:
                        if count < 10:
                            data = f'0{count}'
                        else:
                            data = count

                        if nm != '180':
                            dic = {'tipo':'Adicional de Férias','data':f'{data}/{datac}','valor':nm}
                            count += 1
                            self.adicionais.append(dic)
            
            #13° salário retroativo e normal
            if '13o Salário' in texto[a]:  
                line = texto[a].split(' ')
                
                if 'Retroativo' in texto[a]: #se for retroativo
                    line = line[5:]
                else:
                    line = line[3:]
                    
                while '180' in line:
                    line.remove('180')
                    
                if not 'IRPF' in texto[a]:
                    count = 1
                    for nm in line:
                        if count < 10:
                            data = f'0{count}'
                        else:
                            data = count
                        dic = {'tipo':'13o Salário','data':f'{data}/{datac}','valor':nm}
                        count += 1
                        self.adicionais.append(dic)
                   
            #Adiantamento de 13o -> quebra de linha
            if 'Adiantamento de 13o' in texto[a]: 
                line = f'{texto[a]}{texto[a+1]}'.split(')')
                tipo = line[0]
                line = line[1].split(' ')
                #print(line)
                count = 1
                for nm in line:
                    if count < 10:
                        data = f'0{count}'
                    else:
                        data = count
                    dic = {'tipo':tipo,'data':f'{data}/{datac}','valor':nm}
                    count += 1
                    self.adicionais.append(dic)
    
            if 'Insalubridade - SESAU' in texto[a]:
                if 'Retroativo' in texto[a+1]:
                    line = f'{texto[a]}{texto[a+1]}'.split('Retroativo')
                    tipo = f'Indenização {line[0]} Retroativo'
                    line = line[1].split(' ')
                    #print(line)
                    count = 1
                    for nm in line:
                        if count < 10:
                            data = f'0{count}'
                        else:
                            data = count
                        dic = {'tipo':tipo,'data':f'{data}/{datac}','valor':nm}
                        if nm != '180' and nm != '40%' and nm != '180h':
                            count += 1
                            self.adicionais.append(dic)
                else:
                    line = f'{texto[a]}'.split('SESAU')
                    tipo = f'Indenização {line[0]}SESAU'
                    line = line[1].split(' ')
                    count = 1
                    for nm in line:
                        if count < 10:
                            data = f'0{count}'
                        else:
                            data = count
                        dic = {'tipo':tipo,'data':f'{data}/{datac}','valor':nm}
                        if nm != '180' and nm != '40%' and nm != '180h':
                            count += 1
                            self.adicionais.append(dic)
    def lerpdf(self):
        with open(self.caminho, 'rb') as file:
            reader = PdfReader(file)
            for a in range(self.pages[0]-1,self.pages[1]):
#ABRINDO PÁGINA --------------------------------------------- ABRINDO PÁGINA ---------------------------------------------            
                # Seleciona a página que você deseja ler (por exemplo, página 0)
                page_number = a
                #print(page_number)
                page = reader.pages[page_number]
                #print(a) #descobre em que página deu erro
                # Extrai o texto da página
                self.text = page.extract_text()
                
                #Procurar o ano
                cont = 0    
                
                texto_split = self.text.split('\n')                
                
                #print(texto_split) #mostra o texto
                if len(texto_split) < 7:
                    #print('página vazia')
                    pass
# CHECA SE A PÁGINA É VAZIA                
                else:
#FICHA TIPO MODELO 1 --------------------------------------------- FICHA TIPO MODELO 1 ---------------------------------------------DEMONSTRATIVO DE PAGAMENTO -> CONTRACHEQUE
                    if texto_split[0] == "DEMONSTRATIVO DE PAGAMENTO":
                        already_find = []                
                        
                        #procura data
                        ano = False
                        if texto_split[8]:
                            ano_line = texto_split[8].split(" ")
                            anomes = ano_line[-1]
                            anomes2 = anomes.split("/")
                            if len (anomes2) > 1:
                                anof = anomes2[1] #setar mes
                                mesf = anomes2[0] #setar ano
                                ano = anof
                            else:
                                ano = False

                        self.procuraradicionais2() #Procura adicionais nos contra cheques
                        
                        if ano == False:
                            pass
                        else:
                            
                            #procura data admissão
                            self.datadmissao1(texto_split[16])
                            
                            
                            if not 'nome' in self.dicionario:
                                self.dicionario.update({'nome':texto_split[9]})
                                #procura e seta nome da pessoa
            
                            for line in texto_split:
                                
                                #print(f'linha:{cont} -> {line}')
                                
                                cont += 1
                                provisorio = self.palavras
                                for palavra in provisorio:
                                    if palavra in already_find:
                                        pass
                                    else:
                                        #tratamento para diferenciar vencimento, de outros tipos de vencimento
                                        if palavra == 'Vencimento': # 1° exceção -> vencimento
                                            if palavra in line:
                                                if 'Vencimento - Retroativo' in line:
                                                    pass
                                                elif 'Total de Vencimentos:' in line:
                                                    pass
                                                elif 'Diferença de Vencimento' in line:
                                                    pass
                                                else:
                                                    x = self.tratamento(line)
                                                    self.atualizardicionario1(ano,palavra,x)
                                                    already_find.append(palavra)
                                        #else CASE
                                        else:
                                            if palavra in line:
                                                x = self.tratamento(line)
                                                self.atualizardicionario1(ano,palavra,x)      
                                                already_find.append(palavra)
                        
                        
#FICHA TIPO MODELO 2  --------------------------------------------- FICHA TIPO MODELO 2 ---------------------------------------------
                    else:
                        
                        if self.cargahoraria == '@180@': #se não houver carga horária, crie função para busca-lá
                            self.procurarcargahoraria() 
                            
                        #Procura o nome
                        if not 'nome' in self.dicionario:
                            a = [item for item in texto_split if 'Nome...........' in item]
                            if a != []:
                                linename = a[0]
                                linename = linename.split(' ')
                                linename.pop(0)
                                resultado1 = ' '.join(linename)
                                resultado2 = re.sub(r'[0-9/]', '', resultado1)
                                self.dicionario.update({'nome':resultado2})
                                
                        #Procura cargo 
                        a = [item for item in texto_split if 'Cargo Efetivo...' in item]
                        if a != []:
                            linename = a[0]
                            linename = linename.split('........:')  
                            linename = linename[-1]
                            self.profissao = linename.strip()       
                        
                        #procura a data de admissão
                        if len(texto_split) > 28:
                            self.datadmissao2(texto_split[29])
                            self.datadmissao2(texto_split[30])

                        #Procura ano       
                        ano = False
                        for match in self.anoprocura.findall(texto_split[7]):
                            if int(match) > 1900 and int(match)<2030:  # Assume que anos válidos são maiores que 1900
                                ano = match
                                self.lastano = ano
                                break
                        
                        #importante!
                        self.procuraradicionais1(self.lastano) #PROCURAR ADICIONAIS DE 13° SALÁRIO E FÉRIAS E JÁ JOGA O ÚLTIMO ANO ANALISADO

                        
                        if ano == False:
                            pass
                        else:
                            for line in texto_split:
                                
                                #print(f'linha:{cont} -> {line}') #printar linhas da página
                                
                                cont += 1
                                for palavra in self.palavras:
                                    #tratamento para diferenciar vencimento, de outros tipos de vencimento
                                    if palavra == 'Vencimento': # 1° exceção -> vencimento
                                        if palavra in line:
                                            if 'Vencimento - Retroativo' in line:
                                                pass
                                            elif 'Total de Vencimentos' in line:
                                                pass
                                            else:
                                                x = self.tratamento(line)
                                                self.atualizardicionario(ano,palavra,x)
                                                
                                    #else CASE
                                    else:
                                        if palavra in line:
                                            x = self.tratamento(line)
                                            self.atualizardicionario(ano,palavra,x) 
#________________________SUPORTE____________________________________________________________________________________         
    def atualizardicionario(self,ano,palavra,x):
        autlist = []
        for a in x:
            autlist.append(a)
        self.dicionario[ano] = {palavra:autlist}
            
    def atualizardicionario1(self, ano, palavra, x):
        if ano in self.dicionario:
            if palavra in self.dicionario[ano]:
                self.dicionario[ano][palavra].append(x[-1])
            else:
                self.dicionario[ano][palavra] = [x[-1]]
        else:
            self.dicionario[ano] = {palavra:[x[-1]]}

    def checkint(self,num):
            try:
                int(num)
                return True
            except:
                return False       
    def tratamento(self,line):
        line_sp = line.split(" ")
        
        if self.checkint(line_sp[0]) is True:
            line_sp.pop(0)
            
        lista_sem_letras = [re.sub(r'[a-zA-Z:$]', '', palavra) for palavra in line_sp]
        
        line_sp = []
        for a in lista_sem_letras:
            if a != '180' and a !='':
                line_sp.append(a)
        return line_sp
    def retornalista(self):
        return self.dicionario
    
    def datadmissao2(self,var):
        # Regex para o formato DD/MM/AAAA
        padrao = r'^\d{2}/\d{2}/\d{4}$'    
        if re.match(padrao, var):
            self.datadmissaovar = var
            
    def datadmissao1(self, texto):
        # Expressão regular para encontrar a data no formato DD/MM/AAAA
        padrao = r'(\d{2}/\d{2}/\d{4})'
        # Usando re.search para encontrar a primeira ocorrência da data
        correspondencia = re.search(padrao, texto)
        if correspondencia:
            self.datadmissaovar = correspondencia.group(0)
            
    def retornadataadmissao(self):
        return self.datadmissaovar
#___________________________________TESTE DE CONTROLE________________________________________#
def user_test1():
    caminho = 'C:/Users/ian/Downloads/rijm/pdfunido-28.pdf'
    inicio_fim = [1,1]
    c = pdf(caminho,['Total de Vencimentos'],inicio_fim)
    #print(c.retornalista())
    #print(c.retornadataadmissao())
    print(c.adicionais)   
#user_test1()   
    

#_____________________________________________________LEITOR DE EXTRATO DE PROGRESSÃO_____________________________________________________#
class pdf2:
    def __init__(self,caminho):
        self.caminho = caminho
        self.start()
    def start(self):
        with open(self.caminho, 'rb') as file:
            reader = PdfReader(file)
            for page_num in range(len(reader.pages)):
                count = 0 #count apoio
#_________________________________________________________COMEÇOU O LEITOR PÁGINA_______________________________________#
                linhas = []
                
                page = reader.pages[page_num]
                texto = page.extract_text()  # Extrair texto da página
                
                print(f'Página:{page_num}')
                
                if len(texto.split('\n')) > 7:
                    text_sp = texto.split('\n')
                    
                    for a in text_sp:
                        #print(f'linha {count} - >{a}') #mostrarlinhas
                        count += 1
                        a_b = a.split(" ")
                        if a_b[0] == 'PROGRESSAO' or a_b[0] == 'REPOSICIONAMENTO' or a_b[0] == 'ALTERAÇÃO':
                            if len(a) < 50:
                                linhas.append(f'{a}{text_sp[count]}')
                            else:
                                linhas.append(a)
    #________________________________________________________FILTRA AS PROGRESSÕES_____________________________________________

                    pattern = r'(\d{1,2}-[A-Z]{1,3}-[A-Z])\D*(\d{2}/\d{2}/\d{4})'

                    # Listas para armazenar referências e datas
                    referencias = []
                    datas = []
                    
                    # Percorrer cada linha e aplicar a regex
                    for linha in linhas:
                        #print(linha)
                        matches = re.findall(pattern, linha)
                        for match in matches:
                            referencias.append(match[0])
                            datas.append(match[1])

                    # Exibir os resultados

                    # Associar datas com referências
                    associacoes = [{"referencia": ref, "data": datetime.strptime(data, '%d/%m/%Y').strftime('%m/%Y')} for ref, data in zip(referencias, datas)]

                    # Ordenar as associações por data
                    associacoes_ordenadas = sorted(associacoes, key=lambda x: datetime.strptime(x["data"], '%m/%Y'))

                    # Exibir os resultados
                    #for associacao in associacoes_ordenadas:                    
                    self.resultado = self.meses_intermediarios(associacoes_ordenadas) 
                
                    
    def meses_intermediarios(self,associacoes):
        resultado = []
        data_atual = datetime.now()

        for i in range(len(associacoes) - 1):
            ref_atual = associacoes[i]['referencia']
            data_inicial = datetime.strptime(associacoes[i]['data'], '%m/%Y')
            data_proxima = datetime.strptime(associacoes[i + 1]['data'], '%m/%Y')

            # Adicionar a referência atual
            resultado.append({"referencia": ref_atual, "data": data_inicial.strftime('%m/%Y')})

            # Adicionar meses intermediários com a referência atual
            while data_inicial < data_proxima:
                # Adicionar um mês
                if data_inicial.month == 12:
                    data_inicial = datetime(data_inicial.year + 1, 1, 1)
                else:
                    data_inicial = datetime(data_inicial.year, data_inicial.month + 1, 1)
                
                # Adicionar ao resultado se for antes da próxima data
                if data_inicial < data_proxima:
                    resultado.append({"referencia": ref_atual, "data": data_inicial.strftime('%m/%Y')})

        # Adicionar a última referência
        ultima_referencia = associacoes[-1]['referencia']
        ultima_data = datetime.strptime(associacoes[-1]['data'], '%m/%Y')
        resultado.append({"referencia": ultima_referencia, "data": ultima_data.strftime('%m/%Y')})

        # Adicionar meses até a data atual com a última referência
        while ultima_data < data_atual:
            # Adicionar um mês
            if ultima_data.month == 12:
                ultima_data = datetime(ultima_data.year + 1, 1, 1)
            else:
                ultima_data = datetime(ultima_data.year, ultima_data.month + 1, 1)
            
            # Adicionar ao resultado se for antes da data atual
            if ultima_data <= data_atual:
                resultado.append({"referencia": ultima_referencia, "data": ultima_data.strftime('%m/%Y')})

        return resultado

    def returnresultado(self):
        return self.resultado            
def user_test2():
    caminho = 'C:/Users/ian/Downloads/rikjard/Extrato de Progressao.pdf'
    c = pdf2(caminho)
    print(c.returnresultado())
#user_test2()

class leitorprojef:
    def __init__(self,dir):
        self.caminho = dir
        self.inicio()
    def inicio(self):
        self.conteudo = []
        with open(self.caminho, 'rb') as file:
            reader = PdfReader(file)
            
            for page_num in range(len(reader.pages)):
                count = 0 #count apoio
                
                page = reader.pages[page_num]
                texto = page.extract_text()  # Extrair texto da página
                #print(texto.split('\n'))
                for a in texto.split('\n'):
                    b = a.split(' ')
                    #aqui estamos procurando os dados corelacionados ao que queremos, Coef. Corr. Monetária/ Juros/Selic
                    print(f'linha: {count} - texto: {b}') #mostrar elementos não filtrados e suas linhas
                    count = count + 1
                    try:
                        int(b[0])
                        if len(b[1]) == 5:
                            xt = b[2].replace(',','.')
                            float(xt)
                            xt = b[3].replace(',','.')
                            float(xt)
                            #print(b) - mostrar elementos capturados
                            date = b[1].split('/')
                            data = f'{date[0]}/20{date[1]}'
                            
                            dic = {'data':data,'corr':b[3],'juros':b[5],'selic':b[7]}
                            self.conteudo.append(dic)
                    except:
                        pass
    def returnconteudo(self):
        return self.conteudo
    
def user_test3():
    dir = f'C:/Users/ian/Downloads/rikjard/projefweb.pdf'
    c = leitorprojef(dir)
    print(c.returnconteudo())
#user_test3()