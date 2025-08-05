from PyPDF2 import PdfReader # type: ignore
from datetime import datetime

class pdfPROJETO2:
    def __init__(self,caminho):
        self.caminho = caminho
        self.dic = []
        
    def inicio(self):
        with open(self.caminho, 'rb') as file:
            reader = PdfReader(file)
            
            for page_num in range(len(reader.pages)):
                linhas = []
                page = reader.pages[page_num]
                texto = page.extract_text()  # Extrair texto da página
                b = texto.split('\n')
                cont = 0
                
                for a in b:
                    
                    if "Abono de Permanência" in a:
                        
                        linha = a.split('-')
                        linhato = {'tipo':linha[0],'data':linha[1],'valor':linha[2]}
                        self.dic.append(linhato)
                        
                    elif "Vencimento" in a:
                                                
                        linha = a.split('-')
                        linhato = {'tipo':linha[0],'data':linha[1],'valor':linha[2]}
                        self.dic.append(linhato)
                        
                    elif 'Adicional de Férias' in a or 'Adicional de Férias Coletivas' in a:
                        
                        linha = a.split('-')
                        linhato = {'tipo':linha[0],'data':linha[1],'valor':linha[2]}
                        self.dic.append(linhato)
                     
                    elif "13o Salário" in a:
                        
                        y = a
                        
                        if y.count('-') < 2:
                            y = y.replace('12/12','-')
                        
                        linha = y.split('-')
                        
                        linhato = {'tipo':linha[0],'data':linha[1],'valor':linha[2].strip()}
                        self.dic.append(linhato)      
                        
    # Função para converter data para o formato datetime
    def converter_data(self,data_str):
        return datetime.strptime(data_str.strip(), '%m/%Y')

    def tratar(self):
    # Ordenar a lista por data
        self.dic.sort(key=lambda x: self.converter_data(x['data']))
        
    def Rdic(self):
        print(self.dic)
        self.tratar()
        return self.dic
                
def usertestx():
    caminho = 'C:/Users/ian/Downloads/table/pdf_unido.pdf'
    b = pdfPROJETO2(caminho)
    b.inicio()
    for a in b.Rdic():
        print(a)