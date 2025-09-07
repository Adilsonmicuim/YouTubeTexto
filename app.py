from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Literal, Optional, List
import re, os, glob, tempfile, shutil

from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, TranscriptsDisabled, VideoUnavailable
import yt_dlp
from faster_whisper import WhisperModel

app = FastAPI(title="YouTube → Texto")

# Configurar arquivos estáticos
app.mount("/static", StaticFiles(directory="templates"), name="static")


def extract_video_id(url: str) -> str:
    m = re.search(r"(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})", url)
    if not m:
        raise ValueError("URL do YouTube inválida")
    return m.group(1)


def format_transcript_with_timestamps(transcript_data: List[dict]) -> str:
    """
    Formata a transcrição agrupando a cada 30 segundos com timestamps.
    
    Args:
        transcript_data (List[dict]): Lista de chunks com 'start', 'duration' e 'text'
    
    Returns:
        str: Texto formatado com timestamps a cada 30 segundos
    """
    if not transcript_data:
        return ""
    
    # Agrupa chunks a cada 30 segundos
    intervals_data = {}
    
    for chunk in transcript_data:
        start_time = chunk.get('start', 0)
        text = chunk.get('text', '').strip()
        
        if not text:
            continue
            
        # Calcula o intervalo de 30 segundos (arredonda para baixo)
        interval = int(start_time // 30) * 30
        
        if interval not in intervals_data:
            intervals_data[interval] = []
        
        intervals_data[interval].append(text)
    
    # Formata o texto final
    formatted_parts = []
    
    for interval in sorted(intervals_data.keys()):
        # Calcula minutos e segundos
        minutes = int(interval // 60)
        seconds = int(interval % 60)
        
        # Formata o timestamp (MM:SS)
        timestamp = f"{minutes:02d}:{seconds:02d}"
        
        # Junta todos os textos deste intervalo
        interval_text = " ".join(intervals_data[interval]).strip()
        
        if interval_text:
            formatted_parts.append(f"{timestamp}\n{interval_text}")
    
    return "\n\n".join(formatted_parts)


def get_official_transcript(video_id: str, languages: Optional[List[str]] = None) -> Optional[str]:
    """
    Tenta pegar transcrição oficial (manual ou automática).
    Prioriza idiomas em `languages`. Se não achar, tenta qualquer uma.
    
    Args:
        video_id (str): ID do vídeo do YouTube
        languages (Optional[List[str]]): Lista de idiomas preferidos (ex: ["pt", "en"])
    
    Returns:
        Optional[str]: Texto da transcrição formatado com timestamps ou None se não encontrar
    """
    langs = languages or ["pt", "pt-BR", "en"]
    
    # Tenta com a API estática primeiro (versões antigas)
    try:
        for lang in langs:
            try:
                transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=[lang])
                return format_transcript_with_timestamps(transcript)
            except Exception:
                continue
        
        # Tenta qualquer idioma disponível
        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id)
            return format_transcript_with_timestamps(transcript)
        except Exception:
            pass
    except:
        pass
    
    # Se falhou, tenta com instância (versões novas)
    try:
        api = YouTubeTranscriptApi()
        
        for lang in langs:
            try:
                transcript_data = api.fetch(video_id, languages=[lang]).to_raw_data()
                return format_transcript_with_timestamps(transcript_data)
            except Exception:
                continue
        
        try:
            transcript_data = api.fetch(video_id).to_raw_data()
            return format_transcript_with_timestamps(transcript_data)
        except Exception:
            pass
    except:
        pass
        
    return None


def download_audio(url: str, outdir: str) -> str:
    """
    Baixa o áudio de um vídeo do YouTube.
    
    Args:
        url (str): URL do vídeo do YouTube
        outdir (str): Diretório onde salvar o áudio
    
    Returns:
        str: Caminho para o arquivo de áudio baixado
        
    Raises:
        RuntimeError: Se não conseguir baixar o áudio
    """
    outtmpl = os.path.join(outdir, "audio.%(ext)s")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": outtmpl,
        "noplaylist": True,
        "quiet": True,
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "m4a"}],
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    files = glob.glob(os.path.join(outdir, "audio.*"))
    if not files:
        raise RuntimeError("Falha ao baixar áudio.")
    return files[0]


def transcribe_with_whisper(audio_path: str, language: Optional[str] = None) -> dict:
    """
    Transcreve um arquivo de áudio usando Whisper com timestamps.
    
    Args:
        audio_path (str): Caminho para o arquivo de áudio
        language (Optional[str]): Idioma para transcrição (None = detecção automática)
    
    Returns:
        dict: Dicionário com 'language' e 'text' da transcrição formatada com timestamps
    """
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        audio_path,
        vad_filter=True,
        language=language  # None = detecção automática
    )
    
    # Converte segmentos do Whisper para formato similar ao YouTube
    transcript_data = []
    for seg in segments:
        transcript_data.append({
            'start': seg.start,
            'text': seg.text.strip()
        })
    
    # Formata com timestamps
    formatted_text = format_transcript_with_timestamps(transcript_data)
    
    return {"language": info.language, "text": formatted_text}


class TranscriptResponse(BaseModel):
    source: Literal["captions", "asr"]
    language: Optional[str] = None
    text: str


@app.get("/", response_class=HTMLResponse, summary="Página principal")
def read_root():
    """
    Retorna a página HTML principal da aplicação.
    
    Esta função serve a interface web onde os usuários podem inserir URLs
    de vídeos do YouTube para extrair o texto/transcrição.
    
    Returns:
        HTMLResponse: Página HTML com o formulário e interface do usuário
    """
    with open("templates/index.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)


@app.get("/favicon.ico")
def favicon():
    """
    Retorna uma resposta vazia para evitar erro 404 do favicon.
    
    Returns:
        Response: Resposta vazia com status 204 (No Content)
    """
    from fastapi import Response
    return Response(status_code=204)


@app.get("/transcript", response_model=TranscriptResponse, summary="Extrai texto de um vídeo do YouTube")
def transcript(url: str = Query(..., description="URL do YouTube"),
               prefer_lang: Optional[str] = Query(None, description="Ex: pt, en")):
    """
    Extrai texto de um vídeo do YouTube usando legendas ou transcrição de áudio.
    Primeiro tenta legendas oficiais, depois faz fallback para transcrição com Whisper.
    
    Args:
        url (str): URL do vídeo do YouTube
        prefer_lang (Optional[str]): Idioma preferido para as legendas/transcrição
    
    Returns:
        TranscriptResponse: Resposta contendo o texto extraído
        
    Raises:
        HTTPException: Se a URL for inválida ou não conseguir extrair texto
    """
    try:
        video_id = extract_video_id(url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 1) Tenta legendas oficiais primeiro
    text = get_official_transcript(video_id, languages=[prefer_lang] if prefer_lang else None)
    if text:
        return TranscriptResponse(source="captions", language=prefer_lang or "auto", text=text)

    # 2) Fallback: baixa áudio e transcreve com Whisper
    tmpdir = tempfile.mkdtemp(prefix="yt2txt_")
    try:
        audio_path = download_audio(url, tmpdir)
        result = transcribe_with_whisper(audio_path, language=prefer_lang)
        if not result["text"]:
            raise HTTPException(status_code=500, detail="Não foi possível extrair texto do áudio.")
        return TranscriptResponse(source="asr", language=result["language"], text=result["text"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar áudio: {str(e)}")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
