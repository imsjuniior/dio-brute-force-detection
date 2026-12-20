# Detecção de falhas de autenticação em FTP, DVWA e SMB

**Desafio DIO · Cibersegurança do Zero à Prática · Python 3**

Uma regra que conta falhas por usuário conseguiria identificar todos os casos da amostra? Em FTP e no formulário web, sim. No SMB, cada conta aparece uma única vez. Para identificar o terceiro caso, o programa também conta quantas contas diferentes registraram falhas a partir da mesma origem.

## Escopo

Esta é a modalidade adaptada do desafio sobre Kali Linux e Medusa. O exercício estuda os sinais que uma equipe de defesa investigaria após tentativas de autenticação. Os 18 registros são fictícios e seguem um formato comum criado para o projeto. Nenhuma VM foi iniciada, o Medusa não foi executado e nenhum acesso real foi testado. O programa funciona offline e não coleta senhas.

## Como reproduzir

Na pasta do projeto, use Python 3.8 ou superior. Basta a biblioteca padrão.

```bash
python3 detector.py
python3 -m unittest -v
python3 detector.py | diff -u resultado.txt -
```

O primeiro comando exibe os alertas. O segundo executa seis testes. Se a saída coincidir com a referência, o terceiro termina sem imprimir diferenças.

- [eventos.csv](eventos.csv) contém horário, serviço, origem, conta e resultado. Todos os horários usam o mesmo fuso.
- [detector.py](detector.py) ordena os eventos e mantém uma fila de falhas por serviço e endereço de origem.
- [test_detector.py](test_detector.py) verifica a amostra, os limites de tempo, a ordenação, a separação dos grupos, a contagem de contas distintas e a repetição de alertas.
- [resultado.txt](resultado.txt) registra a saída obtida com a amostra original.

## Regras de detecção

A cada falha, o programa descarta do grupo os registros com mais de cinco minutos. Uma falha com exatamente cinco minutos ainda conta. Sucessos ficam disponíveis no CSV para investigação e não zeram os contadores.

| Regra | Quando alertar | Hipótese a investigar |
| --- | --- | --- |
| Falhas por conta | A conta passa de quatro para cinco falhas | Tentativas repetidas de descobrir uma senha ou cliente com senha desatualizada |
| Contas por origem | O grupo passa de quatro para cinco contas distintas com falhas | Possível *password spraying* ou várias pessoas compartilhando um endereço de saída |

Os limites foram escolhidos para facilitar o estudo. Em produção, é preciso comparar com o comportamento habitual de cada serviço. Os alertas indicam o momento em que a contagem cruza o limite. Ela pode cair e cruzá-lo novamente.

## Resultados e investigação

| Horário | Cenário | Evidência | Próxima verificação |
| --- | --- | --- | --- |
| 09:01:20 | FTP | Cinco falhas em 80 segundos na conta arquivo | O CSV mostra sucesso 40 segundos depois. Confirmar com o responsável e revisar as operações da sessão. |
| 09:15:00 | DVWA | Cinco falhas na conta portal em exatamente cinco minutos | Conferir o resultado registrado pela aplicação e os identificadores de sessão. Um código HTTP isolado pode ser ambíguo. |
| 09:21:00 | SMB | Cinco contas diferentes em um minuto | Verificar se o endereço corresponde a uma estação individual ou a um equipamento compartilhado. |
| 09:25:20 | Controle | Uma falha e um sucesso na conta leitor | Nenhuma regra disparou. A sequência é compatível com erro de digitação. |

**O que os registros permitem concluir?** Na força bruta concentrada, muitas tentativas recaem sobre uma conta. No *password spraying*, uma mesma senha é testada em várias contas. O CSV permite observar a distribuição das falhas, mas não informa se houve reutilização de uma senha ou enumeração prévia de usuários. Também não permite atribuir a atividade ao Medusa. Mesmo um sucesso após falhas exige investigação antes de declarar comprometimento.

## Medidas de prevenção

- **FTP** — Restringir as origens permitidas, revisar contas de serviço e desativar o serviço quando dispensável. Avaliar SFTP para transferências protegidas.
- **Aplicação web** — Aplicar limites progressivos por conta, adotar MFA e usar mensagens de erro genéricas para reduzir a exposição de nomes de usuários válidos.
- **SMB** — Limitar o acesso aos segmentos que precisam de compartilhamento, revisar permissões e monitorar falhas em várias contas.
- **Registros** — Centralizar sucessos e falhas, proteger o acesso aos registros e excluir senhas e tokens. Avaliar falsos positivos antes de automatizar bloqueios.

## Experimento para conferir a janela de tempo

Em uma cópia do CSV, altere o horário da última falha da conta portal de 09:15:00 para 09:15:01. Execute o detector novamente. A primeira falha ficará fora da janela por um segundo e sobrarão quatro. O total esperado cai de três alertas para dois. Restaure a amostra antes de repetir a suíte de testes.

## Limitações

O programa lê o CSV inteiro em memória e pressupõe dados normalizados. Não interpreta diretamente registros nativos dos serviços. Como agrupa eventos por origem, pode deixar de perceber falhas distribuídas entre vários endereços. Uma extensão defensiva seria comparar os alertas atuais com uma contagem por conta entre origens diferentes.

## Referências

- [OWASP — Autenticação, MFA e limitação de tentativas](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP — Registro de eventos e proteção de dados sensíveis](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
