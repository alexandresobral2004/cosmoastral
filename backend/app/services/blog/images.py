"""Capa do artigo: gera com a API de imagens da OpenAI, converte para WebP e guarda no banco."""
from typing import Optional
import base64
import hashlib
import io

from PIL import Image
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.database import BlogImage

WIDTH_PX = 1200
MAX_BYTES = 5 * 1024 * 1024

# Estilos que se alternam: capas seguidas não ficam parecidas, mesmo com temas próximos.
STYLES = [
    "deep blue night photography, long exposure, subtle film grain",
    "soft watercolor illustration in indigo, gold and cream, hand-painted texture",
    "minimal flat vector illustration, warm sunrise palette, clean geometric shapes",
    "cinematic macro photograph, shallow depth of field, moody natural light",
    "vintage celestial engraving style, parchment tones, fine linework",
    "dreamy gouache painting, violet and teal gradients, textured paper",
]


def build_prompt(scene: str, style: str) -> str:
    return (f"Editorial cover image for an astrology and numerology blog article. Scene: {scene.strip()}. "
            f"Style: {style}. Wide landscape composition, no people in the foreground. "
            "Strictly NO text, NO letters, NO numbers, NO logos, NO watermarks, NO readable symbols.")


def to_webp(raw: bytes) -> bytes:
    """Valida pelo conteúdo real e normaliza para WebP de até 1200 px de largura."""
    if not raw or len(raw) > MAX_BYTES * 4:
        raise ValueError("imagem vazia ou grande demais")
    img = Image.open(io.BytesIO(raw))
    if img.format not in ("PNG", "JPEG", "WEBP"):
        raise ValueError("formato de imagem inválido")
    img = img.convert("RGB")
    if img.width > WIDTH_PX:
        img = img.resize((WIDTH_PX, round(img.height * WIDTH_PX / img.width)), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, "WEBP", quality=80)
    data = out.getvalue()
    if len(data) > MAX_BYTES:
        raise ValueError("a imagem deve ter no máximo 5 MB")
    return data


def pick_style(db: Session) -> str:
    """O estilo que menos apareceu nas últimas capas (evita repetir o visual)."""
    recent = [h.prompt_hash for h in db.query(BlogImage).order_by(BlogImage.id.desc()).limit(len(STYLES)).all()]
    for style in STYLES:
        if hashlib.sha256(style.encode()).hexdigest()[:16] not in {(r or "")[:16] for r in recent}:
            return style
    return STYLES[len(recent) % len(STYLES)]


def generate_image_bytes(prompt: str) -> bytes:
    key = (settings.OPENAI_API_KEY or "").strip()
    if not key:
        raise RuntimeError("OPENAI_API_KEY não configurada")
    from openai import OpenAI
    response = OpenAI(api_key=key, timeout=180).images.generate(
        model=settings.BLOG_IMAGE_MODEL, prompt=prompt, size="1536x1024", quality=settings.BLOG_IMAGE_QUALITY, n=1)
    b64 = response.data[0].b64_json
    if not b64:
        raise RuntimeError("a API de imagens não devolveu a imagem")
    return to_webp(base64.b64decode(b64))


def create_cover(db: Session, scene: str, generate=generate_image_bytes) -> Optional[int]:
    """Gera e salva a capa; devolve o id. Sem imagem o artigo ainda vira rascunho (o admin troca depois)."""
    style = pick_style(db)
    prompt = build_prompt(scene, style)
    try:
        data = generate(prompt)
    except Exception as e:  # falha de imagem não derruba o artigo
        print(f"[BLOG] Capa não gerada: {type(e).__name__}: {e}")
        return None
    # prompt_hash começa pelo hash do estilo, para o rodízio de estilos achar o que já foi usado
    tag = hashlib.sha256(style.encode()).hexdigest()[:16] + hashlib.sha256(prompt.encode()).hexdigest()[:16]
    image = BlogImage(data=data, prompt_hash=tag)
    db.add(image)
    db.flush()
    return image.id
