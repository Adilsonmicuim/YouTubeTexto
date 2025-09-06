# 🎥 YouTube → Texto - Como Executar

## Pré-requisitos

Certifique-se de ter o Python 3.12+ instalado e todas as dependências necessárias.

## Instalação das Dependências

**Primeiro, certifique-se de que o Poetry está instalado:**
```bash
pip install poetry
```

**Execute os comandos abaixo para instalar todas as bibliotecas necessárias:**

```bash
# Instalar as dependências principais
poetry add fastapi uvicorn youtube-transcript-api yt-dlp faster-whisper

# Se houver erro de compatibilidade, tente:
poetry add fastapi uvicorn "youtube-transcript-api>=1.2.0" "yt-dlp>=2024.1.0" "faster-whisper>=1.0.0"
```

**Alternativamente, você pode usar pip diretamente:**
```bash
pip install fastapi uvicorn youtube-transcript-api yt-dlp faster-whisper
```

## Executando a Aplicação

1. Abra o terminal na pasta do projeto
2. Execute o comando:

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

## Acessando a Interface

Após iniciar o servidor, acesse no seu navegador:

```
http://localhost:8000
```

## Como Usar

1. **Cole a URL do vídeo**: Insira a URL completa do vídeo do YouTube no campo correspondente
2. **Escolha o idioma** (opcional): Selecione o idioma preferido ou deixe em branco para detecção automática
3. **Clique em "Extrair Texto"**: O sistema tentará extrair o texto do vídeo
4. **Resultado**: O texto será exibido na tela com informações sobre:
   - Fonte (legendas oficiais ou transcrição automática)
   - Idioma detectado
   - Número de caracteres
5. **Copiar texto**: Use o botão "Copiar Texto" para copiar o resultado

## Funcionalidades

- ✅ **Legendas oficiais**: Prioriza legendas criadas pelo autor do vídeo
- ✅ **Transcrição automática**: Usa Whisper AI quando legendas não estão disponíveis
- ✅ **Múltiplos idiomas**: Suporte para português, inglês, espanhol e outros
- ✅ **Interface moderna**: Design responsivo e fácil de usar
- ✅ **Cópia rápida**: Botão para copiar o texto extraído

## Possíveis Problemas

- **FFmpeg**: Se houver erro com áudio, instale o FFmpeg no sistema
- **Tempo de processamento**: Vídeos longos podem demorar alguns minutos
- **Vídeos privados**: Só funciona com vídeos públicos do YouTube

## Solucionando Problemas

### Erro de Compatibilidade do Poetry
Se você receber erro sobre versão do Python incompatível:
```bash
# Limpe o cache do Poetry
poetry cache clear . --all

# Reinstale as dependências
poetry install
```

### Erro "AttributeError: list_transcripts"
Se a API do YouTube Transcript não funcionar:
```bash
# Atualize para a versão mais recente
poetry add "youtube-transcript-api>=1.2.0" --force
```

### Erro "JSON.parse: unexpected character"
Este erro indica que o servidor retornou uma resposta não-JSON (provavelmente uma mensagem de erro HTML). Verifique:
1. Se o servidor está rodando corretamente
2. Se a URL do vídeo está correta
3. Se o vídeo tem legendas disponíveis

### Testando a API Diretamente
Para testar se a API está funcionando, acesse:
```
http://localhost:8000/transcript?url=https://www.youtube.com/watch?v=VIDEO_ID
```
