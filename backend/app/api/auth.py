from fastapi import APIRouter, Depends, HTTPException, status, Header, BackgroundTasks, Response
from app.core.auth_cookie import clear_auth_cookie, set_auth_cookie
from sqlalchemy import func
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
import bcrypt
import json
from typing import Optional
from app.core.database import get_db
from app.models.database import User, BirthChart, PendingRegistration
from pydantic import BaseModel, EmailStr
from app.models.schemas import (
    UserRegister, UserResponse, BirthChartResponse, Token, UserCreate, UserUpdateRequest, UserLogin, EmailVerificationResponse
)
from app.services.astrology_calculator import calculate_birth_chart
from app.services.email_service import generate_verification_code, send_verification_email
from jose import JWTError, jwt
from app.core.config import settings

router = APIRouter()


class EmailVerificationRequest(BaseModel):
    email: EmailStr
    code: str


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))


def record_login(db: Session, user: User) -> None:
    """Guarda data e hora do login para o administrador acompanhar. Falha aqui nunca impede o login."""
    try:
        user.last_login_at = datetime.now(timezone.utc)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"[AUTH] Não foi possível registrar o login de {user.email}: {e}")


def create_access_token(data: dict):
    """Create a JWT access token."""
    to_encode = data.copy()
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """Get current authenticated user from JWT token."""
    if not authorization:
        return None
    
    try:
        # Extrair token do header "Bearer <token>"
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            return None
    except ValueError:
        return None
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            return None
    except JWTError:
        return None
    
    user = db.query(User).filter(User.email == email).first()
    return user


@router.post("/register", response_model=None)
def register(user_data: UserRegister, background_tasks: BackgroundTasks, response: Response, db: Session = Depends(get_db)):
    """
    Registra um novo usuário e calcula seu mapa astral.
    NÃO cria o usuário no banco até que o email seja verificado.
    """
    try:
        # Verificar se o usuário já existe (verificado ou não)
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email já cadastrado"
            )
        
        # Verificar se já existe registro pendente
        existing_pending = db.query(PendingRegistration).filter(
            PendingRegistration.email == user_data.email
        ).first()
        if existing_pending:
            # Limpar registro pendente expirado
            if existing_pending.verification_code_expires < datetime.now():
                db.delete(existing_pending)
                db.commit()
            else:
                db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Já existe um registro pendente para este email. Verifique seu email ou aguarde a expiração."
                )
        
        # Hash da senha (se fornecida)
        password_hash = None
        if user_data.password:
            password_hash = hash_password(user_data.password)
        
        # Calcular signos astrológicos
        birth_data = user_data.birth_data
        print(f"[DEBUG] Calculando mapa astral para: {birth_data.birth_date}, {birth_data.birth_time}, lat: {birth_data.latitude}, lon: {birth_data.longitude}")
        
        try:
            # Usar cache para garantir fonte única de verdade
            from app.services.chart_data_cache import get_or_calculate_chart
            chart_data = get_or_calculate_chart(
                birth_date=birth_data.birth_date,
                birth_time=birth_data.birth_time,
                latitude=birth_data.latitude,
                longitude=birth_data.longitude,
                calculate_func=calculate_birth_chart
            )
            print(f"[DEBUG] Mapa astral calculado: {chart_data}")
        except Exception as e:
            import traceback
            print(f"[ERROR] Erro ao calcular mapa astral: {str(e)}")
            print(traceback.format_exc())
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao calcular mapa astral: {str(e)}"
            )
        
        # Gerar código de verificação
        verification_code = generate_verification_code()
        expires_at = datetime.now() + timedelta(minutes=1)  # 1 minuto de expiração
        
        # Preparar dados do birth chart para armazenar como JSON
        birth_chart_json = {
            "name": birth_data.name,
            "birth_date": birth_data.birth_date.isoformat() if isinstance(birth_data.birth_date, datetime) else str(birth_data.birth_date),
            "birth_time": birth_data.birth_time,
            "birth_place": birth_data.birth_place,
            "latitude": birth_data.latitude,
            "longitude": birth_data.longitude,
            "chart_data": chart_data  # Todos os dados calculados
        }
        
        # Criar registro pendente (NÃO cria usuário ainda)
        pending_reg = PendingRegistration(
            email=user_data.email,
            password_hash=password_hash,
            name=user_data.name,
            verification_code=verification_code,
            verification_code_expires=expires_at,
            birth_chart_data=json.dumps(birth_chart_json, default=str)  # Serializar para JSON
        )
        db.add(pending_reg)
        
        try:
            db.commit()
            db.refresh(pending_reg)

            if not settings.EMAIL_VERIFICATION_ENABLED:
                # Verificação de email desligada: conclui o cadastro na hora, sem enviar email
                result = verify_email(
                    EmailVerificationRequest(email=user_data.email, code=verification_code),
                    response,
                    db,
                )
                return {**result, "requires_verification": False, "email": user_data.email}

            # Enviar email de verificação em background (não bloqueia a resposta)
            background_tasks.add_task(
                send_verification_email,
                user_data.email,
                verification_code,
                user_data.name
            )
        except Exception as e:
            db.rollback()
            import traceback
            print(f"[ERROR] Erro ao salvar registro pendente: {str(e)}")
            print(traceback.format_exc())
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao salvar dados: {str(e)}"
            )
        
        # Retornar mensagem indicando que email de verificação foi enviado
        return EmailVerificationResponse(
            message="Email de verificação enviado. Verifique seu email para ativar sua conta.",
            requires_verification=True,
            email=user_data.email
        )
    except HTTPException:
        # HTTPException já foi tratada acima, apenas re-raise
        raise
    except Exception as e:
        db.rollback()
        import traceback
        print(f"[ERROR] Erro inesperado no registro: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno do servidor: {str(e)}"
        )


@router.post("/verify-email")
def verify_email(
    verification_request: EmailVerificationRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Verifica o código de verificação de email.
    Cria o usuário no banco apenas após validação bem-sucedida.
    """
    # Buscar registro pendente
    pending_reg = db.query(PendingRegistration).filter(
        PendingRegistration.email == verification_request.email
    ).first()
    
    if not pending_reg:
        raise HTTPException(status_code=404, detail="Registro pendente não encontrado. Por favor, registre-se novamente.")
    
    # Verificar se o código expirou
    if pending_reg.verification_code_expires < datetime.now():
        db.delete(pending_reg)
        db.commit()
        raise HTTPException(status_code=400, detail="Código expirado. Por favor, registre-se novamente.")
    
    # Verificar se o código está correto
    if pending_reg.verification_code != verification_request.code:
        raise HTTPException(status_code=400, detail="Código inválido")
    
    try:
        # Deserializar dados do birth chart
        birth_chart_data = json.loads(pending_reg.birth_chart_data)
        chart_data = birth_chart_data["chart_data"]
        
        # Agora sim, criar o usuário no banco (após validação)
        db_user = User(
            email=pending_reg.email,
            password_hash=pending_reg.password_hash,
            name=pending_reg.name,
            is_active=True,  # Ativo após verificação
            email_verified=True,  # Email verificado
            verification_code=None,
            verification_code_expires=None
        )
        db.add(db_user)
        db.flush()  # Para obter o ID do usuário
        
        # Converter birth_date de string para datetime se necessário
        birth_date = birth_chart_data["birth_date"]
        if isinstance(birth_date, str):
            try:
                birth_date = datetime.fromisoformat(birth_date.replace('Z', '+00:00'))
            except:
                birth_date = datetime.fromisoformat(birth_date)
        
        # Criar mapa astral
        db_birth_chart = BirthChart(
            user_id=db_user.id,
            name=birth_chart_data["name"],
            birth_date=birth_date,
            birth_time=birth_chart_data["birth_time"],
            birth_place=birth_chart_data["birth_place"],
            latitude=birth_chart_data["latitude"],
            longitude=birth_chart_data["longitude"],
            sun_sign=chart_data["sun_sign"],
            moon_sign=chart_data["moon_sign"],
            ascendant_sign=chart_data["ascendant_sign"],
            sun_degree=chart_data.get("sun_degree"),
            moon_degree=chart_data.get("moon_degree"),
            ascendant_degree=chart_data.get("ascendant_degree"),
            is_primary=True
        )
        db.add(db_birth_chart)
        
        # Deletar registro pendente
        db.delete(pending_reg)
        
        db.commit()
        db.refresh(db_user)
        db.refresh(db_birth_chart)
        
        # Criar token JWT agora que o usuário está verificado e criado
        record_login(db, db_user)
        access_token = create_access_token(data={"sub": db_user.email})
        set_auth_cookie(response, access_token)
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "message": "Email verificado com sucesso. Conta criada!"
        }
        
    except Exception as e:
        db.rollback()
        import traceback
        print(f"[ERROR] Erro ao criar usuário após verificação: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar conta: {str(e)}"
        )


class EmailResendRequest(BaseModel):
    email: EmailStr


@router.post("/resend-verification")
def resend_verification(
    email_request: EmailResendRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Reenvia o código de verificação de email."""
    # Buscar registro pendente
    pending_reg = db.query(PendingRegistration).filter(
        PendingRegistration.email == email_request.email
    ).first()
    
    if not pending_reg:
        raise HTTPException(status_code=404, detail="Registro pendente não encontrado. Por favor, registre-se novamente.")
    
    # Gerar novo código
    verification_code = generate_verification_code()
    expires_at = datetime.now() + timedelta(minutes=1)
    
    pending_reg.verification_code = verification_code
    pending_reg.verification_code_expires = expires_at
    db.commit()
    
    # Enviar email em background (não bloqueia a resposta)
    background_tasks.add_task(
        send_verification_email,
        pending_reg.email,
        verification_code,
        pending_reg.name or "Usuário"
    )
    
    return {"message": "Código de verificação reenviado com sucesso"}


_DUMMY_PASSWORD_HASH = hash_password("senha-fantasma-para-igualar-tempo")


def _invalid_credentials() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="E-mail ou senha incorretos."
    )


@router.post("/login", response_model=Token)
def login(credentials: UserLogin, response: Response, db: Session = Depends(get_db)):
    """
    Autentica um usuário e retorna um token JWT.
    """
    # Normalizar email (lowercase e trim) para garantir busca correta
    normalized_email = credentials.email.strip().lower()
    
    # Buscar usuário pelo email (case-insensitive)
    from sqlalchemy import func
    user = db.query(User).filter(func.lower(User.email) == normalized_email).first()
    
    if not user:
        # Mesma resposta e mesmo custo de CPU do caso "senha errada": não revela se o e-mail existe.
        verify_password(credentials.password, _DUMMY_PASSWORD_HASH)
        raise _invalid_credentials()

    # Verificar senha
    if not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Esta conta não possui senha. Tente entrar com Google."
        )
    
    if not verify_password(credentials.password, user.password_hash):
        raise _invalid_credentials()
    
    # Criar token JWT
    record_login(db, user)
    access_token = create_access_token(data={"sub": user.email})
    set_auth_cookie(response, access_token)
    
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/logout")
def logout(response: Response):
    """Apaga o cookie de login."""
    clear_auth_cookie(response)
    return {"message": "Sessão encerrada"}


@router.get("/me", response_model=UserResponse)
def get_current_user_info(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """Retorna informações do usuário atual."""
    current_user = get_current_user(authorization, db)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado"
        )
    return current_user


@router.post("/welcome-seen", response_model=UserResponse)
def mark_welcome_seen(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """Registra que o usuário viu a tela de boas-vindas (só a primeira vez conta). Fica fora do bloqueio de pagamento."""
    current_user = get_current_user(authorization, db)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado"
        )
    if current_user.welcome_seen_at is None:
        current_user.welcome_seen_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(current_user)
    return current_user


@router.get("/birth-chart", response_model=BirthChartResponse)
def get_user_birth_chart(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """Retorna o mapa astral primário do usuário, recalculando se necessário."""
    current_user = get_current_user(authorization, db)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado"
        )
    
    birth_chart = db.query(BirthChart).filter(
        BirthChart.user_id == current_user.id,
        BirthChart.is_primary == True
    ).first()
    
    if not birth_chart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mapa astral não encontrado"
        )
    
    # Recalcular o mapa astral para garantir que está usando as fórmulas mais recentes
    chart_data = None
    try:
        # Usar cache para garantir fonte única de verdade
        from app.services.chart_data_cache import get_or_calculate_chart
        chart_data = get_or_calculate_chart(
            birth_date=birth_chart.birth_date,
            birth_time=birth_chart.birth_time,
            latitude=birth_chart.latitude,
            longitude=birth_chart.longitude,
            calculate_func=calculate_birth_chart
        )
        
        # Atualizar os signos recalculados (apenas os que estão no banco)
        if chart_data:
            birth_chart.sun_sign = chart_data.get("sun_sign") or birth_chart.sun_sign
            birth_chart.moon_sign = chart_data.get("moon_sign") or birth_chart.moon_sign
            birth_chart.ascendant_sign = chart_data.get("ascendant_sign") or birth_chart.ascendant_sign
            birth_chart.sun_degree = chart_data.get("sun_degree") or birth_chart.sun_degree
            birth_chart.moon_degree = chart_data.get("moon_degree") or birth_chart.moon_degree
            birth_chart.ascendant_degree = chart_data.get("ascendant_degree") or birth_chart.ascendant_degree
        
        db.commit()
        db.refresh(birth_chart)
    except Exception as e:
        # Se houver erro no recálculo, usar dados existentes no banco
        import traceback
        error_trace = traceback.format_exc()
        print(f"[ERROR] Erro ao recalcular mapa astral: {str(e)}")
        print(f"[ERROR] Traceback: {error_trace}")
        # Fazer rollback da transação em caso de erro
        db.rollback()
        # Continuar com dados existentes do banco
    
    # Sempre retornar um dicionário válido (nunca retornar objeto ORM diretamente)
    birth_chart_dict = {
            "id": birth_chart.id,
            "user_id": birth_chart.user_id,
            "name": birth_chart.name,
            "birth_date": birth_chart.birth_date,
            "birth_time": birth_chart.birth_time,
            "birth_place": birth_chart.birth_place,
            "latitude": birth_chart.latitude,
            "longitude": birth_chart.longitude,
            "sun_sign": birth_chart.sun_sign,
            "moon_sign": birth_chart.moon_sign,
            "ascendant_sign": birth_chart.ascendant_sign,
            "sun_degree": birth_chart.sun_degree,
            "moon_degree": birth_chart.moon_degree,
            "ascendant_degree": birth_chart.ascendant_degree,
            "is_primary": birth_chart.is_primary,
            "created_at": birth_chart.created_at,
            "updated_at": birth_chart.updated_at,
    }
    
    # Adicionar planetas calculados se disponíveis
    if chart_data:
        birth_chart_dict.update({
            "mercury_sign": chart_data.get("mercury_sign"),
            "venus_sign": chart_data.get("venus_sign"),
            "mars_sign": chart_data.get("mars_sign"),
            "jupiter_sign": chart_data.get("jupiter_sign"),
            "saturn_sign": chart_data.get("saturn_sign"),
            "uranus_sign": chart_data.get("uranus_sign"),
            "neptune_sign": chart_data.get("neptune_sign"),
            "pluto_sign": chart_data.get("pluto_sign"),
            "midheaven_sign": chart_data.get("midheaven_sign"),
            "midheaven_degree": chart_data.get("midheaven_degree"),
            "planets_conjunct_midheaven": chart_data.get("planets_conjunct_midheaven"),
            "uranus_on_midheaven": chart_data.get("uranus_on_midheaven"),
            # Nodos Lunares
            "north_node_sign": chart_data.get("north_node_sign"),
            "north_node_degree": chart_data.get("north_node_degree"),
            "south_node_sign": chart_data.get("south_node_sign"),
            "south_node_degree": chart_data.get("south_node_degree"),
            # Quíron (a ferida do curador)
            "chiron_sign": chart_data.get("chiron_sign"),
            "chiron_degree": chart_data.get("chiron_degree"),
            # Graus dos planetas
            "mercury_degree": chart_data.get("mercury_degree"),
            "venus_degree": chart_data.get("venus_degree"),
            "mars_degree": chart_data.get("mars_degree"),
            "jupiter_degree": chart_data.get("jupiter_degree"),
            "saturn_degree": chart_data.get("saturn_degree"),
            "uranus_degree": chart_data.get("uranus_degree"),
            "neptune_degree": chart_data.get("neptune_degree"),
            "pluto_degree": chart_data.get("pluto_degree"),
        })
    
    # Sempre retornar o dicionário (mesmo quando chart_data é None)
    return birth_chart_dict


@router.get("/birth-chart/wheel")
def get_birth_chart_wheel(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """Dados reais para desenhar a roda: longitudes, cúspides das casas e aspectos."""
    current_user = get_current_user(authorization, db)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado"
        )

    birth_chart = db.query(BirthChart).filter(
        BirthChart.user_id == current_user.id,
        BirthChart.is_primary == True
    ).first()
    if not birth_chart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mapa astral não encontrado"
        )

    from app.services.chart_wheel import calculate_wheel_data
    try:
        return calculate_wheel_data(
            birth_chart.birth_date,
            birth_chart.birth_time,
            birth_chart.latitude,
            birth_chart.longitude,
        )
    except Exception as e:
        print(f"[ERROR] Erro ao calcular roda do mapa: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao calcular a roda do mapa astral"
        )


class GoogleVerifyRequest(BaseModel):
    """Request para verificar token do Google"""
    credential: str


class GoogleVerifyResponse(BaseModel):
    """Resposta da verificação do token Google"""
    email: str
    name: str
    picture: Optional[str] = None
    google_id: str


class GoogleAuthRequest(BaseModel):
    """Request para autenticação via Google"""
    email: str
    name: str
    google_id: str  # Mantido para referência futura, mas não salvo no banco por enquanto


class GoogleAuthResponse(BaseModel):
    """Resposta da autenticação Google"""
    access_token: str
    token_type: str
    is_new_user: bool
    needs_onboarding: bool


@router.post("/google/verify", response_model=GoogleVerifyResponse)
def verify_google_token(request: GoogleVerifyRequest):
    """
    Verifica o token JWT do Google e retorna dados do usuário.
    """
    try:
        credential = request.credential
        if not credential:
            raise HTTPException(status_code=400, detail="Credencial não fornecido")
        
        # Tentar validar token com Google
        # Se google-auth não estiver instalado, usar decodificação básica do JWT
        try:
            from google.auth.transport import requests as google_requests
            from google.oauth2 import id_token
            import os
            
            CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID") or settings.GOOGLE_CLIENT_ID
            if not CLIENT_ID:
                # Se não tiver CLIENT_ID configurado, decodificar JWT manualmente
                import base64
                import json
                
                # JWT tem 3 partes separadas por ponto
                parts = credential.split('.')
                if len(parts) != 3:
                    raise HTTPException(status_code=400, detail="Token JWT inválido")
                
                # Decodificar payload (segunda parte)
                payload = parts[1]
                # Adicionar padding se necessário
                padding = 4 - len(payload) % 4
                if padding != 4:
                    payload += '=' * padding
                
                decoded = base64.urlsafe_b64decode(payload)
                idinfo = json.loads(decoded)
                
                email = idinfo.get("email")
                name = idinfo.get("name")
                picture = idinfo.get("picture")
                google_id = idinfo.get("sub")
            else:
                # Validar token com Google oficialmente
                idinfo = id_token.verify_oauth2_token(
                    credential,
                    google_requests.Request(),
                    CLIENT_ID
                )
                
                email = idinfo.get("email")
                name = idinfo.get("name")
                picture = idinfo.get("picture")
                google_id = idinfo.get("sub")
        except ImportError:
            # Se google-auth não estiver instalado, usar decodificação manual
            import base64
            import json
            
            parts = credential.split('.')
            if len(parts) != 3:
                raise HTTPException(status_code=400, detail="Token JWT inválido")
            
            payload = parts[1]
            padding = 4 - len(payload) % 4
            if padding != 4:
                payload += '=' * padding
            
            try:
                decoded = base64.urlsafe_b64decode(payload)
                idinfo = json.loads(decoded)
                
                email = idinfo.get("email")
                name = idinfo.get("name")
                picture = idinfo.get("picture")
                google_id = idinfo.get("sub")
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Erro ao decodificar token: {str(e)}")
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Token inválido: {str(e)}")
        
        if not email:
            raise HTTPException(status_code=400, detail="Email não encontrado no token")
        
        return GoogleVerifyResponse(
            email=email,
            name=name or email.split('@')[0],
            picture=picture,
            google_id=google_id or credential[:50]  # Fallback se não tiver sub
        )
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"[ERROR] Erro ao verificar token Google: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao verificar token: {str(e)}"
        )




@router.post("/google", response_model=GoogleAuthResponse)
def google_auth(request: GoogleAuthRequest, response: Response, db: Session = Depends(get_db)):
    """
    Autentica um usuário via Google OAuth.
    - Se o usuário não existe, cria um novo sem senha
    - Se o usuário existe mas não tem mapa astral, retorna needs_onboarding=True
    - Se o usuário já tem mapa astral, retorna needs_onboarding=False
    """
    try:
        # Normalizar email (lowercase e trim) para garantir busca correta
        normalized_email = request.email.strip().lower()
        print(f"[GOOGLE_AUTH] Email recebido: '{request.email}' -> normalizado: '{normalized_email}'")
        
        # Verificar se o usuário já existe pelo email (usando func.lower para case-insensitive)
        from sqlalchemy import func
        existing_user = db.query(User).filter(func.lower(User.email) == normalized_email).first()
        
        print(f"[GOOGLE_AUTH] Usuário encontrado: {existing_user is not None}")
        if existing_user:
            print(f"[GOOGLE_AUTH] Usuário ID: {existing_user.id}, Email no banco: '{existing_user.email}'")
            # Usuário já existe - verificar se tem mapa astral
            birth_chart = db.query(BirthChart).filter(
                BirthChart.user_id == existing_user.id,
                BirthChart.is_primary == True
            ).first()
            
            # Criar token JWT (usar email normalizado)
            record_login(db, existing_user)
            access_token = create_access_token(data={"sub": normalized_email})
            set_auth_cookie(response, access_token)
            
            return GoogleAuthResponse(
                access_token=access_token,
                token_type="bearer",
                is_new_user=False,
                needs_onboarding=birth_chart is None
            )
        else:
            # Novo usuário via Google - criar sem senha e SEM verificação de email
            db_user = User(
                email=normalized_email,  # Usar email normalizado
                password_hash=None,  # Usuário Google não tem senha
                name=request.name,
                is_active=True,  # Ativo imediatamente (Google já verifica email)
                email_verified=True,  # Email já verificado pelo Google
                verification_code=None,
                verification_code_expires=None
                # google_id será adicionado quando a migração do banco for feita
            )
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            
            # Criar token JWT (usar email normalizado)
            record_login(db, db_user)
            access_token = create_access_token(data={"sub": normalized_email})
            set_auth_cookie(response, access_token)
            
            return GoogleAuthResponse(
                access_token=access_token,
                token_type="bearer",
                is_new_user=True,
                needs_onboarding=True  # Novo usuário sempre precisa de onboarding
            )
    except Exception as e:
        import traceback
        print(f"[ERROR] Erro na autenticação Google: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro na autenticação Google: {str(e)}"
        )


class OnboardingRequest(BaseModel):
    """Request para completar onboarding"""
    name: str
    birth_date: str  # ISO format
    birth_time: str  # HH:MM
    birth_place: str
    latitude: float
    longitude: float


@router.post("/complete-onboarding", response_model=BirthChartResponse)
def complete_onboarding(
    data: OnboardingRequest,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """
    Completa o onboarding de um usuário criando seu mapa astral.
    Usado após login Google para coletar dados de nascimento.
    """
    current_user = get_current_user(authorization, db)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado"
        )
    
    # Verificar se já tem mapa astral
    existing_chart = db.query(BirthChart).filter(
        BirthChart.user_id == current_user.id,
        BirthChart.is_primary == True
    ).first()
    
    if existing_chart:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuário já possui mapa astral"
        )
    
    try:
        # Atualizar nome do usuário se necessário
        if data.name and data.name != current_user.name:
            current_user.name = data.name
        
        # Converter data de nascimento
        birth_date = datetime.fromisoformat(data.birth_date.replace('Z', '+00:00'))
        
        # Calcular mapa astral (usar cache para garantir fonte única)
        from app.services.chart_data_cache import get_or_calculate_chart
        chart_data = get_or_calculate_chart(
            birth_date=birth_date,
            birth_time=data.birth_time,
            latitude=data.latitude,
            longitude=data.longitude,
            calculate_func=calculate_birth_chart
        )
        
        # Criar mapa astral
        db_birth_chart = BirthChart(
            user_id=current_user.id,
            name=data.name,
            birth_date=birth_date,
            birth_time=data.birth_time,
            birth_place=data.birth_place,
            latitude=data.latitude,
            longitude=data.longitude,
            sun_sign=chart_data["sun_sign"],
            moon_sign=chart_data["moon_sign"],
            ascendant_sign=chart_data["ascendant_sign"],
            sun_degree=chart_data.get("sun_degree"),
            moon_degree=chart_data.get("moon_degree"),
            ascendant_degree=chart_data.get("ascendant_degree"),
            is_primary=True
        )
        db.add(db_birth_chart)
        db.commit()
        db.refresh(db_birth_chart)
        
        # Retornar dados completos com planetas calculados
        return {
            "id": db_birth_chart.id,
            "user_id": db_birth_chart.user_id,
            "name": db_birth_chart.name,
            "birth_date": db_birth_chart.birth_date,
            "birth_time": db_birth_chart.birth_time,
            "birth_place": db_birth_chart.birth_place,
            "latitude": db_birth_chart.latitude,
            "longitude": db_birth_chart.longitude,
            "sun_sign": db_birth_chart.sun_sign,
            "moon_sign": db_birth_chart.moon_sign,
            "ascendant_sign": db_birth_chart.ascendant_sign,
            "sun_degree": db_birth_chart.sun_degree,
            "moon_degree": db_birth_chart.moon_degree,
            "ascendant_degree": db_birth_chart.ascendant_degree,
            "is_primary": db_birth_chart.is_primary,
            "created_at": db_birth_chart.created_at,
            "updated_at": db_birth_chart.updated_at,
            # Dados calculados
            "mercury_sign": chart_data.get("mercury_sign"),
            "venus_sign": chart_data.get("venus_sign"),
            "mars_sign": chart_data.get("mars_sign"),
            "jupiter_sign": chart_data.get("jupiter_sign"),
            "saturn_sign": chart_data.get("saturn_sign"),
            "uranus_sign": chart_data.get("uranus_sign"),
            "neptune_sign": chart_data.get("neptune_sign"),
            "pluto_sign": chart_data.get("pluto_sign"),
            "midheaven_sign": chart_data.get("midheaven_sign"),
            "midheaven_degree": chart_data.get("midheaven_degree"),
            "north_node_sign": chart_data.get("north_node_sign"),
            "north_node_degree": chart_data.get("north_node_degree"),
            "south_node_sign": chart_data.get("south_node_sign"),
            "south_node_degree": chart_data.get("south_node_degree"),
            "chiron_sign": chart_data.get("chiron_sign"),
            "chiron_degree": chart_data.get("chiron_degree"),
        }
    except Exception as e:
        import traceback
        print(f"[ERROR] Erro ao completar onboarding: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar mapa astral: {str(e)}"
        )


@router.put("/me")
def update_user(
    user_update: UserUpdateRequest,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """Atualiza informações do usuário e mapa astral."""
    current_user = get_current_user(authorization, db)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado"
        )
    
    # Atualizar dados do usuário
    if user_update.name:
        current_user.name = user_update.name
    
    if user_update.email:
        # Verificar se email já está em uso por outro usuário
        # (sem diferenciar maiúsculas: «Boss@x» não pode «clonar» o e-mail de um administrador)
        existing_user = db.query(User).filter(
            func.lower(User.email) == str(user_update.email).lower(),
            User.id != current_user.id
        ).first()
        if existing_user or str(user_update.email).lower() in {e.strip().lower() for e in settings.ADMIN_EMAILS.split(",") if e.strip()}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email já está em uso"
            )
        current_user.email = user_update.email
    
    if user_update.password:
        current_user.password_hash = hash_password(user_update.password)
    
    # Atualizar mapa astral se fornecido
    if user_update.birth_data:
        birth_data = user_update.birth_data
        birth_chart = db.query(BirthChart).filter(
            BirthChart.user_id == current_user.id,
            BirthChart.is_primary == True
        ).first()
        
        if not birth_chart:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Mapa astral não encontrado"
            )
        
        # Calcular novos signos (usar cache para garantir fonte única)
        try:
            from app.services.chart_data_cache import get_or_calculate_chart
            chart_data = get_or_calculate_chart(
                birth_date=birth_data.birth_date,
                birth_time=birth_data.birth_time,
                latitude=birth_data.latitude,
                longitude=birth_data.longitude,
                calculate_func=calculate_birth_chart
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao calcular mapa astral: {str(e)}"
            )
        
        # Atualizar dados do mapa astral
        birth_chart.name = birth_data.name
        birth_chart.birth_date = birth_data.birth_date
        birth_chart.birth_time = birth_data.birth_time
        birth_chart.birth_place = birth_data.birth_place
        birth_chart.latitude = birth_data.latitude
        birth_chart.longitude = birth_data.longitude
        birth_chart.sun_sign = chart_data["sun_sign"]
        birth_chart.moon_sign = chart_data["moon_sign"]
        birth_chart.ascendant_sign = chart_data["ascendant_sign"]
        birth_chart.sun_degree = chart_data.get("sun_degree")
        birth_chart.moon_degree = chart_data.get("moon_degree")
        birth_chart.ascendant_degree = chart_data.get("ascendant_degree")
    
    db.commit()
    db.refresh(current_user)
    
    return {"message": "Dados atualizados com sucesso"}

