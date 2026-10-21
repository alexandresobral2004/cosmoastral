import { ImageResponse } from 'next/og';

// Imagem de compartilhamento padrão (WhatsApp, Facebook, X, resultados do Google Discover).
// Páginas com imagem própria (artigos do blog) definem a sua em generateMetadata.
export const alt = 'CosmoAstral: mapa astral completo e astrologia online grátis';
export const size = { width: 1200, height: 630 };
export const contentType = 'image/png';

export default function OpengraphImage() {
  return new ImageResponse(
    (
      <div
        style={{
          width: '100%',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          background: 'linear-gradient(135deg, #1a1a2e 0%, #2d1b4e 60%, #6e1ae6 100%)',
          color: '#ffffff',
          fontFamily: 'sans-serif',
        }}
      >
        <div
          style={{
            width: 120,
            height: 120,
            borderRadius: 32,
            background: '#6e1ae6',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            marginBottom: 36,
          }}
        >
          <svg width="72" height="72" viewBox="0 0 24 24" fill="#ffffff">
            <path d="M12 2l2.9 6.9 7.1.6-5.4 4.7 1.6 7L12 17.5 5.8 21.2l1.6-7L2 9.5l7.1-.6L12 2z" />
          </svg>
        </div>
        <div style={{ fontSize: 84, fontWeight: 700, letterSpacing: -2 }}>CosmoAstral</div>
        <div style={{ fontSize: 40, marginTop: 20, color: '#d9ccf5' }}>
          Mapa astral completo e astrologia online grátis
        </div>
      </div>
    ),
    size
  );
}
