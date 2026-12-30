# RE4 Chaveiros

**by Baziels**

Veja os próximos chaveiros do estande de tiro de **Resident Evil 4 Remake** e acompanhe sua coleção ao vivo. Aplicativo em português para Windows x64, testado na versão Steam da campanha principal.

**[Baixar para Windows](https://github.com/Baziels/RE4-Chaveiros/releases/latest/download/RE4-Chaveiros.exe)** · [Versões e notas](https://github.com/Baziels/RE4-Chaveiros/releases)

## Como usar

1. Abra o jogo e carregue a campanha do Leon.
2. Execute `RE4-Chaveiros.exe`. Não precisa instalar Python ou REFramework.
3. Aguarde a conexão. A janela mostra as seeds, os giros já feitos e as próximas dez posições de cada combinação.
4. Digite o nome de um chaveiro na pesquisa. A estrela marca o menor número de giros até ele. A posição 1 é o próximo giro, incluindo o giro que entrega o item.

| Fileira | Prata | Ouro |
| --- | ---: | ---: |
| 3 pratas | 3 | 0 |
| 1 ouro + 2 pratas | 2 | 1 |
| 2 ouros + 1 prata | 1 | 2 |
| 3 ouros | 0 | 3 |

A ordem das moedas não muda a fileira. Cada uma avança separadamente. Use **Possui** e **Faltam** para filtrar os 30 modelos da roleta. O inventário mostra também quantas cópias você tem. Ative **Sempre visível** para manter a janela em primeiro plano.

## Compatibilidade e privacidade

O programa consulta a memória do processo local `re4.exe` em modo de leitura a cada meio segundo após a conexão. Não grava no jogo ou no save e não envia dados pela rede. O executável não tem assinatura digital.

Os endereços dependem da versão do jogo. Atualizações podem interromper a leitura ou mudar as previsões. Se a janela ficar aguardando, confirme que a campanha está carregada e que jogo e aplicativo estão no mesmo nível de permissão. Reinicie o aplicativo após trocar de versão do jogo.

## Executar pelo código

No Windows com Python 3.12 x64 e Tkinter, rode `python live.py`. Para gerar o executável, use o PowerShell na pasta do projeto.

```powershell
python -m pip install pyinstaller==6.22.3
python -m PyInstaller --onefile --windowed --name RE4-Chaveiros live.py
```

O arquivo ficará em `dist/RE4-Chaveiros.exe`. A interface e a consulta ao inventário estão em `live.py`, o cálculo das fileiras em `mapa.py` e a leitura do processo em `mem.py`.

Projeto independente, sem vínculo com a Capcom. Referência para os identificadores dos itens e nomes dos campos do jogo: [RE4_Overlay](https://github.com/lingsamuel/RE4_Overlay).
