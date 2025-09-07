# 🎥 YouTube → Texto - Como Executar

## Pré-requisitos
- Python 3.12+
- Poetry (opcional, mas recomendado)

## Instalação Rápida

### Usando Poetry (Recomendado)
```bash
# Instalar dependências
poetry install

# Ou se não funcionar, instalar manualmente:
poetry add fastapi uvicorn "youtube-transcript-api>=1.2.0" "yt-dlp>=2024.1.0" "faster-whisper>=1.0.0"
```

### Usando pip
```bash
pip install fastapi uvicorn youtube-transcript-api yt-dlp faster-whisper
```

## Executar Aplicação

### Ativar ambiente virtual (Windows)
```bash
.venv/Scripts/activate
```

### Iniciar servidor
```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

## Acessar Interface
- **Interface Web**: http://localhost:8000
- **Teste API**: http://localhost:8000/transcript?url=https://www.youtube.com/watch?v=VIDEO_ID

## Como Usar
1. Cole a URL do YouTube
2. Clique em "Extrair Texto"
3. Copie o resultado

## Funcionalidades
- ✅ Extrai legendas oficiais do YouTube
- ✅ Fallback com transcrição automática (Whisper AI)
- ✅ Detecção automática de idioma
- ✅ Timestamps a cada 30 segundos
- ✅ Interface web simples

## Solução de Problemas

### Erro de Compatibilidade
```bash
poetry cache clear . --all
poetry install
```

### Erro YouTube Transcript API
```bash
poetry add "youtube-transcript-api>=1.2.0" --force
```

### Erro FFmpeg
- Instale FFmpeg no sistema
- Ou use vídeos com legendas (mais rápido)

### Comandos Úteis
```bash
# Limpar cache
poetry cache clear . --all

# Reinstalar dependências
poetry add fastapi uvicorn "youtube-transcript-api>=1.2.0" "yt-dlp>=2024.1.0" "faster-whisper>=1.0.0"

# Forçar reinstalação
poetry add "youtube-transcript-api>=1.2.0" --force
```
