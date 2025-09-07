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
2. **Clique em "Extrair Texto"**: O sistema extrairá o texto do vídeo automaticamente com detecção de idioma
3. **Resultado**: O texto será exibido na tela com informações sobre:
   - Fonte (legendas oficiais ou transcrição automática)
   - Idioma detectado automaticamente
   - Número de caracteres
4. **Copiar texto**: Use o botão "Copiar Texto" para copiar o resultado

## Funcionalidades

- ✅ **Legendas oficiais**: Extrai legendas criadas pelo autor do vídeo ou geradas automaticamente pelo YouTube
- ✅ **Fallback inteligente**: Se não houver legendas, transcreve o áudio automaticamente com Whisper AI
- ✅ **Detecção automática de idioma**: Sistema identifica e usa o idioma padrão do vídeo
- ✅ **Interface simplificada**: Design limpo e fácil de usar
- ✅ **Processamento automático**: Escolhe o melhor método automaticamente
- ✅ **Formatação com timestamps**: Texto organizado a cada 30 segundos para navegação fácil
- ✅ **Cópia rápida**: Botão para copiar o texto extraído

## Possíveis Problemas

- **FFmpeg**: Se houver erro com áudio, instale o FFmpeg no sistema
- **Tempo de processamento**: Vídeos sem legendas podem demorar alguns minutos (transcrição de áudio)
- **Vídeos privados**: Só funciona com vídeos públicos do YouTube
- **Vídeos muito longos**: Transcrição de áudio pode falhar em vídeos muito extensos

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

### Erro de FFmpeg (Postprocessing)
Se aparecer erro sobre FFmpeg não encontrado:
1. Instale o FFmpeg no seu sistema
2. Ou aguarde - o sistema tentará transcrição quando não há legendas
3. Prefira vídeos com legendas para processamento mais rápido

### Testando a API Diretamente
Para testar se a API está funcionando, acesse:
```
http://localhost:8000/transcript?url=https://www.youtube.com/watch?v=VIDEO_ID
```
