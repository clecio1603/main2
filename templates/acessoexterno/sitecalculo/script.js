document.addEventListener('DOMContentLoaded', function() {
    // Variáveis globais
    const calcularBtn = document.getElementById('calcular');
    const resultadoDiv = document.getElementById('resultado');
    const faqItems = document.querySelectorAll('.faq-item');
    const menuMobile = document.querySelector('.menu-mobile');
    const nav = document.querySelector('.nav');
    
    // Inicialização
    inicializarEventos();
    
    // Função para inicializar todos os eventos
    function inicializarEventos() {
        // Evento para calcular horas extras
        if (calcularBtn) {
            calcularBtn.addEventListener('click', calcularHorasExtras);
        }
        
        // Eventos para os itens do FAQ
        faqItems.forEach(item => {
            const question = item.querySelector('.faq-question');
            question.addEventListener('click', () => {
                toggleFaqItem(item);
            });
        });
        
        // Evento para menu mobile
        if (menuMobile) {
            menuMobile.addEventListener('click', toggleMobileMenu);
        }
    }
    
    // Função para calcular horas extras
    function calcularHorasExtras() {
        let valorTotal = 0; // Variável para acumular o valor total
        let totalHorasExtrasGeral = 0; // Variável para acumular o total de horas extras para todos os anos
        let resultadosAnuais = ''; // Variável para acumular os resultados de cada ano
    
        // Iterar sobre cada ano
        for (let ano = 2020; ano <= 2025; ano++) {
            // Obter valores dos inputs para cada ano
            const cargaHoraria = parseFloat(document.getElementById(`carga-horaria-${ano}`).value);
            const remuneracao = parseFloat(document.getElementById(`remuneracao-${ano}`).value);
            const sabados = parseInt(document.getElementById(`sabados-${ano}`).value);
    
            // Validar inputs
            if (isNaN(cargaHoraria) || isNaN(remuneracao) || isNaN(sabados)) {
                alert('Por favor, preencha todos os campos com valores numéricos válidos.');
                return;
            }
    
            if (cargaHoraria <= 0 || remuneracao <= 0 || sabados <= 0) {
                alert('Todos os valores devem ser maiores que zero.');
                return;
            }
    
            // Calcular valor da hora normal
            const horasTrabalhadasPorMes = cargaHoraria * 4.5;
            const valorHoraNormal = remuneracao / horasTrabalhadasPorMes;
    
            // Calcular valor da hora extra (50% a mais)
            const valorHoraExtra = valorHoraNormal * 1.5;
    
            // Calcular total de horas extras (8 horas por sábado)
            const totalHorasExtras = sabados * 8;
    
            // Acumular o valor total
            valorTotal += valorHoraExtra * totalHorasExtras;
    
            // Acumular o total de horas extras gerais
            totalHorasExtrasGeral += totalHorasExtras;
    
            // Adicionar o resultado do ano à variável resultadosAnuais
            resultadosAnuais += `
            <div class="resultado-item" style="background-color: #1a2b4a; padding: 15px; margin-bottom: 20px; border-radius: 8px;">
                <h4 style="color: #f39c12; font-size: 1.3rem; margin-bottom: 10px;">Ano ${ano}</h4>
                <p><strong>Valor da hora normal:</strong> ${valorHoraNormal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })}</p>
                <p><strong>Valor da hora extra (50%):</strong> ${valorHoraExtra.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })}</p>
                <p><strong>Total de horas extras:</strong> ${totalHorasExtras}h</p>
                <p><strong>Valor total ${ano}:</strong> ${(valorHoraExtra * totalHorasExtras).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })}</p>
            </div>
            `;
        }
    
        // Exibir os resultados individuais de cada ano
        document.getElementById('resultados-anuais').innerHTML = resultadosAnuais;
    
        // Exibir o valor total a ser recebido
        document.getElementById('valor-total').textContent = valorTotal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
    
        // Exibir o total de horas extras de todos os anos
        document.getElementById('total-horas').textContent = `${totalHorasExtrasGeral}h`;
    
        // Esconder os formulários de input
        const inputsDiv = document.querySelector('.calculadora-form');
        inputsDiv.style.display = 'none'; // Esconde os inputs após o cálculo
    
        // Mostrar div de resultado
        const resultadoDiv = document.getElementById('resultado');
        resultadoDiv.style.display = 'block';
    
        // Scroll suave até o resultado
        setTimeout(() => {
            resultadoDiv.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }, 1);
    }
    
    
    // Função para alternar a visibilidade dos itens do FAQ
    function toggleFaqItem(item) {
        // Fechar todos os outros itens
        faqItems.forEach(faqItem => {
            if (faqItem !== item && faqItem.classList.contains('active')) {
                faqItem.classList.remove('active');
                const toggle = faqItem.querySelector('.faq-toggle i');
                toggle.className = 'fas fa-plus';
            }
        });
        
        // Alternar o item atual
        item.classList.toggle('active');
        const toggle = item.querySelector('.faq-toggle i');
        
        if (item.classList.contains('active')) {
            toggle.className = 'fas fa-minus';
        } else {
            toggle.className = 'fas fa-plus';
        }
    }
    
    // Função para alternar o menu mobile
    function toggleMobileMenu() {
        nav.classList.toggle('active');
        
        if (nav.classList.contains('active')) {
            nav.style.display = 'block';
            setTimeout(() => {
                nav.style.opacity = '1';
            }, 10);
        } else {
            nav.style.opacity = '0';
            setTimeout(() => {
                nav.style.display = 'none';
            }, 300);
        }
    }

});
