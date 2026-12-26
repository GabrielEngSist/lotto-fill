export const TUTORIAL_PASSOS = [
  {
    titulo: "Escolha o concurso",
    html: `
      <p>As bolinhas coloridas no topo são os concursos da Caixa. Clique em um: Lotofácil, Mega-Sena, Quina…</p>
      <p>A escolhida inverte as cores (fundo colorido, texto branco). As outras ficam com fundo branco e a cor da própria borda.</p>
      <div class="tutorial-exemplo">
        <strong>Exemplo</strong>
        Clique em <b>Lotofácil</b> para marcar 15 números de 01 a 25. Se mudar para Mega-Sena, o carrinho some — os números de um concurso não valem no outro.
      </div>`,
  },
  {
    titulo: "Monte um jogo",
    html: `
      <p>Três jeitos de preencher o volante:</p>
      <ul>
        <li>Clique nas bolinhas até completar a quantidade.</li>
        <li>Digite os números e aperte <b>Marcar</b>.</li>
        <li><b>Surpresinha</b> escolhe ao acaso. Confira e só depois coloque no carrinho.</li>
      </ul>
      <div class="tutorial-exemplo">
        <strong>Exemplo Lotofácil</strong>
        Campo “Dezenas neste jogo” = 15.<br>
        Digite: <code>01 05 07 09 11 12 15 16 18 20 21 22 23 24 25</code> e clique em Marcar.
      </div>
      <p>No Dia de Sorte escolha o mês; na Timemania, o time; na +Milionária, 2 trevos.</p>`,
  },
  {
    titulo: "Coloque no carrinho",
    html: `
      <p>Com o volante completo, clique em <b>Colocar no carrinho</b>. As bolinhas limpam para o próximo jogo. Repita quantas vezes quiser.</p>
      <p>Já tem planilha? Use <b>Importar CSV</b>. O cabeçalho esperado é <code>Jogo, D1, D2, …, Numeros</code> (vírgula ou ponto e vírgula do Excel).</p>
      <div class="tutorial-exemplo">
        <strong>Super Sete e Loteca</strong>
        Não há volante de bolinhas. Importe um CSV ou, se aparecer, use <b>Mais jogos</b>.
      </div>`,
  },
  {
    titulo: "Nome, Teimosinha e cotas",
    html: `
      <ul>
        <li><b>Nome do carrinho</b> — como o favorito aparece no site da Caixa.</li>
        <li><b>Teimosinha</b> — 0 = só este sorteio. 2 = este e os dois seguintes (o preço × 3).</li>
        <li><b>Cotas</b> — só divide o valor na tela. A Caixa cobra o total do grupo.</li>
      </ul>
      <div class="tutorial-exemplo">
        <strong>Exemplo de bolão</strong>
        Dois jogos de Lotofácil (R$ 3,50 cada) = R$ 7,00. Com 2 cotas, cada pessoa fica com <b>R$ 3,50</b>.<br>
        Se Teimosinha = 2, o total vira R$ 21,00 e cada cota R$ 10,50.
      </div>`,
  },
  {
    titulo: "Simule ou baixe a planilha",
    html: `
      <p><b>Simular chances</b> mostra no rodapé o preço e a probabilidade de algum prêmio. Não envia nada à Caixa.</p>
      <p><b>Gerar planilha</b> baixa um CSV para guardar ou reimportar depois.</p>
      <div class="tutorial-exemplo">
        <strong>Completar com surpresinhas</strong>
        No carrinho, informe o teto em reais. Use “Completar até o valor” ou informe a quantidade e use “Completar até a quantidade”. Nascem só jogos simples, sem repetir o que já está no carrinho, e o total não passa do teto.<br>
        “Gerar e colocar” em Mais jogos ainda cria vários volantes de uma vez, com a quantidade de dezenas que você escolher.
      </div>`,
  },
  {
    titulo: "Envie ao site da Caixa",
    html: `
      <p><b>Enviar ao site da Caixa</b> abre o Loterias Online e marca os jogos no carrinho oficial.</p>
      <ul>
        <li>Faça login no site da Caixa no Chrome antes de enviar. O programa reaproveita essa sessão já autenticada.</li>
        <li>Se o macOS bloquear a leitura dos cookies, no Chrome ligue View &gt; Developer &gt; Allow JavaScript from Apple Events e envie outra vez.</li>
        <li>O pagamento (Pix, cartão) é só no site oficial. Este programa não cobra.</li>
        <li>Confira o carrinho no Chrome antes de pagar.</li>
      </ul>
      <div class="tutorial-exemplo">
        <strong>Se algo falhar</strong>
        A caixa preta no rodapé mostra o andamento. Você pode gerar a planilha e tentar de novo.
      </div>`,
  },
  {
    titulo: "Conferir um concurso sorteado",
    html: `
      <p>Na faixa <b>Conferir resultado</b>, informe o número do concurso (ex.: 3230) e clique em <b>Buscar resultado</b>.</p>
      <p>O programa lê as dezenas e o rateio na Caixa. Depois, <b>Conferir jogos</b> cruza com o carrinho e soma os prêmios de cada faixa.</p>
      <div class="tutorial-exemplo">
        <strong>Se a Caixa ainda não publicou</strong>
        O volante amarelo fica livre. Marque o resultado na mão para ver os acertos. Sem rateio, a soma em reais só aparece depois que o concurso for publicado.
      </div>
      <p>Em <b>Estimativa pela média</b>, informe quantos concursos usar. Sem o número do último, o programa lê o concurso mais recente da modalidade e estima o prêmio médio do volante.</p>`,
  },
  {
    titulo: "Como encerrar",
    html: `
      <p><b>Feche esta aba</b> para desligar o aplicativo. Trocar de aba ou atualizar a página (F5) não fecha.</p>
      <p>Passe o mouse (ou toque no <b>?</b>) em qualquer campo para ver a dica daquela função. Este tutorial reabre no botão amarelo <b>Como usar</b>.</p>
      <div class="tutorial-exemplo">
        <strong>Resumo</strong>
        Concurso → volante ou CSV → carrinho → cotas/Teimosinha → simular → enviar → pagar no site da Caixa.
      </div>`,
  },
];
