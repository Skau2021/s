# Modelo de Previsão de Velas M1

Este repositório contém um modelo Python modular que treina um `RandomForestClassifier` para prever a direção da próxima vela de 1 minuto.

## Estrutura do projeto

- `trade_model.py`: entrypoint que carrega o pacote local e executa o CLI.
- `src/trade_model/`: pacote Python com lógica de dados, engenharia de features e treinamento.
- `pyproject.toml`: configuração de projeto e dependências.
- `requirements.txt`: dependências para instalação rápida.

## Instalação

### Usando `pip`

```bash
pip install -r requirements.txt
```

### Instalando localmente (recomendado)

```bash
pip install -e .
```

## Uso

### Executar com dados fictícios

```bash
python trade_model.py --dummy
```

### Executar com CSV real

```bash
python trade_model.py --csv seus_dados_m1.csv --stake 200 --take-profit-pct 2.0 --stop-loss-pct 1.0
```

### 4. Exemplo de meta de valores

```bash
python trade_model.py --dummy --stake 150 --take-profit-pct 1.5 --stop-loss-pct 0.8
```

### 5. Exemplo de execução no IQ Option

Antes de usar a integração com o site, instale o pacote oficial de API não oficial:

```bash
pip install iqoptionapi==0.5
```

Então execute:

```bash
python trade_model.py --csv seus_dados_m1.csv --iqoption --iqemail seu@email.com --iqpassword suaSenha --iqasset EURUSD --duration 1
```

### 6. Executar a interface web de login

```bash
python trade_model.py --web
```

Para habilitar login com Google, informe as credenciais do Google OAuth:

```bash
python trade_model.py --web --google-client-id SUA_CLIENT_ID --google-client-secret SEU_CLIENT_SECRET
```

### Alternativa via módulo instalado

```bash
python -m trade_model.cli --dummy --stake 150 --take-profit-pct 1.5 --stop-loss-pct 0.8 --iqoption --iqemail seu@email.com --iqpassword suaSenha
```

## Requisitos do CSV

O CSV deve conter as seguintes colunas:

- `Open`
- `High`
- `Low`
- `Close`
- `Volume`

A primeira coluna pode ser um índice de data/hora ou uma coluna de data.

## O que o script faz

1. carrega dados reais ou gera dados fictícios
2. calcula indicadores técnicos: `RSI`, `SMA_10`, `SMA_30`
3. cria a variável alvo `Target` com base na próxima vela
4. divide os dados em treino e teste sem embaralhar
5. treina um modelo Random Forest
6. imprime acurácia, relatório de classificação e matriz de confusão
7. prevê a direção da próxima vela usando a última linha de dados

## Compatibilidade multiplataforma

- Funciona em Linux, macOS e Windows
- Usa caminhos compatíveis via `pathlib`
- O arquivo `pyproject.toml` permite instalação com `pip`
- Não depende de bibliotecas de sistemas específicos

## Observações

- Use `--dummy` para testes rápidos.
- O modelo serve como base; ajustes em dados reais podem exigir validação adicional.
