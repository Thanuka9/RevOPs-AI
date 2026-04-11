import React from 'react';

const LandingPage = ({ onEnterApp }) => {
    const theme = {
        bg: '#0a0a0a',
        primary: '#00f2fe',
        secondary: '#4facfe',
        text: '#ffffff',
        accent: '#f9d423'
    };

    const [showStrategyDeck, setShowStrategyDeck] = React.useState(false);

    return (
        <div style={{ backgroundColor: theme.bg, color: theme.text, minHeight: '100vh', fontFamily: "'Inter', sans-serif", overflowX: 'hidden' }}>
            {/* Hero Section */}
            <header style={{ height: '100vh', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', background: `linear-gradient(135deg, ${theme.bg} 0%, #1a1a1a 100%)`, position: 'relative' }}>
                <div style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', opacity: 0.1, backgroundImage: 'radial-gradient(#00f2fe 1px, transparent 1px)', backgroundSize: '30px 30px', pointerEvents: 'none' }}></div>
                
                <h1 style={{ position: 'relative', fontSize: '4rem', fontWeight: 900, background: `linear-gradient(to right, ${theme.primary}, ${theme.secondary})`, WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', marginBottom: '20px', zIndex: 10, letterSpacing: '-0.02em' }}>
                    RevOps AI
                </h1>
                <p style={{ position: 'relative', fontSize: '1.5rem', opacity: 0.8, maxWidth: '600px', textAlign: 'center', marginBottom: '40px', zIndex: 10, lineHeight: 1.6 }}>
                    Neural Revenue Cycle Management for Modern Healthcare. Predict payment dates. Audit claims. Automate workflows.
                </p>
                <div style={{ position: 'relative', display: 'flex', gap: '20px', zIndex: 10 }}>
                    <button 
                        onClick={onEnterApp}
                        style={{ padding: '15px 40px', background: `linear-gradient(to right, ${theme.primary}, ${theme.secondary})`, color: '#002e68', border: 'none', borderRadius: '50px', fontSize: '1.1rem', fontWeight: 'bold', cursor: 'pointer', transition: 'transform 0.3s', pointerEvents: 'auto' }}>
                        Launch Command Center
                    </button>
                    <button 
                        onClick={(e) => { e.preventDefault(); setShowStrategyDeck(true); }}
                        style={{ padding: '15px 40px', background: 'transparent', border: `2px solid ${theme.primary}`, color: theme.primary, borderRadius: '50px', fontSize: '1.1rem', fontWeight: 'bold', cursor: 'pointer', pointerEvents: 'auto' }}>
                        Watch Strategy Deck
                    </button>
                </div>
            </header>

            {/* Strategy Deck Modal */}
            {showStrategyDeck && (
                <div style={{ position: 'fixed', top: 0, left: 0, width: '100%', height: '100%', background: 'rgba(0,0,0,0.95)', zIndex: 100, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <div style={{ width: '90%', maxWidth: '1000px', background: '#111', borderRadius: '24px', border: '1px solid #333', overflow: 'hidden', position: 'relative' }}>
                        <button 
                            onClick={() => setShowStrategyDeck(false)}
                            style={{ position: 'absolute', top: '20px', right: '20px', background: 'transparent', border: 'none', color: 'white', fontSize: '2rem', cursor: 'pointer' }}>
                            &times;
                        </button>
                        <div style={{ padding: '40px' }}>
                            <h2 style={{ fontSize: '2.5rem', color: theme.primary, marginBottom: '20px' }}>The RevOps AI Strategy</h2>
                            <img src="/revops_ai_strategy_deck_1775318306654.png" alt="Strategy Deck" style={{ width: '100%', borderRadius: '12px', border: '1px solid #222' }} />
                            <div style={{ marginTop: '30px', display: 'flex', gap: '40px' }}>
                                <div>
                                    <h4 style={{ color: theme.accent, marginBottom: '5px' }}>The Problem</h4>
                                    <p style={{ opacity: 0.7, fontSize: '0.9rem' }}>Healthcare systems lose $20B annually to claim rejections and slow adjudication processes.</p>
                                </div>
                                <div>
                                    <h4 style={{ color: theme.accent, marginBottom: '5px' }}>Our Solution</h4>
                                    <p style={{ opacity: 0.7, fontSize: '0.9rem' }}>Neural networks flagging missing data at ingestion and predicting exact collection timelines.</p>
                                </div>
                                <div>
                                    <h4 style={{ color: theme.accent, marginBottom: '5px' }}>The ROI</h4>
                                    <p style={{ opacity: 0.7, fontSize: '0.9rem' }}>34% faster revenue cycle and 89% reduction in manual review workload.</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* Features Panel */}
            <section style={{ padding: '100px 20px', maxWidth: '1200px', margin: '0 auto' }}>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '40px' }}>
                    <div style={{ padding: '40px', background: '#111', borderRadius: '24px', border: '1px solid #333' }}>
                        <div style={{ fontSize: '2rem', marginBottom: '20px' }}>🧠</div>
                        <h3 style={{ fontSize: '1.5rem', marginBottom: '15px' }}>Predictive ML</h3>
                        <p style={{ opacity: 0.6, lineHeight: 1.6 }}>Our neural engines analyze claim complexity and billed amounts to predict exact payment timelines with 94% accuracy.</p>
                    </div>
                    <div style={{ padding: '40px', background: '#111', borderRadius: '24px', border: '1px solid #333' }}>
                        <div style={{ fontSize: '2rem', marginBottom: '20px' }}>🛡️</div>
                        <h3 style={{ fontSize: '1.5rem', marginBottom: '15px' }}>Smart Auditor</h3>
                        <p style={{ opacity: 0.6, lineHeight: 1.6 }}>Real-time HIPAA-compliant auditing captures billing errors before submission, reducing rejection rates to near-zero.</p>
                    </div>
                    <div style={{ padding: '40px', background: '#111', borderRadius: '24px', border: '1px solid #333' }}>
                        <div style={{ fontSize: '2rem', marginBottom: '20px' }}>📊</div>
                        <h3 style={{ fontSize: '1.5rem', marginBottom: '15px' }}>Power BI Ready</h3>
                        <p style={{ opacity: 0.6, lineHeight: 1.6 }}>Instant enterprise-grade data export for board-level reporting and financial forecasting.</p>
                    </div>
                </div>
            </section>

            {/* Footer */}
            <footer style={{ padding: '60px 20px', textAlign: 'center', borderTop: '1px solid #222', opacity: 0.5, fontSize: '0.9rem' }}>
                © 2026 RevOps AI Strategic Systems. Built for the Founder's Vision.
            </footer>
        </div>
    );
};

export default LandingPage;
