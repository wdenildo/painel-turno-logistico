# Painel de Gestão de Turno Logístico

> **Dados simulados: os números deste painel são gerados por código para demonstração e não representam nenhuma empresa.**

![Topo do Painel de Controle Logístico, turno da manhã, com os indicadores, o status das docas e o estoque da curva A](docs/painel.png)

Painel em Python com Streamlit para acompanhar um turno de uma operação de expedição. Ele não se conecta a nenhum sistema: tudo o que aparece na tela é gerado pelo próprio código.

## O que o painel mostra

- **Indicadores do turno:** OTIF, volume expedido em relação ao planejado, pedidos na fila, erros de inventário e faltas da equipe.
- **Docas e transportadoras:** status de 10 docas (carregando, aguardando, atrasada ou livre) com a transportadora associada.
- **Estoque da curva A:** nível de estoque de três produtos genéricos, com status saudável, alerta ou risco de ruptura.
- **Divergências:** quantidade de erros de inventário que precisariam de auditoria.

Na barra lateral dá para escolher o turno (Manhã, Tarde ou Noite). Ela também mostra o horário do turno, o momento em que a página foi carregada ("Página carregada em") e um aviso curto de "Dados simulados". O aviso completo fica no topo da página e no topo deste README.

## Arquivos

- `dashboard_turno_logistico.py`: o painel em Streamlit, com os dados simulados e o CSS dos cartões.
- `.streamlit/config.toml`: tema escuro do Streamlit (fundo, barra superior, texto e cor de destaque), que mantém os rótulos e o seletor de turno legíveis.
- `requirements.txt`: dependências.
- `docs/painel.png`: print do topo do painel.
- `.gitignore`: arquivos locais que não entram no repositório.

## Como rodar

```bash
pip install -r requirements.txt
streamlit run dashboard_turno_logistico.py
```

## Limitações

- Todos os dados são gerados no código, com semente fixa por turno.
- Não há leitura de WMS, ERP ou qualquer outra fonte de dados.
- O painel não é atualizado ao vivo: os horários de início das docas são sorteados em relação ao relógio atual no momento em que a página carrega.
- Os indicadores principais do turno (OTIF, volume, pendências, divergências e faltas) são valores fixos definidos no código para cada turno.

## Stack

Python, Streamlit, Pandas, NumPy e Plotly.
