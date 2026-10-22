from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Boolean, Text, UniqueConstraint, LargeBinary, JSON, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class PendingRegistration(Base):
    """Tabela temporária para armazenar registros pendentes de verificação de email."""
    __tablename__ = "pending_registrations"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=True)
    name = Column(String, nullable=True)
    verification_code = Column(String, nullable=False)
    verification_code_expires = Column(DateTime, nullable=False)
    failed_attempts = Column(Integer, nullable=False, default=0, server_default="0")  # códigos errados seguidos
    
    # Dados do mapa astral (armazenados como JSON string)
    birth_chart_data = Column(Text, nullable=False)  # JSON string com todos os dados
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=True)  # Nullable for OAuth users
    name = Column(String, nullable=True)
    # google_id será adicionado em uma migração futura
    # google_id = Column(String, nullable=True, unique=True)  # Google OAuth ID
    is_active = Column(Boolean, default=False)  # Mudar para False até verificação
    email_verified = Column(Boolean, default=False)  # Novo campo
    is_admin = Column(Boolean, nullable=False, default=False, server_default="false")  # Acesso à administração (além de ADMIN_EMAILS)
    is_premium = Column(Boolean, nullable=False, default=False, server_default="false")  # Plano premium (marcado pelo administrador)
    # Plano pago vigente (free, essencial, completo, mestre); atualizado pelo webhook do Mercado Pago
    plan = Column(String(20), nullable=False, default="free", server_default="free")
    # Fim do acesso pago de quem cancelou (vai até o próximo pagamento já quitado); vazio = sem prazo
    plan_until = Column(DateTime(timezone=True), nullable=True)
    # Plano liberado pelo administrador (essencial, completo, mestre); vale o maior entre este e o da assinatura,
    # mesmo sem nenhuma assinatura paga. Vazio = nenhum
    plan_granted = Column(String(20), nullable=True)
    # Último login (e-mail/senha ou Google); vazio = ainda não entrou desde que o registro existe
    last_login_at = Column(DateTime(timezone=True), nullable=True)
    welcome_seen_at = Column(DateTime(timezone=True), nullable=True)  # quando viu a tela de boas-vindas (vazio = ainda não viu)
    verification_code = Column(String, nullable=True)  # Código de verificação
    verification_code_expires = Column(DateTime, nullable=True)  # Expiração do código
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationship
    birth_charts = relationship("BirthChart", back_populates="user", cascade="all, delete-orphan")


class BirthChart(Base):
    __tablename__ = "birth_charts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Birth data
    name = Column(String, nullable=False)
    birth_date = Column(DateTime, nullable=False)
    birth_time = Column(String, nullable=False)  # Format: "HH:MM"
    birth_place = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # Calculated signs
    sun_sign = Column(String, nullable=False)  # e.g., "Libra"
    moon_sign = Column(String, nullable=False)  # e.g., "Aquarius"
    ascendant_sign = Column(String, nullable=False)  # e.g., "Aquarius"
    
    # Additional calculated data (can be extended)
    sun_degree = Column(Float, nullable=True)
    moon_degree = Column(Float, nullable=True)
    ascendant_degree = Column(Float, nullable=True)
    
    is_primary = Column(Boolean, default=True)  # Primary birth chart for the user
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationship
    user = relationship("User", back_populates="birth_charts")



class LLMCacheEntry(Base):
    """Resposta de LLM guardada por hash do pedido (ver app/services/ai_cache.py)."""
    __tablename__ = "llm_cache"

    key = Column(String(64), primary_key=True)  # sha256 hex do pedido
    provider = Column(String, nullable=False)
    response = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)


class NumerologyPart(Base):
    """Parte da história numerológica escrita pela IA, guardada por usuário.

    `input_hash` resume o que a parte usou (fontes e dados); quando muda, só essa parte é reescrita.
    """
    __tablename__ = "numerology_parts"
    __table_args__ = (UniqueConstraint("user_id", "part", name="uq_numerology_part_user"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    part = Column(String(20), nullable=False)
    input_hash = Column(String(64), nullable=False)
    texto = Column(Text, nullable=False)
    dados = Column(Text, nullable=False)  # JSON: descartados, verificado_por_jev, fontes, fontes_chaves, gerado_por
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Subscription(Base):
    """Assinatura de um usuário no Mercado Pago (preapproval).

    `status` repete o do Mercado Pago: pending, authorized, paused ou cancelled.
    O plano do usuário só vale enquanto houver uma assinatura authorized.
    """
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    plan = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    amount = Column(Numeric(10, 2), nullable=False)
    payer_email = Column(String, nullable=False)
    mp_preapproval_id = Column(String(64), unique=True, index=True)
    next_payment_date = Column(DateTime(timezone=True))
    authorized_at = Column(DateTime(timezone=True))  # 1ª vez que ficou authorized: abre os 7 dias de arrependimento
    refund_due = Column(Boolean, nullable=False, default=False, server_default="false")  # cancelou nos 7 dias: devolver o valor
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class ChatMessage(Base):
    """Mensagem do chat com o mapa (pergunta do usuário ou resposta da IA)."""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(10), nullable=False)  # user | assistant
    content = Column(Text, nullable=False)
    fontes = Column(Text)  # JSON: [{id, obra, pagina}] usadas na resposta
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)


class ChatUsage(Base):
    """Perguntas respondidas por mês (YYYY-MM). Apagar a conversa não zera a cota."""
    __tablename__ = "chat_usage"
    __table_args__ = (UniqueConstraint("user_id", "period", name="uq_chat_usage"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    period = Column(String(7), nullable=False)
    used = Column(Integer, nullable=False, default=0)


class AiUsage(Base):
    """Gerações de IA (interpretações novas) por mês (YYYY-MM); o que vem do banco ou do cache não conta."""
    __tablename__ = "ai_usage"
    __table_args__ = (UniqueConstraint("user_id", "period", name="uq_ai_usage"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    period = Column(String(7), nullable=False)
    used = Column(Integer, nullable=False, default=0)


class AiCall(Base):
    """Uma chamada ao provedor de IA: tokens gastos, modelo e para quê (base para saber o custo real)."""
    __tablename__ = "ai_calls"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    feature = Column(String(80), nullable=False, default="outro", index=True)  # rota ou "chat"
    model = Column(String(60), nullable=False)
    prompt_tokens = Column(Integer, nullable=False, default=0)
    completion_tokens = Column(Integer, nullable=False, default=0)
    reasoning_tokens = Column(Integer, nullable=False, default=0)  # já incluídos em completion_tokens
    duration_ms = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)


class UserInterpretation(Base):
    """Interpretação de IA guardada por usuário, tipo e idioma (ex.: nodos lunares).

    `input_hash` resume os dados do mapa usados; a IA só roda de novo quando ele muda.
    """
    __tablename__ = "user_interpretations"
    __table_args__ = (UniqueConstraint("user_id", "kind", "language", name="uq_user_interpretation"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    kind = Column(String(40), nullable=False)
    language = Column(String(5), nullable=False)
    input_hash = Column(String(64), nullable=False)
    texto = Column(Text, nullable=False)
    generated_by = Column(String(40))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class DailyGuidance(Base):
    """Orientação diária já calculada para o usuário (uma por dia).

    `input_hash` resume os dados do dia e a versão do texto; quando muda, o texto é refeito.
    """
    __tablename__ = "daily_guidance"
    __table_args__ = (UniqueConstraint("user_id", "date", name="uq_daily_guidance_user_date"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(String(10), nullable=False)  # AAAA-MM-DD, no fuso do usuário
    input_hash = Column(String(64), nullable=False)
    payload = Column(Text, nullable=False)  # JSON do dia (ciclos, céu, temas)
    texto = Column(Text, nullable=False)  # JSON {clima, acoes, gerado_por}
    helpful = Column(Boolean, nullable=True)  # avaliação do usuário (útil / não útil)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class DailyEmailPref(Base):
    """Preferência do resumo diário por e-mail (opcional; desligado por padrão)."""
    __tablename__ = "daily_email_pref"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    enabled = Column(Boolean, nullable=False, default=False)
    last_sent = Column(String(10), nullable=True)  # AAAA-MM-DD do último envio
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class BlogArticle(Base):
    """Artigo do blog. Nasce como RASCUNHO e só vai ao ar depois da aprovação de um administrador."""
    __tablename__ = "blog_articles"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    kind = Column(String(20), nullable=False)  # CURADORIA | CEU_SEMANA | TEMA
    status = Column(String(20), nullable=False, default="RASCUNHO", index=True)  # RASCUNHO | PUBLICADO | DESPUBLICADO
    title = Column(String(120), nullable=False)
    description = Column(String(200), nullable=False)
    category = Column(String(40), nullable=False)
    summary = Column(Text, nullable=False)
    sections = Column(JSON, nullable=False)  # [{titulo, paragrafos[], lista[]}]
    sources = Column(JSON, nullable=False, default=list)  # [{titulo, url}]
    origin = Column(JSON, nullable=True)  # curadoria: {veiculo, pais, titulo, url}
    topic_key = Column(String(120), unique=True, nullable=True)  # evita repetir tema/semana/matéria
    image_id = Column(Integer, ForeignKey("blog_images.id", ondelete="SET NULL"), nullable=True)
    image_alt = Column(String(200), nullable=True)
    review_notes = Column(JSON, nullable=True)  # o que as travas e o Jev disseram
    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class BlogImage(Base):
    """Capa do artigo (WebP). Fica no banco porque o disco do Railway não é persistente."""
    __tablename__ = "blog_images"

    id = Column(Integer, primary_key=True, index=True)
    data = Column(LargeBinary, nullable=False)
    prompt_hash = Column(String(64), index=True, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class BlogRun(Base):
    """Execução do robô de artigos: trava contra rodar duas vezes na mesma janela e histórico."""
    __tablename__ = "blog_runs"

    id = Column(Integer, primary_key=True, index=True)
    started_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    finished_at = Column(DateTime(timezone=True), nullable=True)
    trigger = Column(String(20), nullable=False)  # agendada | manual
    created = Column(Integer, nullable=False, default=0)
    discarded = Column(JSON, nullable=True)  # [{motivo, titulo}]


class PushSubscription(Base):
    """Aparelho que aceitou receber a orientação do dia por notificação (Web Push). Uma linha por aparelho."""
    __tablename__ = "push_subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    endpoint = Column(Text, unique=True, nullable=False)
    p256dh = Column(String(255), nullable=False)
    auth = Column(String(64), nullable=False)
    user_agent = Column(String(255), nullable=True)
    last_sent = Column(String(10), nullable=True)  # AAAA-MM-DD do último envio
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ReadingLead(Base):
    """Lead captado pelos mini mapas gratuitos do blog (astral e numerológico).

    O mapa é a isca e só sai depois que a pessoa confirma o e-mail (confirmed_at). Guardamos quem pediu, de qual mapa e se aceitou receber novidades.
    Dados de nascimento ficam só no necessário para refazer o cálculo.
    """
    __tablename__ = "reading_leads"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(254), index=True, nullable=False)
    name = Column(String(80), nullable=False)
    kind = Column(String(20), nullable=False)  # ASTRAL | NUMEROLOGIA
    birth_date = Column(String(10), nullable=False)  # AAAA-MM-DD
    birth_time = Column(String(5), nullable=True)
    birth_place = Column(String(160), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    marketing_consent = Column(Boolean, nullable=False, default=False)
    source = Column(String(60), nullable=True)  # página de origem, ex.: blog-sidebar
    email_sent = Column(Boolean, nullable=False, default=False)  # e-mail de confirmação enviado
    confirmed_at = Column(DateTime(timezone=True), nullable=True)  # só quem confirmou o e-mail é lead
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Horoscope(Base):
    """Horóscopo do blog por signo solar: uma edição por (período, signo, chave do período).

    Escrito pela rotina automática (céu calculado + texto barrado por travas e pelo Jev) e publicado na hora;
    o administrador pode despublicar uma edição.
    """
    __tablename__ = "horoscopes"
    __table_args__ = (UniqueConstraint("period", "sign", "period_key", name="uq_horoscope_edition"),)

    id = Column(Integer, primary_key=True, index=True)
    period = Column(String(10), nullable=False, index=True)  # DIARIO | SEMANAL | MENSAL
    sign = Column(String(20), nullable=False, index=True)  # slug: aries, touro...
    period_key = Column(String(10), nullable=False)  # 2026-10-17 | 2026-W42 | 2026-10
    period_label = Column(String(30), nullable=False)
    status = Column(String(20), nullable=False, default="PUBLICADO", index=True)  # PUBLICADO | DESPUBLICADO
    summary = Column(Text, nullable=False)
    tip = Column(Text, nullable=False)
    areas = Column(JSON, nullable=False)  # {amor, trabalho, emocional, futuro, familia}
    facts = Column(JSON, nullable=True)  # céu calculado que embasou o texto
    generated_by = Column(String(10), nullable=False, default="ia")  # ia | modelo
    jev_checked = Column(Boolean, nullable=False, default=False)
    published_at = Column(DateTime(timezone=True), server_default=func.now())
