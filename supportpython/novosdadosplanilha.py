import time
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import StaleElementReferenceException, NoSuchElementException, ElementNotInteractableException,TimeoutException,ElementClickInterceptedException
import PyPDF2
import os


class prowefweb:
    def __init__(self,tempfiles, **kwargs):
        self.tempfiles = tempfiles
        
        self.database = kwargs.get('database',None)
        print(tempfiles)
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
 
    def passpage(self):
        return WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, '/html/body/div[1]/div/div/div[2]/div/div[2]/form/div/div/div/div/div[2]/div[1]/div/table/tbody/tr/td[3]/table/tbody/tr/td[2]/em/button'))).click() #BOTÃO DA CORREÇAÕ MONETÁRIA
    def continueper(self,lista):
        self.lista = lista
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
        self.passpage() #próxima página
        input_box = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'correcao_monetaria'))) #SELECIONAR CRITÉRIO E SUA COMBOBOX
        input_box.send_keys('IPCA-E (2) => ORTN - OTN - BTN - INPC (03/91) - IPCA-E (07/2009 em diante)') #ENVIAR VALORES
        input_box.send_keys(Keys.ENTER) #'CONFIRMAR'
        if self.database != None:
            input_boxer = WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located((By.ID, 'data-atualizacao')))
            input_boxer.clear()
            input_boxer.send_keys(self.database)
            time.sleep(0.5)
        element = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.NAME, 'selic_ec113'))).click() #SELIC A PARTIR DE 2021
        
        print('Parte 2:. Sucesso')

        #3 PARTE -> JUROS MORATÓRIOS
        self.passpage() #próxima página
        if self.lista[3] == 'Cumprimento de sentença':
            element = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//input[@id='juros_moratorios']/following-sibling::img"))).click() #ABRIR COMBOBOX
            element = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, '/html/body/div[4]/div/div[4]'))).click() #SELECIONAR VALOR DE COMBOBOX
            input_box = WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located((By.XPATH, '//*[@id="data_inicio_juros"]')))
            input_box.send_keys(self.lista[4])#iniciodojuros

        print('Parte 3:. Sucesso')
        #4 PARTE - PARTES E PARCELAS
        self.passpage() #próxima página
        element = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Inserir')]"))).click() #ABRIR INSERIR  
        
        label_element1 = WebDriverWait(self.driver, 10).until(EC.visibility_of_element_located((By.NAME, 'nome'))).send_keys(self.lista[1]) #inserir nome do autor
        elements = self.driver.find_elements(By.NAME, 'cpf_cnpj')
        cpf = elements[-1] 
        cpf.send_keys(self.lista[9]) #inserircpf

        #procurando o input
        button = self.driver.find_element(By.XPATH, "//span[text()='Lote']").click() #Clica em lote, a procura se deu por texto 
        campo_data_inicial = self.driver.find_element(By.NAME, 'data_inicial') #Data inicial, a procura se deu por By.NAME
        campo_data_inicial.send_keys(self.lista[5])#Data inicial

        campo_data_final = self.driver.find_element(By.NAME, 'data_final') #Data inicial, a procura se deu por By.NAME
        campo_data_final.send_keys(self.lista[6])#Data final

        # Buscar todos os elementos com a classe específica
        elements = self.driver.find_elements(By.CLASS_NAME, "x-form-text")
        # Iterar sobre os elementos encontrados
        #DESCOBRIMOS QUE O ELEMENTO PROCURADO É O 56! com referência aos valores
        cont = 0
        for element in elements:
            cont +=1 
            if cont == 56:
                if element.is_displayed():  # Verificar se o elemento está visível
                    element.send_keys(self.lista[7]) 
        if self.lista[8] == 'on':
            checkbox = self.driver.find_element(By.XPATH,"//label[contains(text(), 'Duplicar mês de dezembro')]/preceding-sibling::input[@type='checkbox']").click()
        button = self.driver.find_element(By.XPATH, "//button[text()='Incluir Parcela(s)']").click() #Clica em incluir parcela, a procura se deu por texto 
        button = self.driver.find_element(By.XPATH, "//button[text()='Gravar e Voltar']").click() #Clica em gravar e voltar, a procura se deu por texto 
        print('Parte 4:. Sucesso')
        #5 PARTE
        self.passpage() #próxima página
        #6 PARTE
        self.passpage() #próxima página
        #7 PARTE -> EMITIR RELATÓRIO
        self.passpage() #próxima página
        print('Parte 7:. Sucesso')
        element = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Calcular')]"))).click() #GERAR RELATÓRIO
        time.sleep(1.5)
        
#teste desenvolvedor       
def user_test():
    numero_processo ='7218629-30.2024.4.02.3218'
    autor = 'autor'
    reu = 'reu'
    tipo_processo = 'Cumprimento de sentença'
    inicio_juros = '02/2022'
    data_inicial = '10/2018'
    data_final = '09/2024'
    valor_principal = '2700'
    incluir_decimo_terceiro = 'on'
    cpf = '294.197.040-17'
    compilados = [numero_processo,autor,reu,tipo_processo,inicio_juros,data_inicial,data_final,valor_principal,incluir_decimo_terceiro,cpf]
    a = prowefweb(r"C:\Users\ian\Downloads\tabelaficha\\")#database='02/2022')
    a.continueper(compilados)
#user_test()

#_________________________________________EMISSOR_FICHA_PROGRESSÃO_______________________________#
class emissorprogressoes:
    def __init__(self,tempfiles):
        self.tempfiles = tempfiles
        print(tempfiles)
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
        
    def inicio(self,senha,usuario):
        self.usuario = usuario
        self.senha = senha
        #entrando no site
        self.driver.get('https://sistemas.ati.to.gov.br/portal/login/index.xhtml')
        #inserindo as credenciais

        #login
        label_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'login')))
        label_element.send_keys(self.usuario)

        #senha
        label_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'senha')))
        label_element.send_keys(self.senha)

        #botao entrar
        label_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH, '//span[contains(text(), "Entrar")]')))
        label_element.click()
        
        try:
            #botão de progressão funcional
            button = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH, '//*[@title="Visualizar progressão funcional"]')))
            button.click()
        except:
            return 'Erro de Login'
        
        time.sleep(0.5)
        try:
            button = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH, '//span[contains(text(), "Carregar Extrato de Progressões")]')))
            button.click()

        except StaleElementReferenceException: # type: ignore
            button = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH, '//span[contains(text(), "Carregar Extrato de Progressões")]')))
            button.click()
            
        button = WebDriverWait(self.driver, 700).until(EC.presence_of_element_located((By.XPATH, '//span[contains(text(), "Extrato Completo")]')))
        button.click()
        time.sleep(1)
def user_test2():
    # Obtém o caminho completo do arquivo atual

    a = emissorprogressoes(r'C:\Users\ian\Downloads\\')
    a.inicio('19101973','527.901.501-68')
#user_test2()
#_________________________________________EMISSOR_EXTRATO_DE_FICHA_______________________________#

class emissorficha:
    def __init__(self,tempfiles,login,senha,timef):
        self.timef = timef
        self.senha = senha
        self.usuario = login
        self.tempfiles = tempfiles
        options = webdriver.ChromeOptions()
        #options.add_argument("--headless")  # Executa o navegador sem abrir a janela
        options.add_argument("--disable-gpu")  # Desativa a GPU para melhorar a velocidade no modo headless
        options.add_argument("--start-minimized")  # Inicia o navegador minimizado
        options.add_experimental_option('prefs', {
            "download.default_directory": f'{self.tempfiles}',
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": True #It will not show PDF directly in chrome
        })
        self.driver = webdriver.Chrome(options=options)
        self.driver.set_window_position(2560, 0)
       
    def baixarcontracheque(self):
        
        self.driver.get('https://sistemas.ati.to.gov.br/portal/contracheque/index.xhtml')      
                
        for b in range(1,2): #9
            try:
                # Aguarde até que o botão "Carregar Mais" esteja clicável
                botao_carregar_mais = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//span[text()='Carregar Mais']")))
                # Clique no botão
                botao_carregar_mais.click()

                # Aguardar algum tempo para a página carregar o novo conteúdo
                time.sleep(8)
            except:
            # Se o elemento se tornar "stale", ele será capturado novamente na próxima iteração
                time.sleep(0.5)
                print(f"Tentando novamente o clique {b} devido a StaleElementReferenceException")
        
        #aqui vai ser usado o teste de implemento.
        ordem = 1
        mesranges = ['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez']
        for a in mesranges:
            
            self.driver.get('https://sistemas.ati.to.gov.br/portal/contracheque/index.xhtml')   
            
            time.sleep(2)
            try:
                label1 = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH, f"//label[contains(text(), '{a} | {self.tempoatual}')]"))) # Aguardando o label com o texto 'jan | 2023' aparecer
            except TimeoutException:
                continue
            #self.driver.execute_script("arguments[0].scrollIntoView(true);", label1)

            button2 = label1.find_element(By.XPATH, "./following-sibling::button[@title='Visualizar Contracheque']").click()
            
            #tentar baixar no botão clicar
            try:
                botao_baixar = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.ID, "form_1:j_idt100_button"))).click()            
            except:
                try:
                    botao_baixar = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.NAME, "form_1:j_idt100_button"))).click()  
                except ElementClickInterceptedException:
                    close_button = self.driver.find_element(By.CLASS_NAME, 'close-button-class')
                    close_button.click()       
                    botao_baixar = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.NAME, "form_1:j_idt100_button"))).click()  
            time.sleep(1)
            ordem = ordem + 1
    def esperar_apenas_uma_janela(self):
        self.timersleep = 1
        while True:
            # Obtém a lista de janelas abertas
            current_windows = self.driver.window_handles
            # Verifica se o número de janelas abertas é igual a 1
            if len(current_windows) == 1:
                break  # Sai do loop se houver apenas uma janela
            self.timersleep += 1
            print(f'sleeptime -> {self.timersleep}')
            if self.timersleep == 37:
                self.driver.switch_to.window(self.driver.window_handles[-1])

                # Fechar a última aba
                self.driver.close()
                
                self.driver.switch_to.window(self.driver.window_handles[-1])

                self.baixarcontracheque()
                break
            time.sleep(1)  # Espera 1 segundo antes de verificar novamente

    def inicio(self):
        #entrando no site
        self.driver.minimize_window()

        self.driver.get('https://sistemas.ati.to.gov.br/portal/login/index.xhtml')
        #inserindo as credenciais

        #login
        label_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'login')))
        label_element.send_keys(self.usuario)

        #senha
        label_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'senha')))
        label_element.send_keys(self.senha)

        #botao entrar
        label_button = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH, '//span[contains(text(), "Entrar")]')))
        label_button.click()
        time.sleep(2)
        
        tentativas = 0
        
        while True:
            self.driver.get('https://sistemas.ati.to.gov.br/portal/ficha-financeira/index.xhtml')        
            
            current_url = self.driver.current_url
            expected_url = 'https://sistemas.ati.to.gov.br/portal/ficha-financeira/index.xhtml'
            time.sleep(1)
            if current_url != expected_url:
                tentativas = tentativas + 1
                if tentativas == 2:
                    return 'Erro de Login'
            else:
                break
#__________________________COMPLEXO______________________________________________________________________
        
        for ano in self.timef:
            rlabel_ano = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH, '//label[text()="2025"]')))
            rlabel_ano.click()
            
            self.tempoatual = ano #se algo der errado, partimos para contracheque
            
            time.sleep(0.5)
            #____________________________clicar no 2025 para desativar haja vista que o mesmo vem padrão_____________________________
            try:
                label_ano = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH, f"//label[text()='{ano}']")))
                label_ano.click()
            except:
                continue
            time.sleep(0.5)
            try:
                botao_ano = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((By.XPATH, f"//label[text()='{ano}']/ancestor::div[contains(@class, 'ui-accordion-header')]//following-sibling::div[@role='tabpanel']//button"))).click()
            except ElementNotInteractableException:
                time.sleep(1)
                botao_ano = WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((By.XPATH, f"//label[text()='{ano}']/ancestor::div[contains(@class, 'ui-accordion-header')]//following-sibling::div[@role='tabpanel']//button"))).click()
            self.driver.switch_to.window(self.driver.window_handles[0])
            self.esperar_apenas_uma_janela()
            self.driver.get('https://sistemas.ati.to.gov.br/portal/ficha-financeira/index.xhtml')     
#___________________________finalizando__________________________________________________________________#
    def juntar_pdfs_da_pasta(self, output_pdf):
        # Cria um objeto PDF merger
        pdf_merger = PyPDF2.PdfWriter()

        # Lista todos os arquivos na pasta e filtra apenas os PDFs
        arquivos_pdf = [arquivo for arquivo in os.listdir(self.tempfiles) if arquivo.endswith('.pdf')]
        
        # Ordena os arquivos pela data de modificação (mais antigos primeiro)
        arquivos_pdf.sort(key=lambda arquivo: os.path.getmtime(os.path.join(self.tempfiles, arquivo)))

        # Adiciona os arquivos PDFs ao merger na ordem cronológica
        for arquivo in arquivos_pdf:
            caminho_pdf = os.path.join(self.tempfiles, arquivo)
            with open(caminho_pdf, 'rb') as pdf_file:
                pdf_merger.append(pdf_file)

        # Cria o caminho completo para o PDF combinado
        output_path = os.path.join(self.tempfiles, output_pdf)

        # Escreve o PDF combinado em um novo arquivo
        with open(output_path, 'wb') as output_file:
            pdf_merger.write(output_file)
def testemissorficha():
    x = emissorficha(r'C:\Users\ian\Downloads\tempfile','527.901.501-68','19101973',['2020','2021','2022','2023','2025'])
    b = x.inicio()
    print(b)
#testemissorficha()

#__________________________________________EMISSOR DE CONTRACHEQUES_________________________________________________________#
class emissorficha2:
    def __init__(self,tempfiles,login,senha,timef):
        self.timef = timef
        
        self.senha = senha
        self.usuario = login
        self.tempfiles = tempfiles
        options = webdriver.ChromeOptions()
        #options.add_argument("--headless")  # Executa o navegador sem abrir a janela
        options.add_argument("--disable-gpu")  # Desativa a GPU para melhorar a velocidade no modo headless
        options.add_argument("--start-minimized")  # Inicia o navegador minimizado
        options.add_experimental_option('prefs', {
            "download.default_directory": f'{self.tempfiles}',
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": True #It will not show PDF directly in chrome
        })
        self.driver = webdriver.Chrome(options=options)
        self.driver.set_window_position(2560, 0)
        self.mesranges = ['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez']
    
    def inicio(self):

        #entrando no site
        self.driver.minimize_window()

        self.driver.get('https://sistemas.ati.to.gov.br/portal/login/index.xhtml')
        #inserindo as credenciais

        #login
        label_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'login')))
        label_element.send_keys(self.usuario)

        #senha
        label_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'senha')))
        label_element.send_keys(self.senha)

        #botao entrar
        label_button = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH, '//span[contains(text(), "Entrar")]')))
        label_button.click()
        
        tentativas = 0
        time.sleep(2)
        while True:
            self.driver.get('https://sistemas.ati.to.gov.br/portal/contracheque/index.xhtml')        
            
            current_url = self.driver.current_url
            expected_url = 'https://sistemas.ati.to.gov.br/portal/contracheque/index.xhtml'
            time.sleep(1)
            if current_url != expected_url:
                tentativas = tentativas + 1
                if tentativas == 2:
                    return 'Erro de Login'
            else:
                break

        
        for b in range(1,12): #9
            try:
                # Aguarde até que o botão "Carregar Mais" esteja clicável
                botao_carregar_mais = WebDriverWait(self.driver, 12).until(EC.element_to_be_clickable((By.XPATH, "//span[text()='Carregar Mais']")))
                # Clique no botão
                botao_carregar_mais.click()

                # Aguardar algum tempo para a página carregar o novo conteúdo
                time.sleep(8)

            except:
            # Se o elemento se tornar "stale", ele será capturado novamente na próxima iteração
                time.sleep(0.5)
                print(f"Tentando novamente o clique {b} devido a StaleElementReferenceException")
        
        initcheck = False
        fimcheck = False
        for bcg in range(int(self.timef[0]),int(self.timef[1])+1):
            print(bcg)
            for a in self.mesranges:
                print(a)
                #--------------------checagens de mês ano!
                if str(bcg) == self.timef[0]: #se for ano inicial
                       
                    if a == self.timef[2]:
                        initcheck = True
                        
                    elif initcheck == False:
                        continue  
                    
                if str(bcg) == self.timef[1]: #se for ano final
                    if fimcheck == True:
                        continue  
                    elif a == self.timef[3]:
                        fimcheck = True
                 
                #--------------------
                self.driver.get('https://sistemas.ati.to.gov.br/portal/contracheque/index.xhtml')   
                
                time.sleep(2)
                try:
                    label1 = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH, f"//label[contains(text(), '{a} | {bcg}')]"))) # Aguardando o label com o texto 'jan | 2023' aparecer
                except TimeoutException:
                    continue
                #self.driver.execute_script("arguments[0].scrollIntoView(true);", label1)

                button2 = label1.find_element(By.XPATH, "./following-sibling::button[@title='Visualizar Contracheque']").click()
                
                #tentar baixar no botão clicar
                try:
                    botao_baixar = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.ID, "form_1:j_idt100_button"))).click()            
                except:
                    try:
                        botao_baixar = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.NAME, "form_1:j_idt100_button"))).click()  
                    except ElementClickInterceptedException:
                        
                        #aqui iremos tentar clicar várias vezes
                        nmn = 0
                        while nmn < 40:
                            try:
                                close_button = self.driver.find_element(By.CLASS_NAME, 'close-button-class')
                                close_button.click()       
                                botao_baixar = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.NAME, "form_1:j_idt100_button"))).click()
                                nmn = 40  
                            except:
                                time.sleep(0.1)
                                nmn = nmn + 1
                time.sleep(3)
        
        time.sleep(10) 
        
    def juntar_pdfs_da_pasta(self, output_pdf):
        # Cria um objeto PDF merger
        pdf_merger = PyPDF2.PdfWriter()

        # Lista todos os arquivos na pasta e filtra apenas os PDFs
        arquivos_pdf = [arquivo for arquivo in os.listdir(self.tempfiles) if arquivo.endswith('.pdf')]
        
        # Ordena os arquivos pela data de modificação (mais antigos primeiro)
        arquivos_pdf.sort(key=lambda arquivo: os.path.getmtime(os.path.join(self.tempfiles, arquivo)))

        # Adiciona os arquivos PDFs ao merger na ordem cronológica
        for arquivo in arquivos_pdf:
            caminho_pdf = os.path.join(self.tempfiles, arquivo)
            with open(caminho_pdf, 'rb') as pdf_file:
                pdf_merger.append(pdf_file)

        # Cria o caminho completo para o PDF combinado
        output_path = os.path.join(self.tempfiles, output_pdf)

        # Escreve o PDF combinado em um novo arquivo
        with open(output_path, 'wb') as output_file:
            pdf_merger.write(output_file)
   
def user_test3():
    dir = r'C:\Users\ian\Downloads\rikjard\\'
    timef = ['2023','2024']
    a = emissorficha(dir,'527.901.501-68','19101973',timef)
    a.inicio()
    output_pdf = 'pdf_unido.pdf' 
    a.juntar_pdfs_da_pasta(output_pdf)
    print(f'PDFs unidos em {output_pdf}')
#user_test3()

class calculoinicialco:
    def __init__(self,tempfiles,login,senha,timef):
        self.timef = timef
        self.senha = senha
        self.usuario = login
        self.tempfiles = tempfiles
        options = webdriver.ChromeOptions()
        #options.add_argument("--headless")  # Executa o navegador sem abrir a janela
        options.add_argument("--disable-gpu")  # Desativa a GPU para melhorar a velocidade no modo headless
        options.add_argument("--start-minimized")  # Inicia o navegador minimizado
        options.add_experimental_option('prefs', {
            "download.default_directory": f'{self.tempfiles}',
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": True #It will not show PDF directly in chrome
        })
        self.driver = webdriver.Chrome(options=options)
        self.driver.set_window_position(2560, 0)
        self.inicio()
        
    def inicio(self):
        #entrando no site
        self.driver.minimize_window()

        self.driver.get('https://sistemas.ati.to.gov.br/portal/login/index.xhtml')
        #inserindo as credenciais

        #login
        label_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'login')))
        label_element.send_keys(self.usuario)

        #senha
        label_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.NAME, 'senha')))
        label_element.send_keys(self.senha)

        #botao entrar
        label_button = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.XPATH, '//span[contains(text(), "Entrar")]')))
        label_button.click()
        
        self.baixarcontracheque()
    
    def baixarcontracheque(self):
        self.driver.get('https://sistemas.ati.to.gov.br/portal/contracheque/index.xhtml')      
                
        for b in range(1,12): #9
            try:
                # Aguarde até que o botão "Carregar Mais" esteja clicável
                botao_carregar_mais = WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//span[text()='Carregar Mais']")))
                # Clique no botão
                botao_carregar_mais.click()

                # Aguardar algum tempo para a página carregar o novo conteúdo
                time.sleep(8)

            except StaleElementReferenceException:
            # Se o elemento se tornar "stale", ele será capturado novamente na próxima iteração
                print(f"Tentando novamente o clique {b} devido a StaleElementReferenceException")  

#_____________________COMEÇA A PERCORRER_____________________________#
        #aqui vai ser usado o teste de implemento.
        for a in self.timef:
            print(a)
            time.sleep(1)
            self.driver.get('https://sistemas.ati.to.gov.br/portal/contracheque/index.xhtml')      

            labels = self.driver.find_elements(By.XPATH, f"//label[contains(text(), 'dez | {a}')]")

            # Lista para armazenar os XPath dos elementos encontrados
            buttons_list = []

            # Iterar sobre cada elemento encontrado e construir seu XPath
            for i, label in enumerate(labels):
                # Construir o XPath para o botão após o label atual
                button_xpath = f"({f'//label[contains(text(), \'dez | {a}\')]'})[{i + 1}]/following-sibling::button[@title='Visualizar Contracheque']"
                
                try:
                    # Encontrar o botão usando o XPath construído
                    button = self.driver.find_element(By.XPATH, button_xpath)
             
#______________________________SOLUÇÃO LÓGICA: PEGAR O ID DOS BOTÕES E ARMAZENAR_____________________________________________#                       
                    #pegar o ID do elemento  
                    buttonid = button.get_attribute('id')
                    print(buttonid)
                    # Adicionar o botão encontrado na lista
                    buttons_list.append(buttonid)
                
                except Exception as e:
                    print(f"Não foi possível encontrar o botão para o label {i + 1}: {e}")

            # Agora iteramos sobre a lista de botões para clicar em cada um
            for botao1 in buttons_list:

                time.sleep(3)
                botaox = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.ID, botao1)))#.click()
                self.driver.execute_script("arguments[0].click();", botaox)
                try:
                    span_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.ID, "form_1:j_idt100_menuButton"))).click()
                except:
                    time.sleep(3)
                    span_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.ID, "form_1:j_idt100_menuButton"))).click()
                
                try:
                    span_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.ID, "form_1:j_idt101"))).click()
                except:
                    time.sleep(3)
                    span_element = WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.ID, "form_1:j_idt101"))).click()
                    
                # Clique no botão]
                time.sleep(1)
                self.driver.back()
                time.sleep(1)
        time.sleep(4)
    def juntar_pdfs_da_pasta(self, output_pdf):
        # Cria um objeto PDF merger
        pdf_merger = PyPDF2.PdfWriter()

        # Lista todos os arquivos na pasta e filtra apenas os PDFs
        arquivos_pdf = [arquivo for arquivo in os.listdir(self.tempfiles) if arquivo.endswith('.pdf')]
        
        # Ordena os arquivos pela data de modificação (mais antigos primeiro)
        arquivos_pdf.sort(key=lambda arquivo: os.path.getmtime(os.path.join(self.tempfiles, arquivo)))

        # Adiciona os arquivos PDFs ao merger na ordem cronológica
        for arquivo in arquivos_pdf:
            caminho_pdf = os.path.join(self.tempfiles, arquivo)
            with open(caminho_pdf, 'rb') as pdf_file:
                pdf_merger.append(pdf_file)

        # Cria o caminho completo para o PDF combinado
        output_path = os.path.join(self.tempfiles, output_pdf)

        # Escreve o PDF combinado em um novo arquivo
        with open(output_path, 'wb') as output_file:
            pdf_merger.write(output_file)
        
            
def user_test4():
    dir = r'C:\Users\ian\Downloads\table\\'
    anos = ['2021']
    a = calculoinicialco(dir,'527.901.501-68','19101973',anos)
    output_pdf = 'pdf_unido.pdf' 
    a.juntar_pdfs_da_pasta(output_pdf)
    print(f'PDFs unidos em {output_pdf}')
#user_test4()