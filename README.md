# Gaia AI Lab

**v0.1.0 · Windows · Ollama · Local-first**

Laboratório pessoal de IA com interface própria, execução local de modelos abertos e opção de processamento na nuvem. Os modelos ficam no SSD externo e o código é versionado no GitHub.

## Telas do projeto

![Prévias de Conversas, Modelos e Diagnóstico](screens.svg)

*Prévias ilustrativas da interface inicial, não capturas de uma execução real.*

| Tela | Função |
|---|---|
| Conversas | Selecionar o modelo, enviar mensagens e iniciar uma conversa nova. |
| Modelos | Catálogo de modelos e consulta dos instalados no Ollama. |
| Diagnóstico | Testar conexão local e consultar a configuração de armazenamento planejada. |

## Requisitos

- Windows 10/11, com Ollama e Python 3 instalados.
- Git para clonar e atualizar o projeto.
- SSD externo NTFS com pelo menos 25 GB livres para os modelos locais iniciais.
- Notebook de referência: 16 GB de RAM; desempenho em CPU pode ser limitado.

## Instalação passo a passo

### 1. Preparar o SSD sem formatar

Abra PowerShell. Confirme que D: é o SSD pretendido antes de executar.

```powershell
Get-Volume -DriveLetter D
New-Item -ItemType Directory -Path 'D:\IA\Ollama\Models' -Force
[Environment]::SetEnvironmentVariable('OLLAMA_MODELS','D:\IA\Ollama\Models','User')
$env:OLLAMA_MODELS = 'D:\IA\Ollama\Models'
```

### 2. Instalar Ollama

Baixe em [ollama.com/download/windows](https://ollama.com/download/windows) ou execute:

```powershell
winget install --id Ollama.Ollama --exact
```

Encerre o Ollama pelo ícone na bandeja do Windows e abra-o novamente pelo menu Iniciar, para carregar a variável de ambiente. Abra um novo PowerShell e verifique:

```powershell
ollama --version
$env:OLLAMA_MODELS
```

### 3. Baixar os modelos locais

```powershell
ollama pull dolphin3:8b
Get-ChildItem 'D:\IA\Ollama\Models' -Force
```

Confirme que o SSD contém os arquivos do modelo antes de baixar os demais.

```powershell
ollama pull deepseek-r1:8b
ollama list
```

| Modelo | Tamanho aproximado | Processamento |
|---|---:|---|
| Dolphin 3.0 8B | 4,9 GB | Local, menos filtros |
| DeepSeek R1 8B | 5,2 GB | Local, raciocínio |
| DeepSeek V4.1 Flash 1214 | Remoto | Nuvem, opcional |

O uso local não tem tarifa por token. Nenhum modelo garante ausência total de restrições ou respostas sempre corretas.

### 4. Instalar Git e Python, se necessário

```powershell
git --version
python --version
```

Se algum estiver ausente, instale pelos sites oficiais [Git](https://git-scm.com/download/win) e [Python](https://www.python.org/downloads/windows/).

### 5. Clonar e iniciar a interface

```powershell
git clone https://github.com/marcosgaia/gaia-ai-lab.git 'D:\IA\Gaia-AI-Lab'
Set-Location 'D:\IA\Gaia-AI-Lab'
python server.py
```

O repositório é privado: autentique-se no GitHub se solicitado. Abra **http://127.0.0.1:8765** no navegador. Mantenha o terminal aberto. Não abra o index.html diretamente.

### 6. DeepSeek V4.1 Flash na nuvem (opcional)

```powershell
ollama signin
ollama run deepseek-v4.1-flash:1214-cloud
```

Exige conta e internet; pode consumir créditos. Consulte [preços Ollama](https://ollama.com/pricing). Seus prompts serão enviados ao provedor quando selecionar esse modelo.

## Arquitetura e rastreabilidade

```text
D:\IA\
├── Ollama\Models\      # Pesos dos modelos, fora do Git
└── Gaia-AI-Lab\        # Repositório Git
    ├── README.md        # Guia e documentação
    ├── index.html       # Interface de três telas
    ├── server.py        # Servidor local + cliente Ollama
    └── screens.svg      # Ilustrações das telas
```

Fluxo: navegador → servidor Python (127.0.0.1:8765) → Ollama (127.0.0.1:11434) → modelo local ou nuvem.

Não publique o servidor diretamente na internet. Não versione pesos, arquivos pessoais, credenciais, chaves de API ou logs de conversas. Na versão inicial as conversas ficam em memória durante a sessão da página; recarregar apaga o histórico.

## Versões

- **0.1.0** — interface inicial, três telas, cliente Ollama e instruções.
- **Próximas etapas** — validação real no Windows, testes automatizados, persistência opcional, configuração modular, monitoramento de recursos e integração segura com VPS.

Status: protótipo inicial; a integração ainda precisa ser testada no notebook de destino.


## Comandos rápidos e solução de erros (Windows)

Copie **somente** o comando dentro de cada bloco. Não copie o prompt `PS C:\>` nem a saída exibida pelo terminal.

### Verificar a versão

```powershell
ollama --version
```

### Confirmar a configuração do SSD

```powershell
[Environment]::GetEnvironmentVariable("OLLAMA_MODELS","User")
```

O resultado esperado é `D:\IA\Ollama\Models`. Caso esteja vazio, execute a etapa 1 e reinicie o Ollama.

### Baixar Dolphin 3.0

```powershell
ollama pull dolphin3:8b
```

Aguarde a mensagem de sucesso. Para confirmar a localização e abrir a pasta dos modelos:

```powershell
Get-ChildItem "D:\IA\Ollama\Models" -Force
explorer "D:\IA\Ollama\Models"
```

Devem existir as pastas `blobs` e `manifests` após o download. Para mudar de diretório no PowerShell, use:

```powershell
Set-Location "D:\IA\Ollama\Models"
```

### Testar a IA local

```powershell
ollama run dolphin3:8b
```

Digite uma mensagem no prompt do Ollama. Para sair da conversa, digite `/bye`.

### Erros comuns

| Mensagem | Causa | Correção |
|---|---|---|
| Caminho não reconhecido como cmdlet | Foi digitado somente o endereço da pasta. | Use `explorer` ou `Set-Location` seguido do caminho entre aspas. |
| unknown command "version" | Foi colada a saída do terminal no lugar do comando. | Execute `ollama --version`. |
| Modelo armazenado no disco C: | Ollama pode ter iniciado antes da configuração. | Encerre o aplicativo na bandeja e abra-o novamente após definir OLLAMA_MODELS. |

> Atualização: o repositório agora é público. Não é necessário autenticar-se no GitHub para clonar por HTTPS.


## Catálogo ampliado de modelos Ollama

Opções locais para o notebook com 16 GB de RAM. Os modelos maiores podem apresentar lentidão, especialmente na CPU. Execute um modelo por vez. Consulte a [biblioteca oficial](https://ollama.com/library).

| Modelo | Comando para baixar | Especialidade |
|---|---|---|
| [Dolphin 3.0 8B](https://ollama.com/library/dolphin3) | `ollama pull dolphin3:8b` | Uso geral, menos filtros |
| [DeepSeek R1 8B](https://ollama.com/library/deepseek-r1) | `ollama pull deepseek-r1:8b` | Raciocínio lógico |
| [Qwen 3.5 4B](https://ollama.com/library/qwen3.5) | `ollama pull qwen3.5:4b` | Multimodal: texto e imagem |
| [Qwen 2.5 Coder 7B](https://ollama.com/library/qwen2.5-coder) | `ollama pull qwen2.5-coder:7b` | Programação |
| [Gemma 4 E2B](https://ollama.com/library/gemma4) | `ollama pull gemma4:e2b` | Texto, imagem e áudio |
| [Llama 3 8B](https://ollama.com/library/llama3) | `ollama pull llama3:8b` | Assistente geral |
| [Mistral 7B](https://ollama.com/library/mistral) | `ollama pull mistral:7b` | Texto e programação |
| [Phi-3 Mini](https://ollama.com/library/phi3) | `ollama pull phi3:mini` | Modelo leve |

### Consultar e executar os modelos

```powershell
ollama list
```

Para iniciar o Qwen 3.5, depois de baixá-lo:

```powershell
ollama run qwen3.5:4b
```

O catálogo acima está documentado para uso pelo terminal. A interface Gaia AI Lab v0.1.0 oferece conversas apenas com Dolphin 3.0, DeepSeek R1 e DeepSeek V4.1 Flash Cloud. A integração dos demais modelos será uma evolução futura; as listas de modelos devem ser centralizadas e sincronizadas entre interface e servidor.


## Atualização v0.2.0-dev — Cyber Console

- Tema cyber escuro, com verde elétrico, ciano e visual de terminal.
- Dolphin 3.0 como modelo padrão; Dolphin Mistral 7B disponível entre os modelos locais.
- Os oito modelos do catálogo acima e Dolphin Mistral agora são aceitos pelo servidor, além do DeepSeek V4.1 Flash Cloud opcional.
- Consulta de modelos detectados, tamanho total informado pelo Ollama, modo local/nuvem e comandos de download copiáveis.
- O aplicativo ainda não controla o PowerShell nem instala modelos automaticamente: os comandos são copiados para execução manual.

```powershell
ollama pull dolphin-mistral:7b
```

Se o projeto já estiver clonado, atualize-o:

```powershell
Set-Location 'D:\IA\Gaia-AI-Lab'
git pull --ff-only
python server.py
```

Acesse http://127.0.0.1:8765. Se ainda não clonou, siga a etapa 5.

**Nota:** as ilustrações anteriores mostram a v0.1.0. A versão Cyber é de desenvolvimento e necessita validação real no Windows. Modelos Uncensored oferecem menos recusas, mas não garantem ausência absoluta de filtros.
