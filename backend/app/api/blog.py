"""Blog: leitura pública dos artigos publicados e painel do administrador (aprovar, despublicar, capa)."""
from datetime import datetime, timezone
import io
import threading
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Response
from PIL import Image
from sqlalchemy.orm import Session

from app.api.dependencies import is_admin, require_admin, require_user, require_account
from app.core.database import get_db
from app.models.database import BlogArticle, BlogImage, BlogRun

router = APIRouter()


def _image_url(a: BlogArticle) -> Optional[str]:
    return f"/api/public/blog/img/{a.image_id}" if a.image_id else None


def _card(a: BlogArticle) -> Dict[str, Any]:
    return {"slug": a.slug, "kind": a.kind, "title": a.title, "description": a.description, "category": a.category,
            "image_url": _image_url(a), "image_alt": a.image_alt,
            "published_at": a.published_at.isoformat() if a.published_at else None}


def _full(a: BlogArticle) -> Dict[str, Any]:
    return {**_card(a), "summary": a.summary, "sections": a.sections, "sources": a.sources, "origin": a.origin}


@router.get("/public/blog")
def list_published(db: Session = Depends(get_db), limit: int = 30, offset: int = 0):
    rows = (db.query(BlogArticle).filter(BlogArticle.status == "PUBLICADO")
            .order_by(BlogArticle.published_at.desc()).offset(max(offset, 0)).limit(min(max(limit, 1), 100)).all())
    return {"articles": [_card(a) for a in rows]}


_IMAGE_WIDTHS = (480, 720, 1200)  # larguras do srcset; qualquer outro valor cai na próxima maior


def _resized(data: bytes, width: int) -> bytes:
    """Reduz a capa para a largura pedida (WebP). Se a imagem já é menor ou não abre, devolve o original."""
    try:
        with Image.open(io.BytesIO(data)) as img:
            if img.width <= width:
                return data
            out = io.BytesIO()
            img.resize((width, round(img.height * width / img.width)), Image.LANCZOS).save(out, "WEBP", quality=78, method=6)
            return out.getvalue()
    except Exception:
        return data


@router.get("/public/blog/img/{image_id}")
def get_image(image_id: int, w: Optional[int] = None, db: Session = Depends(get_db)):
    """Só serve capa de artigo publicado: rascunhos não vazam pela URL da imagem. `w` pede a versão menor (srcset)."""
    published = (db.query(BlogArticle.id).filter(BlogArticle.image_id == image_id, BlogArticle.status == "PUBLICADO").first())
    image = db.query(BlogImage).get(image_id) if published else None
    if not image:
        raise HTTPException(status_code=404, detail="Imagem não encontrada.")
    data = image.data
    if w:
        data = _resized(data, next((s for s in _IMAGE_WIDTHS if s >= w), _IMAGE_WIDTHS[-1]))
    # Cada capa gera uma linha nova em blog_images (id nunca é reaproveitado), então o cache pode ser longo.
    return Response(content=data, media_type="image/webp",
                    headers={"Cache-Control": "public, max-age=2592000, immutable"})


@router.get("/public/blog/{slug}")
def get_published(slug: str, db: Session = Depends(get_db)):
    a = db.query(BlogArticle).filter_by(slug=slug, status="PUBLICADO").first()
    if not a:
        raise HTTPException(status_code=404, detail="Artigo não encontrado.")
    return _full(a)


# ----- Administrador -----------------------------------------------------------------------------

@router.get("/admin/status")
def admin_status(user=Depends(require_account)):
    """Diz à interface se mostra o menu de administração (200 sempre; 401 só sem login)."""
    return {"is_admin": is_admin(user)}


@router.get("/admin/blog")
def admin_list(status_filter: Optional[str] = None, db: Session = Depends(get_db), _=Depends(require_admin)):
    q = db.query(BlogArticle)
    q = q.filter(BlogArticle.status == status_filter) if status_filter else q.filter(BlogArticle.status != "REJEITADO")
    rows = q.order_by(BlogArticle.created_at.desc()).limit(200).all()
    runs = db.query(BlogRun).order_by(BlogRun.started_at.desc()).limit(10).all()
    return {
        "articles": [{**_card(a), "id": a.id, "status": a.status, "created_at": a.created_at.isoformat() if a.created_at else None}
                     for a in rows],
        "runs": [{"started_at": r.started_at.isoformat() if r.started_at else None, "trigger": r.trigger,
                  "created": r.created, "discarded": r.discarded or []} for r in runs],
    }


@router.get("/admin/blog/{article_id}")
def admin_get(article_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    a = db.query(BlogArticle).get(article_id)
    if not a:
        raise HTTPException(status_code=404, detail="Artigo não encontrado.")
    return {**_full(a), "id": a.id, "status": a.status, "review_notes": a.review_notes}


@router.get("/admin/blog/{article_id}/preview-image")
def admin_image(article_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    a = db.query(BlogArticle).get(article_id)
    image = db.query(BlogImage).get(a.image_id) if a and a.image_id else None
    if not image:
        raise HTTPException(status_code=404, detail="Sem imagem.")
    return Response(content=image.data, media_type="image/webp", headers={"Cache-Control": "no-store"})


def _set_status(db: Session, article_id: int, new_status: str) -> BlogArticle:
    a = db.query(BlogArticle).get(article_id)
    if not a:
        raise HTTPException(status_code=404, detail="Artigo não encontrado.")
    if new_status == "PUBLICADO":
        if not a.image_id:
            raise HTTPException(status_code=422, detail="Gere ou envie a capa antes de publicar.")
        a.published_at = a.published_at or datetime.now(timezone.utc)
    a.status = new_status
    db.commit()
    return a


@router.post("/admin/blog/{article_id}/publish")
def admin_publish(article_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    return {"status": _set_status(db, article_id, "PUBLICADO").status}


@router.post("/admin/blog/{article_id}/unpublish")
def admin_unpublish(article_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    return {"status": _set_status(db, article_id, "DESPUBLICADO").status}


@router.post("/admin/blog/{article_id}/reject")
def admin_reject(article_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    """Rejeita sem apagar: o registro fica para o robô não gerar a mesma matéria ou tema de novo."""
    return {"status": _set_status(db, article_id, "REJEITADO").status}


@router.post("/admin/blog/{article_id}/regenerate-image")
def admin_regenerate_image(article_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    from app.services.blog import images

    a = db.query(BlogArticle).get(article_id)
    if not a:
        raise HTTPException(status_code=404, detail="Artigo não encontrado.")
    scene = f"{a.title}. {a.summary}"
    image_id = images.create_cover(db, scene)
    if not image_id:
        raise HTTPException(status_code=502, detail="Não foi possível gerar a imagem agora.")
    a.image_id = image_id
    db.commit()
    return {"image_id": image_id}


_running = threading.Lock()


def _run_in_background(generate) -> None:
    from app.core.database import SessionLocal
    from app.services.blog import pipeline

    db = SessionLocal()
    try:
        pipeline.run_round(db, generate, trigger="manual")
    except Exception as e:
        print(f"[BLOG] Rodada manual falhou: {type(e).__name__}: {e}")
    finally:
        db.close()
        _running.release()


@router.post("/admin/blog/run", status_code=202)
def admin_run_round(_=Depends(require_admin)):
    """Dispara a rodada em segundo plano (leva alguns minutos por causa das capas). Uma de cada vez."""
    from app.services.ai_provider_service import get_ai_provider

    provider = get_ai_provider()
    if not provider or not provider.is_available():
        raise HTTPException(status_code=503, detail="Nenhum provedor de IA configurado.")
    if not _running.acquire(blocking=False):
        raise HTTPException(status_code=409, detail="Já existe uma rodada em andamento.")
    threading.Thread(target=_run_in_background, args=(provider.generate_text,), daemon=True).start()
    return {"started": True}
