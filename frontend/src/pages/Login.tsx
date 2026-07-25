import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import { useToast } from '../components/ui/toast';
import { Stethoscope, Loader2 } from 'lucide-react';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';

export default function Login() {
  const [email, setEmail] = useState('');
  const [senha, setSenha] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { addToast } = useToast();

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      // Usando URLSearchParams para form-urlencoded que é o padrão do OAuth2PasswordRequestForm no FastAPI
      const params = new URLSearchParams();
      params.append('username', email);
      params.append('password', senha);

      const response = await api.post('/auth/login', params, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
      });

      localStorage.setItem('token', response.data.access_token);
      addToast('Login realizado com sucesso!', 'success');
      navigate('/dashboard');
    } catch (error: any) {
      addToast(error.response?.data?.detail || 'Erro ao realizar login', 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex bg-white">
      {/* Lado esquerdo com Imagem de Fundo (Visível apenas em telas md+) */}
      <div className="hidden md:flex md:w-1/2 relative bg-gray-900">
        <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/40 to-black/10 z-10" />
        <img 
          src="https://images.unsplash.com/photo-1606811841689-23dfddce3e95?q=80&w=2070&auto=format&fit=crop" 
          alt="Clínica Odontológica" 
          className="absolute inset-0 w-full h-full object-cover opacity-80"
        />
        <div className="relative z-20 flex flex-col justify-end p-12 h-full text-white">
          <h2 className="text-4xl font-bold mb-4">Bem-vindo à Prev Dentista</h2>
          <p className="text-lg text-gray-200 max-w-md">
            A plataforma definitiva de gestão inteligente e financeira para elevar sua clínica odontológica a outro nível.
          </p>
        </div>
      </div>

      {/* Lado direito com Formulário de Login */}
      <div className="w-full md:w-1/2 flex items-center justify-center p-8 sm:p-12 relative overflow-hidden">
        {/* Decorative elements for mobile */}
        <div className="absolute top-[-20%] right-[-10%] w-[50%] h-[50%] rounded-full bg-brand-50 blur-[100px] pointer-events-none md:hidden" />

        <div className="w-full max-w-md relative z-10 animate-in fade-in slide-in-from-right-8 duration-700">
          <div className="flex flex-col mb-10">
            <div className="w-14 h-14 bg-gradient-to-br from-brand-500 to-accent-600 rounded-2xl flex items-center justify-center mb-6 shadow-xl shadow-brand-500/20">
              <Stethoscope className="w-7 h-7 text-white" />
            </div>
            <h1 className="text-3xl font-bold text-gray-900 tracking-tight">Acesse sua conta</h1>
            <p className="text-gray-500 mt-2 text-sm">Insira suas credenciais para continuar.</p>
          </div>

          <form onSubmit={handleLogin} className="space-y-5">
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1.5" htmlFor="email">
                  E-mail ou Usuário
                </label>
                <Input
                  id="email"
                  type="text"
                  placeholder="seu@email.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  className="h-12 bg-gray-50/50 border-gray-200 focus:bg-white transition-colors"
                />
              </div>
              
              <div>
                <div className="flex items-center justify-between mb-1.5">
                  <label className="block text-sm font-medium text-gray-700" htmlFor="senha">
                    Senha
                  </label>
                  <a href="#" className="text-sm font-medium text-brand-600 hover:text-brand-500">
                    Esqueceu a senha?
                  </a>
                </div>
                <Input
                  id="senha"
                  type="password"
                  placeholder="••••••••"
                  value={senha}
                  onChange={(e) => setSenha(e.target.value)}
                  required
                  className="h-12 bg-gray-50/50 border-gray-200 focus:bg-white transition-colors"
                />
              </div>
            </div>

            <Button 
              type="submit" 
              className="w-full h-12 text-base font-semibold shadow-lg shadow-brand-500/30 hover:shadow-brand-500/40 transition-all mt-4"
              disabled={loading}
            >
              {loading ? (
                <>
                  <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                  Autenticando...
                </>
              ) : (
                'Entrar'
              )}
            </Button>
          </form>
          
          <div className="mt-8 text-center">
            <p className="text-sm text-gray-500">
              Não tem uma conta? <a href="#" className="font-medium text-brand-600 hover:text-brand-500">Fale com o suporte</a>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
